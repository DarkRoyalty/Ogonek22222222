package com.vknofeelings.app.data

import android.content.Context
import android.content.Intent
import dev.meloda.fast.data.AccountSessionContext
import dev.meloda.fast.data.AccountLifecycleCoordinator
import dev.meloda.fast.data.SessionVault
import dev.meloda.fast.data.AccountCacheCleaner
import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.db.AccountsRepository
import dev.meloda.fast.service.longpolling.LongPollingService
import dev.meloda.fast.service.OnlineService
import com.vknofeelings.app.diagnostics.YagodkaDiagnostics
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

/**
 * Coordinates the native account lifecycle.
 *
 * Website login in WebView is intentionally outside this manager: website cookies
 * are not native API credentials and are never imported into the session vault.
 */
class NativeAccountSessionManager(
    context: Context,
    private val sessionRestorer: FastMessengerSessionRestorer,
    private val accountsRepository: AccountsRepository,
    private val sessionVault: SessionVault,
    private val cacheCleaner: AccountCacheCleaner,
    private val accountSessionContext: AccountSessionContext,
    private val lifecycleCoordinator: AccountLifecycleCoordinator
) {
    private val appContext = context.applicationContext

    suspend fun restoreActive(): Boolean = lifecycleCoordinator.withLifecycleLock {
        stopBackgroundServices()
        YagodkaDiagnostics.record("NATIVE_SESSION", "Restore active native session started")
        val restored = sessionRestorer.restore()
        YagodkaDiagnostics.record("NATIVE_SESSION", "Restore active native session result=$restored")
        if (restored) startLongPoll()
        restored
    }

    suspend fun switchTo(accountId: Long): Boolean = lifecycleCoordinator.withLifecycleLock {
        require(accountId > 0L) { "accountId must be positive" }
        val previousAccountId = accountSessionContext.activeAccountId
        YagodkaDiagnostics.record("NATIVE_SESSION", "Account switch requested; targetIdPresent=${accountId > 0L}")
        stopBackgroundServices()

        val restored = sessionRestorer.restore(accountId)
        if (restored) {
            if (previousAccountId != accountId) {
                cacheCleaner.clearForAccountSwitch(previousAccountId.takeIf { it > 0L })
            }
            YagodkaDiagnostics.record("NATIVE_SESSION", "Account switch restored successfully")
            startLongPoll()
            true
        } else {
            // If the requested account could not be restored, recover the previous
            // active account rather than leaving the app in a half-switched state.
            if (previousAccountId > 0L && sessionRestorer.restore(previousAccountId)) {
                startLongPoll()
            }
            false
        }
    }

    suspend fun logout(removeSavedCredentials: Boolean = false) = lifecycleCoordinator.withLifecycleLock {
        val accountId = accountSessionContext.activeAccountId
        stopBackgroundServices()
        cacheCleaner.clearAll(accountId.takeIf { it > 0L })

        if (removeSavedCredentials && accountId > 0L) {
            sessionVault.remove(accountId)
            accountsRepository.clearLegacyCredentials(accountId)
        }

        accountSessionContext.clear(accountId.takeIf { it > 0L })
        UserConfig.clear()
        YagodkaDiagnostics.record("NATIVE_SESSION", "Native session logged out; savedCredentialsRemoved=$removeSavedCredentials")
    }

    suspend fun getSavedAccounts() = accountsRepository.getAccounts()

    /**
     * Returns only account identifiers that have a restorable native session.
     * Credential material is never exposed to the UI layer.
     */
    suspend fun getAvailableAccountIds(): List<Long> = withContext(Dispatchers.IO) {
        accountsRepository.getAccounts()
            .asSequence()
            .filter { account ->
                account.accessToken.isNotBlank() || sessionVault.read(account.userId) != null
            }
            .map { it.userId }
            .toList()
    }

    private fun startLongPoll() {
        YagodkaDiagnostics.record("LONG_POLL", "Start Long Poll service requested")
        appContext.startService(Intent(appContext, LongPollingService::class.java))
    }

    private suspend fun stopBackgroundServices() {
        stopLongPoll()
        stopOnlineService()
    }

    private suspend fun stopOnlineService() {
        appContext.stopService(Intent(appContext, OnlineService::class.java))
        val stopped = withTimeoutOrNull(5_000L) {
            OnlineService.runningState.first { isRunning -> !isRunning }
            true
        } ?: false
        check(stopped) { "Online service did not stop; refusing to switch account credentials" }
    }

    private suspend fun stopLongPoll() {
        YagodkaDiagnostics.record("LONG_POLL", "Stop Long Poll service requested; currentlyRunning=${LongPollingService.runningState.value}")
        if (!LongPollingService.runningState.value) {
            appContext.stopService(Intent(appContext, LongPollingService::class.java))
            return
        }
        appContext.stopService(Intent(appContext, LongPollingService::class.java))
        val stopped = withTimeoutOrNull(5_000L) {
            LongPollingService.runningState.first { isRunning -> !isRunning }
            true
        } ?: false
        check(stopped) { "Long Poll did not stop; refusing to switch account credentials" }
    }
}
