package dev.meloda.fast.service.longpolling

import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.IBinder
import android.provider.Settings
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import com.conena.nanokt.android.app.stopForegroundCompat
import dev.meloda.fast.common.AppConstants
import dev.meloda.fast.common.LongPollController
import dev.meloda.fast.common.VkConstants
import dev.meloda.fast.common.extensions.listenValue
import dev.meloda.fast.common.model.LongPollState
import dev.meloda.fast.data.AccountSessionContext
import dev.meloda.fast.data.FastMessengerSessionProvider
import dev.meloda.fast.data.processState
import dev.meloda.fast.datastore.AppSettings
import dev.meloda.fast.domain.LongPollEventsHandler
import dev.meloda.fast.domain.LongPollUpdatesParser
import dev.meloda.fast.domain.LongPollUseCase
import dev.meloda.fast.logger.FastLogger
import dev.meloda.fast.model.api.data.LongPollUpdates
import dev.meloda.fast.model.api.data.VkLongPollData
import dev.meloda.fast.ui.R
import dev.meloda.fast.util.NotificationsUtils
import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.suspendCancellableCoroutine
import org.koin.android.ext.android.inject
import kotlin.coroutines.CoroutineContext
import kotlin.coroutines.resume
import kotlin.time.Duration.Companion.seconds

class LongPollingService : Service() {

    private val logger: FastLogger by inject()

    private val longPollController: LongPollController by inject()
    private val sessionProvider: FastMessengerSessionProvider by inject()
    private val accountSessionContext: AccountSessionContext by inject()
    @Volatile private var pollingAccountId: Long = AccountSessionContext.NO_ACCOUNT

    private val job = SupervisorJob()

    private val exceptionHandler =
        CoroutineExceptionHandler { _, throwable ->
            handleError(throwable)
        }

    private val coroutineContext: CoroutineContext
        get() = Dispatchers.IO + job + exceptionHandler

    private val coroutineScope = CoroutineScope(coroutineContext)

    private val longPollUseCase: LongPollUseCase by inject()
    private val updatesParser: LongPollUpdatesParser by inject()
    private val eventsHandler: LongPollEventsHandler by inject()

    private var currentJob: Job? = null

    private val inBackground get() = AppSettings.Experimental.longPollInBackground

    override fun onCreate() {
        super.onCreate()
        _runningState.value = true
        logger.debug(this::class, "STATE: onCreate()")
    }

    override fun onBind(intent: Intent?): IBinder? {
        logger.debug(this::class, "STATE: onBind(): intent: $intent")
        return null
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (startId > 1) return START_STICKY

        logger.debug(
            this::class,
            "STATE: onStartCommand(): asForeground: %s; flags: %s; startId: %s;\ninstance: %s"
                .format("$inBackground", "$flags", "$startId", "$this")
        )

        pollingAccountId = accountSessionContext.activeAccountId
        if (pollingAccountId <= 0L) {
            logger.debug(this::class, "Long Poll start ignored: no active native account")
            stopSelf(startId)
            return START_NOT_STICKY
        }
        startJob()

        val openCategorySettingsIntent = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS)
                .putExtra(Settings.EXTRA_APP_PACKAGE, packageName)
                .putExtra(Settings.EXTRA_CHANNEL_ID, "long_polling")
        } else {
            Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                .setData(Uri.fromParts("package", packageName, null))
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        val openCategorySettingsPendingIntent = PendingIntent.getActivity(
            this,
            1,
            openCategorySettingsIntent,
            PendingIntent.FLAG_IMMUTABLE
        )

        if (inBackground) {
            val notification =
                NotificationsUtils.createNotification(
                    context = this,
                    title = getString(R.string.long_polling_service_notification_title),
                    contentText = getString(R.string.long_polling_service_notification_content),
                    notRemovable = false,
                    channelId = AppConstants.NOTIFICATION_CHANNEL_LONG_POLLING,
                    priority = NotificationsUtils.NotificationPriority.Low,
                    category = NotificationCompat.CATEGORY_SERVICE,
                    customNotificationId = NOTIFICATION_ID,
                    contentIntent = openCategorySettingsPendingIntent
                ).build()

            startForeground(NOTIFICATION_ID, notification)
        } else {
            stopForegroundCompat(ServiceCompat.STOP_FOREGROUND_REMOVE)
        }
        return START_STICKY
    }

    private fun startJob() {
        if (currentJob != null) {
            currentJob?.cancel()
            currentJob = null
        }

        coroutineScope.launch {
            currentJob = startPolling().also { it.join() }
        }
    }

    private fun startPolling(): Job {
        if (job.isCompleted || job.isCancelled) {
            logger.debug(
                this::class,
                "startPolling(): Job is already done. isCompleted: %s; isCancelled: %s"
                    .format("${job.isCompleted}", "${job.isCancelled}")
            )
            throw Exception("Job is over")
        }

        logger.debug(this::class, "startPolling(): Starting job.")

        return coroutineScope.launch(coroutineContext) {
            longPollController.updateCurrentState(
                if (inBackground) LongPollState.Background
                else LongPollState.InApp
            )

            ensureAccountUnchanged()
            if (sessionProvider.getAccessToken(pollingAccountId) == null) {
                throw NoAccessTokenException()
            }

            var serverInfo = getServerInfo()
                ?: throw LongPollException(message = "bad VK response (server info)")

            var lastUpdatesResponse: LongPollUpdates? = getUpdatesResponse(serverInfo)
                ?: throw LongPollException(message = "initiation error: bad VK response (last updates)")

            var failCount = 0

            while (job.isActive) {
                ensureAccountUnchanged()
                if (lastUpdatesResponse == null) {
                    failCount++
                    serverInfo = getServerInfo()
                        ?: throw LongPollException(message = "failed retrieving server info after error: bad VK response (server info #2)")
                    lastUpdatesResponse = getUpdatesResponse(serverInfo)
                    continue
                }

                when (lastUpdatesResponse.failed) {
                    1 -> {
                        val newTs = lastUpdatesResponse.ts ?: kotlin.run {
                            failCount++
                            serverInfo.ts
                        }

                        lastUpdatesResponse = getUpdatesResponse(serverInfo.copy(ts = newTs))
                    }

                    2, 3 -> {
                        serverInfo = getServerInfo()
                            ?: throw LongPollException(
                                message = "failed retrieving server info after error: bad VK response (server info #3)"
                            )
                        lastUpdatesResponse = getUpdatesResponse(serverInfo)
                    }

                    else -> {
                        val newTs = lastUpdatesResponse.ts

                        if (newTs == null) {
                            failCount++
                        } else {
                            val updates = lastUpdatesResponse.updates

                            if (updates == null) {
                                failCount++
                            } else {
                                ensureAccountUnchanged()
                                parseUpdates(updates)
                            }

                            lastUpdatesResponse = getUpdatesResponse(serverInfo.copy(ts = newTs))
                        }
                    }
                }
            }
        }
    }

    private fun ensureAccountUnchanged() {
        if (pollingAccountId <= 0L || accountSessionContext.activeAccountId != pollingAccountId) {
            throw AccountChangedException()
        }
    }

    private suspend fun getServerInfo(): VkLongPollData? = suspendCancellableCoroutine {
        ensureAccountUnchanged()
        longPollUseCase.getLongPollServer(
            needPts = true,
            version = VkConstants.LP_VERSION
        ).listenValue(coroutineScope) { state ->
            state.processState(
                success = { response ->
                    logger.debug(this::class, "getServerInfo(): response: $response")
                    it.resume(response)
                },
                error = { error ->
                    logger.error(this::class, "getServerInfo(): ERROR: $error")
                    it.resume(null)
                }
            )
        }
    }

    private suspend fun getUpdatesResponse(
        server: VkLongPollData
    ): LongPollUpdates? = suspendCancellableCoroutine {
        ensureAccountUnchanged()
        longPollUseCase.getLongPollUpdates(
            serverUrl = "https://${server.server}",
            key = server.key,
            ts = server.ts,
            wait = 25,
            mode = 2 or 8 or 32 or 64 or 128,
            version = VkConstants.LP_VERSION
        ).listenValue(coroutineScope) { state ->
            state.processState(
                success = { response ->
                    logger.debug(this::class, "getUpdatesResponse(): response: $response")
                    it.resume(response)
                },
                error = { error ->
                    logger.debug(this::class, "getUpdatesResponse(): error: $error")
                    it.resume(null)
                }
            )
        }
    }

    private suspend fun parseUpdates(updates: List<List<Any>>) {
        val parsedUpdates = updates.flatMap { updatesParser.parseNextUpdate(it) }
        ensureAccountUnchanged()
        eventsHandler.handleEvents(parsedUpdates, pollingAccountId)
    }

    private fun handleError(throwable: Throwable) {
        logger.error(this::class, "CoroutineException", throwable)

        if (throwable is AccountChangedException) {
            currentJob?.cancel()
            currentJob = null
            longPollController.updateCurrentState(LongPollState.Stopped)
            stopSelf()
            return
        }

        if (throwable is NoAccessTokenException) {
            // Missing credentials are a terminal state, not a transient network
            // failure. Do not schedule an endless retry loop without a session.
            currentJob?.cancel()
            currentJob = null
            longPollController.updateCurrentState(LongPollState.Stopped)
            stopSelf()
            return
        }

        throwable.printStackTrace()

        coroutineScope.launch {
            delay(5.seconds)
            startJob()
        }

        longPollController.updateCurrentState(LongPollState.Exception)
    }

    override fun onDestroy() {
        logger.debug(this::class, "STATE: onDestroy()")
        longPollController.updateCurrentState(LongPollState.Stopped)
        try {
            AppSettings.edit { putBoolean(KEY_LONG_POLL_WAS_DESTROYED, true) }
            job.cancel()
        } catch (e: Exception) {
            e.printStackTrace()
        }
        _runningState.value = false
        super.onDestroy()
    }

    override fun onTrimMemory(level: Int) {
        logger.debug(this::class, "STATE: onTrimMemory(): Level: $level")
        super.onTrimMemory(level)
    }

    companion object {
        private val _runningState = MutableStateFlow(false)
        val runningState: StateFlow<Boolean> = _runningState.asStateFlow()

        const val TAG = "LongPollTask"

        private const val STATE_TAG = "LongPollServiceState"

        const val KEY_LONG_POLL_WAS_DESTROYED = "long_poll_was_destroyed"

        private const val NOTIFICATION_ID = 1001
    }
}

private data class LongPollException(override val message: String) : Throwable()
private class NoAccessTokenException : Throwable()
private class AccountChangedException : Throwable()
