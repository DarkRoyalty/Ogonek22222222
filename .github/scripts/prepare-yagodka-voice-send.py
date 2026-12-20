#!/usr/bin/env python3
"""Wire recorded VK OGG/Opus voice notes into the message upload/send flow."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(path: str, old: str, new: str, label: str) -> None:
    target = root / path
    source = target.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor in {path}, found {count}")
    target.write_text(source.replace(old, new, 1), encoding="utf-8")


patch(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt",
    """import dev.meloda.fast.network.service.files.FilesService
import okhttp3.MultipartBody""",
    """import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkAudioMessageDomain
import dev.meloda.fast.network.RestApiError
import dev.meloda.fast.network.service.files.FilesService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
import java.io.IOException""",
    "files repository imports"
)
patch(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt",
    """    suspend fun uploadFile(url: String, file: MultipartBody.Part) = filesService.upload(url, file)

    suspend fun saveMessageFile(file: String) = filesService.save(mapOf("file" to file))

}""",
    """    suspend fun uploadFile(url: String, file: MultipartBody.Part) = filesService.upload(url, file)

    suspend fun saveMessageFile(file: String) = filesService.save(mapOf("file" to file))

    /** Uploads a VK audio_message and returns the attachment ready for messages.send. */
    suspend fun uploadVoiceMessage(peerId: Long, file: File): VkAudioMessageDomain =
        withContext(Dispatchers.IO) {
            require(file.isFile && file.length() > 0L) { "Голосовой файл пуст или недоступен." }

            val uploadServer = filesService.getUploadServer(
                mapOf("peer_id" to peerId.toString(), "type" to "audio_message")
            ).requireSuccess().requireResponse()

            val part = MultipartBody.Part.createFormData(
                "file",
                file.name,
                file.asRequestBody("audio/ogg".toMediaType())
            )
            val uploaded = filesService.upload(uploadServer.uploadUrl, part).requireSuccess()
            val uploadToken = uploaded.file
                ?: throw IOException(uploaded.error ?: "VK не принял голосовой файл.")

            val saved = filesService.save(mapOf("file" to uploadToken))
                .requireSuccess()
                .requireResponse()

            saved.voiceMessage?.toDomain()
                ?: throw IOException("VK не вернул audio_message после сохранения.")
        }

    private fun <T : Any> ApiResult<T, RestApiError>.requireSuccess(): T =
        when (this) {
            is ApiResult.Success -> value
            is ApiResult.Failure.NetworkFailure ->
                throw IOException("Сетевая ошибка при загрузке голосового сообщения.", error)
            is ApiResult.Failure.UnknownFailure ->
                throw IOException("Неизвестная ошибка VK API.", error)
            is ApiResult.Failure.HttpFailure ->
                throw IOException("HTTP $code при загрузке голосового сообщения: $error")
            is ApiResult.Failure.ApiFailure ->
                throw IOException("Ошибка VK API: $error")
        }

}""",
    "files repository voice upload"
)

patch(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt",
    """import dev.meloda.fast.model.api.domain.VkAttachment
import dev.meloda.fast.model.api.domain.VkMessage""",
    """import dev.meloda.fast.model.api.domain.VkAttachment
import dev.meloda.fast.model.api.domain.VkAudioMessageDomain
import dev.meloda.fast.model.api.domain.VkMessage""",
    "messages request imports"
)
patch(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt",
    """            // TODO: 05/05/2024, Danil Nikolaev: add attachments
//            attachments?.let {
//                this["attachment"] = it.joinToString() { attachment ->
//                    attachment.asString(true)
//                }
//            }""",
    """            attachments
                ?.mapNotNull { attachment ->
                    (attachment as? VkAudioMessageDomain)?.let { audio ->
                        buildString {
                            append("audio_message")
                            append(audio.ownerId)
                            append('_')
                            append(audio.id)
                            if (audio.accessKey.isNotBlank()) {
                                append('_')
                                append(audio.accessKey)
                            }
                        }
                    }
                }
                ?.takeIf { it.isNotEmpty() }
                ?.let { this["attachment"] = it.joinToString(",") }""",
    "messages.send audio attachment serialization"
)

patch(
    "feature/messageshistory/build.gradle.kts",
    """    implementation(projects.core.common)
    implementation(projects.core.domain)""",
    """    implementation(projects.core.common)
    implementation(projects.core.data)
    implementation(projects.core.domain)""",
    "messages history data dependency"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    """import kotlinx.coroutines.flow.StateFlow""",
    """import kotlinx.coroutines.flow.StateFlow
import java.io.File""",
    "viewmodel contract imports"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    """    fun onAttachmentButtonClicked()
    fun onMessageInputChanged(newText: TextFieldValue)""",
    """    fun onAttachmentButtonClicked()
    fun onVoiceMessageRecorded(file: File)
    fun onMessageInputChanged(newText: TextFieldValue)""",
    "viewmodel voice callback contract"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """import dev.meloda.fast.data.State
import dev.meloda.fast.data.UserConfig""",
    """import dev.meloda.fast.data.State
import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.api.files.FilesRepository""",
    "viewmodel files repository import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """import dev.meloda.fast.model.api.domain.VkMessage
import dev.meloda.fast.model.api.domain.VkPhotoDomain""",
    """import dev.meloda.fast.model.api.domain.VkAttachment
import dev.meloda.fast.model.api.domain.VkMessage
import dev.meloda.fast.model.api.domain.VkPhotoDomain""",
    "viewmodel attachment import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """    private val messagesUseCase: MessagesUseCase,
    private val convoUseCase: ConvoUseCase,""",
    """    private val messagesUseCase: MessagesUseCase,
    private val filesRepository: FilesRepository,
    private val convoUseCase: ConvoUseCase,""",
    "viewmodel files repository injection"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """    override fun onAttachmentButtonClicked() {

    }

    override fun onMessageInputChanged(newText: TextFieldValue) {""",
    """    override fun onAttachmentButtonClicked() {

    }

    override fun onVoiceMessageRecorded(file: File) {
        val peerId = screenState.value.convoId
        viewModelScope.launch {
            try {
                val voiceMessage = filesRepository.uploadVoiceMessage(peerId, file)
                sendMessage(attachments = listOf(voiceMessage), messageText = null)
            } catch (error: Exception) {
                Toast.makeText(
                    applicationContext,
                    "Не удалось отправить голосовое сообщение. Проверьте подключение и повторите попытку.",
                    Toast.LENGTH_LONG
                ).show()
            } finally {
                file.delete()
            }
        }
    }

    override fun onMessageInputChanged(newText: TextFieldValue) {""",
    "viewmodel voice upload callback"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """    private fun sendMessage() {
        lastMessageText = screenState.value.message.text""",
    """    private fun sendMessage(
        attachments: List<VkAttachment>? = null,
        messageText: String? = screenState.value.message.text
    ) {
        lastMessageText = messageText.orEmpty()""",
    "send message overload"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """            text = lastMessageText,""",
    """            text = messageText,""",
    "optimistic voice message text"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """            attachments = null,
            replyMessage = when {""",
    """            attachments = attachments,
            replyMessage = when {""",
    "optimistic voice attachment"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """            attachments = null,
            formatData = newMessage.formatData,""",
    """            attachments = newMessage.attachments,
            formatData = newMessage.formatData,""",
    "messages send attachment forwarding"
)

patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """package dev.meloda.fast.messageshistory.presentation

import androidx.compose.animation.AnimatedContent""",
    """package dev.meloda.fast.messageshistory.presentation

import android.Manifest
import android.content.pm.PackageManager
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedContent""",
    "input bar permission imports"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement""",
    """import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.ExperimentalTapGestureApi
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.awaitLongPressOrCancellation
import androidx.compose.foundation.layout.Arrangement""",
    "input bar gesture imports"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect""",
    """import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect""",
    "input bar effect imports"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester""",
    """import androidx.compose.ui.draw.clip
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.focus.FocusRequester""",
    "input bar pointer import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import androidx.core.view.HapticFeedbackConstantsCompat
import dev.chrisbanes.haze.HazeState""",
    """import androidx.core.content.ContextCompat
import androidx.core.view.HapticFeedbackConstantsCompat
import dev.chrisbanes.haze.HazeState""",
    "input bar permission helper import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import dev.meloda.fast.messageshistory.model.ActionMode
import dev.meloda.fast.ui.R""",
    """import dev.meloda.fast.messageshistory.model.ActionMode
import dev.meloda.fast.messageshistory.voice.YagodkaVoiceRecorder
import dev.meloda.fast.ui.R
import java.io.File""",
    "input bar recorder import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.core.view.HapticFeedbackConstantsCompat""",
    """import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.core.view.HapticFeedbackConstantsCompat""",
    "input bar pointer helpers"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """    onActionButtonClicked: () -> Unit = {},
    onReplyCloseClicked: () -> Unit = {},""",
    """    onActionButtonClicked: () -> Unit = {},
    onVoiceMessageRecorded: (File) -> Unit = {},
    onReplyCloseClicked: () -> Unit = {},""",
    "input bar voice callback"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """    val density = LocalDensity.current

    val theme = LocalThemeConfig.current""",
    """    val density = LocalDensity.current
    val voiceRecorder = remember(context) { YagodkaVoiceRecorder(context) }
    var isRecordingVoice by remember { mutableStateOf(false) }
    var recordingElapsedMillis by remember { mutableStateOf(0L) }
    var amplitudeSamples by remember { mutableStateOf(emptyList<Int>()) }
    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (!granted) {
            Toast.makeText(context, "Для записи голосовых сообщений нужен доступ к микрофону.", Toast.LENGTH_LONG).show()
        }
    }

    DisposableEffect(voiceRecorder) {
        onDispose { voiceRecorder.cancel() }
    }

    LaunchedEffect(isRecordingVoice) {
        while (isRecordingVoice) {
            recordingElapsedMillis = voiceRecorder.elapsedMillis()
            amplitudeSamples = (amplitudeSamples + voiceRecorder.readAmplitude()).takeLast(24)
            delay(50)
        }
    }

    val theme = LocalThemeConfig.current""",
    "input bar recorder state"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect""",
    """import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import kotlinx.coroutines.delay""",
    "input bar timer import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """                    placeholder = {
                        if (isRecordingVoice) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                amplitudeSamples.forEach { sample ->
                                    val barHeight = (4f + sample.coerceIn(0, 32767) / 32767f * 14f).dp
                                    Box(
                                        modifier = Modifier
                                            .padding(end = 2.dp)
                                            .width(2.dp)
                                            .height(barHeight)
                                            .clip(CircleShape)
                                            .background(MaterialTheme.colorScheme.primary)
                                    )
                                }
                                Text(
                                    text = "Запись " + formatVoiceDuration(recordingElapsedMillis) + " · ← отмена",
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                            }
                        } else {
                            Text(
                                text = stringResource(id = R.string.message_input_hint),
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    },""",
    "input bar recording hint"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """                    RippledClickContainer(
                        modifier = Modifier.size(36.dp),
                        shape = CircleShape,
                        onClick = {
                            onActionButtonClicked()
                            if (AppSettings.General.enableHaptic && actionMode.isRecord()) {
                                view.performHapticFeedback(HapticFeedbackConstantsCompat.CONTEXT_CLICK)
                            }
                        }
                    ) {
                        AnimatedContent(""",
    """                    Box(
                        modifier = Modifier
                            .size(36.dp)
                            .clip(CircleShape)
                            .background(
                                if (isRecordingVoice) MaterialTheme.colorScheme.error.copy(alpha = 0.16f)
                                else Color.Transparent
                            )
                            .pointerInput(actionMode) {
                                val cancelDistancePx = with(density) { 120.dp.toPx() }
                                awaitEachGesture {
                                    val down = awaitFirstDown(requireUnconsumed = false)
                                    val longPress = awaitLongPressOrCancellation(down.id)
                                    if (longPress == null) {
                                        onActionButtonClicked()
                                        return@awaitEachGesture
                                    }

                                    if (actionMode != ActionMode.RECORD_AUDIO) {
                                        onActionButtonClicked()
                                        return@awaitEachGesture
                                    }

                                    val hasPermission = ContextCompat.checkSelfPermission(
                                        context,
                                        Manifest.permission.RECORD_AUDIO
                                    ) == PackageManager.PERMISSION_GRANTED
                                    if (!hasPermission) {
                                        permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                                        return@awaitEachGesture
                                    }

                                    val started = runCatching {
                                        voiceRecorder.start()
                                        true
                                    }.getOrElse {
                                        Toast.makeText(context, it.message ?: "Не удалось начать запись.", Toast.LENGTH_SHORT).show()
                                        false
                                    }
                                    if (!started) return@awaitEachGesture

                                    isRecordingVoice = true
                                    var cancelled = false
                                    while (true) {
                                        val event = awaitPointerEvent()
                                        val change = event.changes.firstOrNull { it.id == down.id } ?: break
                                        if (down.position.x - change.position.x >= cancelDistancePx) {
                                            cancelled = true
                                            change.consume()
                                            break
                                        }
                                        if (!change.pressed) {
                                            change.consume()
                                            break
                                        }
                                        change.consume()
                                    }
                                    isRecordingVoice = false
                                    if (cancelled) {
                                        voiceRecorder.cancel()
                                        recordingElapsedMillis = 0L
                                        amplitudeSamples = emptyList()
                                    } else {
                                        val recordedFile = voiceRecorder.stop()
                                        recordingElapsedMillis = 0L
                                        amplitudeSamples = emptyList()
                                        if (recordedFile != null) {
                                            onVoiceMessageRecorded(recordedFile)
                                        } else {
                                            Toast.makeText(context, "Запись слишком короткая или превышает допустимый размер.", Toast.LENGTH_SHORT).show()
                                        }
                                    }
                                }
                            },
                        contentAlignment = Alignment.Center
                    ) {
                        AnimatedContent(""",
    "input bar press hold recorder"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """                                tint = MaterialTheme.colorScheme.primary
                            )
                        }

                    }""",
    """                                tint = if (isRecordingVoice) MaterialTheme.colorScheme.error
                                else MaterialTheme.colorScheme.primary
                            )
                        }
                    }""",
    "input bar recording icon tint"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """@Preview
@Composable
private fun InputBarPreview() {""",
    """private fun formatVoiceDuration(milliseconds: Long): String {
    val seconds = (milliseconds / 1_000L).coerceAtLeast(0L)
    return "%d:%02d".format(seconds / 60L, seconds % 60L)
}

@Preview
@Composable
private fun InputBarPreview() {""",
    "input bar recording duration formatter"
)

patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    """    onActionButtonClicked: () -> Unit = {},
    onEmojiButtonLongClicked: () -> Unit = {},""",
    """    onActionButtonClicked: () -> Unit = {},
    onVoiceMessageRecorded: (java.io.File) -> Unit = {},
    onEmojiButtonLongClicked: () -> Unit = {},""",
    "screen voice callback"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    """                onActionButtonClicked = onActionButtonClicked,
                onReplyCloseClicked = onReplyCloseClicked,""",
    """                onActionButtonClicked = onActionButtonClicked,
                onVoiceMessageRecorded = onVoiceMessageRecorded,
                onReplyCloseClicked = onReplyCloseClicked,""",
    "screen input bar voice callback"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    """        onActionButtonClicked = viewModel::onActionButtonClicked,
        onEmojiButtonLongClicked = viewModel::onEmojiButtonLongClicked,""",
    """        onActionButtonClicked = viewModel::onActionButtonClicked,
        onVoiceMessageRecorded = viewModel::onVoiceMessageRecorded,
        onEmojiButtonLongClicked = viewModel::onEmojiButtonLongClicked,""",
    "route voice callback"
)

patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    "@OptIn(ExperimentalLayoutApi::class, ExperimentalHazeMaterialsApi::class)",
    "@OptIn(ExperimentalLayoutApi::class, ExperimentalHazeMaterialsApi::class, ExperimentalTapGestureApi::class)",
    "input bar gesture API opt-in"
)

print("Installed VK voice-message upload, attachment serialization, hold-to-record composer, swipe cancellation, and message sending.")
