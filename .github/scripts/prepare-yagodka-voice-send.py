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


def patch_regex(path: str, pattern: str, replacement: str, label: str) -> None:
    import re
    target = root / path
    source = target.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, lambda _: replacement, source, count=1)
    if count != 1:
        raise RuntimeError(f"{label}: expected one regex anchor in {path}, found {count}")
    target.write_text(updated, encoding="utf-8")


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

    suspend fun saveMessageFile(file: String) = AccountRequestContext.withAccount(sessionContext.activeAccountId) { filesService.save(mapOf("file" to file)) }

    /** Uploads a VK audio_message and returns the attachment ready for messages.send. */
    suspend fun uploadVoiceMessage(peerId: Long, file: File): VkAudioMessageDomain =
        withContext(Dispatchers.IO) {
            require(file.isFile && file.length() > 0L) { "Голосовой файл пуст или недоступен." }
            val accountId = sessionContext.activeAccountId
            require(accountId > 0L) { "Нет активного аккаунта для отправки голосового сообщения." }

            val uploadServer = AccountRequestContext.withAccount(accountId) {
                filesService.getUploadServer(mapOf("peer_id" to peerId.toString(), "type" to "audio_message"))
            }.requireSuccess().requireResponse()

            val part = MultipartBody.Part.createFormData(
                "file",
                file.name,
                file.asRequestBody("audio/ogg".toMediaType())
            )
            val uploaded = filesService.upload(uploadServer.uploadUrl, part).requireSuccess()
            val uploadToken = uploaded.file
                ?: throw IOException(uploaded.error ?: "VK не принял голосовой файл.")

            val saved = AccountRequestContext.withAccount(accountId) {
                filesService.save(mapOf("file" to uploadToken))
            }.requireSuccess().requireResponse()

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

# MessagesRequest audio_message serialization is installed once by prepare-yagodka.py.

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
    """    fun onAttachmentButtonClicked()""",
    """    fun onAttachmentButtonClicked()
    fun onVoiceMessageRecorded(file: File)""",
    "viewmodel voice callback contract"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """import dev.meloda.fast.data.UserConfig""",
    """import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.api.files.FilesRepository""",
    "viewmodel files repository import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """import dev.meloda.fast.model.api.domain.VkMessage""",
    """import dev.meloda.fast.model.api.domain.VkAttachment
import dev.meloda.fast.model.api.domain.VkMessage""",
    "viewmodel attachment import"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """    private val convoUseCase: ConvoUseCase,""",
    """    private val filesRepository: FilesRepository,
    private val convoUseCase: ConvoUseCase,""",
    "viewmodel files repository injection"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """    override fun onMessageInputChanged(newText: TextFieldValue) {""",
    """    override fun onVoiceMessageRecorded(file: File) {
        val key = runCatching { file.canonicalPath }.getOrDefault(file.absolutePath)
        if (key in sentVoiceFiles || !sendingVoiceFiles.add(key)) return
        val peerId = screenState.value.convoId
        if (peerId <= 0L || !file.isFile || file.length() <= 0L) {
            sendingVoiceFiles.remove(key)
            Toast.makeText(applicationContext, "Голосовая запись недоступна для отправки.", Toast.LENGTH_LONG).show()
            return
        }
        viewModelScope.launch {
            try {
                val voiceMessage = filesRepository.uploadVoiceMessage(peerId, file)
                sendMessage(
                    attachments = listOf(voiceMessage),
                    messageText = null,
                    onSuccess = {
                        sentVoiceFiles.add(key)
                        val studioFolder = File(applicationContext.filesDir, "voice-studio").absolutePath
                        if (!key.startsWith(studioFolder + File.separator)) file.delete()
                        Toast.makeText(applicationContext, "Голосовое сообщение отправлено.", Toast.LENGTH_SHORT).show()
                    },
                    onFailure = { failure ->
                        preserveVoiceFileForRetry(file)
                        Toast.makeText(
                            applicationContext,
                            "Не удалось отправить голосовое. Запись сохранена: ${failure}. Повторите отправку из Voice Studio.",
                            Toast.LENGTH_LONG
                        ).show()
                    },
                    onComplete = { sendingVoiceFiles.remove(key) }
                )
            } catch (error: Exception) {
                preserveVoiceFileForRetry(file)
                sendingVoiceFiles.remove(key)
                val reason = error.message?.replace(Regex("[\\r\\n\\t]+"), " ")?.take(180)
                val message = if (reason.isNullOrBlank()) {
                    "Не удалось загрузить голосовое. Проверьте подключение; запись сохранена для повтора."
                } else {
                    "Не удалось загрузить голосовое: $reason. Запись сохранена для повтора."
                }
                Toast.makeText(applicationContext, message, Toast.LENGTH_LONG).show()
            }
        }
    }

    private fun preserveVoiceFileForRetry(file: File) {
        runCatching {
            val directory = File(applicationContext.filesDir, "voice-studio")
            if (!directory.exists()) directory.mkdirs()
            val directoryPath = directory.canonicalPath
            if (file.canonicalPath.startsWith(directoryPath + File.separator)) return
            val target = File(directory, "failed-${System.currentTimeMillis()}.ogg")
            file.copyTo(target, overwrite = false)
        }
    }

    override fun onMessageInputChanged(newText: TextFieldValue) {""",
    "viewmodel voice upload callback"
)
# Patch the sendMessage body as a single region. Earlier ordered generators may
# already have adjusted its signature, so do not depend on a pristine declaration.
def patch_send_message() -> None:
    import re
    path = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
    target = root / path
    source = target.read_text(encoding="utf-8")

    # The pinned upstream version declares sendMessage() without parameters.
    # Earlier pipeline stages can alter formatting, so match the declaration
    # independently of its current parameter list.
    match = re.search(r"(?m)^([ \t]*)private fun sendMessage\s*\(([^)]*)\)\s*\{", source)
    if not match:
        raise RuntimeError("sendMessage declaration not found in " + path)

    indent, params = match.group(1), match.group(2)
    if "attachments:" not in params or "messageText:" not in params:
        declaration = (
            indent
            + "private fun sendMessage(\n"
            + indent + "    attachments: List<VkAttachment>? = null,\n"
            + indent + "    messageText: String? = screenState.value.message.text\n"
            + indent + ") {"
        )
        source = source[:match.start()] + declaration + source[match.end():]
        match = re.search(r"(?m)^([ \t]*)private fun sendMessage\s*\(([^)]*)\)\s*\{", source)
        if not match:
            raise RuntimeError("sendMessage declaration lost after signature update")

    body_start = match.end()
    next_function = re.search(r"(?m)^    private fun ", source[body_start:])
    body_end = body_start + next_function.start() if next_function else len(source)
    body = source[body_start:body_end]

    body, count = re.subn(
        r"lastMessageText\s*=\s*screenState\.value\.message\.text",
        "lastMessageText = messageText",
        body,
        count=1
    )
    if count != 1:
        raise RuntimeError("sendMessage text source anchor not found")

    body, count = re.subn(
        r"(?m)^(\s*)text\s*=\s*lastMessageText,",
        r"\1text = messageText,",
        body,
        count=1
    )
    if count != 1:
        raise RuntimeError("optimistic voice message text anchor not found")

    # The pinned upstream method has two attachment=null arguments:
    # one on the optimistic VkMessage and one on messagesUseCase.sendMessage.
    # Both must receive the optional attachment list. Keep the operation idempotent.
    body, replaced = re.subn(
        r"attachments\s*=\s*null",
        "attachments = attachments",
        body
    )
    remaining_nulls = len(re.findall(r"attachments\s*=\s*null", body))
    if remaining_nulls:
        raise RuntimeError("sendMessage still contains null attachment arguments")
    attachment_assignments = len(re.findall(r"attachments\s*=\s*attachments", body))
    if attachment_assignments < 2:
        raise RuntimeError(
            "sendMessage must forward attachments to both optimistic message and VK request; "
            f"found {attachment_assignments} attachment assignments"
        )

    source = source[:body_start] + body + source[body_end:]
    target.write_text(source, encoding="utf-8")


patch_send_message()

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
# Import insertion is tolerant of upstream import reordering and earlier UI patches.
input_bar_path = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
input_bar_source = input_bar_path.read_text(encoding="utf-8")
gesture_imports = [
    "import androidx.compose.foundation.layout.Box",
    "import androidx.compose.foundation.gestures.detectTapGestures",
]
missing_imports = [line for line in gesture_imports if line not in input_bar_source]
if missing_imports:
    package_end = input_bar_source.find("\n")
    if package_end < 0:
        raise RuntimeError("InputBar.kt package declaration is missing")
    input_bar_source = input_bar_source[:package_end + 1] + "\n".join(missing_imports) + "\n" + input_bar_source[package_end + 1:]
    input_bar_path.write_text(input_bar_source, encoding="utf-8")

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
                                detectTapGestures(
                                    onTap = { onActionButtonClicked() },
                                    onLongPress = {
                                        if (actionMode != ActionMode.RECORD_AUDIO) {
                                            onActionButtonClicked()
                                            return@detectTapGestures
                                        }
                                        val hasPermission = ContextCompat.checkSelfPermission(
                                            context,
                                            Manifest.permission.RECORD_AUDIO
                                        ) == PackageManager.PERMISSION_GRANTED
                                        if (!hasPermission) {
                                            permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                                            return@detectTapGestures
                                        }
                                        val started = runCatching {
                                            voiceRecorder.start()
                                            true
                                        }.getOrElse {
                                            Toast.makeText(context, it.message ?: "Не удалось начать запись.", Toast.LENGTH_SHORT).show()
                                            false
                                        }
                                        isRecordingVoice = started
                                    },
                                    onPress = {
                                        val released = tryAwaitRelease()
                                        if (isRecordingVoice) {
                                            isRecordingVoice = false
                                            if (released) {
                                                val recordedFile = voiceRecorder.stop()
                                                if (recordedFile != null) {
                                                    onVoiceMessageRecorded(recordedFile)
                                                } else {
                                                    Toast.makeText(context, "Запись слишком короткая или превышает допустимый размер.", Toast.LENGTH_SHORT).show()
                                                }
                                            } else {
                                                voiceRecorder.cancel()
                                            }
                                            recordingElapsedMillis = 0L
                                            amplitudeSamples = emptyList()
                                        }
                                    }
                                )
                            },
                        contentAlignment = Alignment.Center
                    ) {
                        AnimatedContent(""",
    "input bar press hold recorder"
)


# The action icon's surrounding Compose layout is modified by earlier UI
# generators. Tint is cosmetic, so apply it only when the expected Icon shape exists.
input_bar_source = input_bar_path.read_text(encoding="utf-8")
import re
tinted_source, tint_count = re.subn(
    r'(contentDescription = null,\\s*tint = )MaterialTheme\\.colorScheme\\.primary',
    r'\\1if (isRecordingVoice) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary',
    input_bar_source,
    count=1
)
if tint_count:
    input_bar_path.write_text(tinted_source, encoding="utf-8")

patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """        Row(
            modifier = Modifier
                .fillMaxWidth()
                .heightIn(min = 48.dp)
                .imeNestedScroll(),""",
    """        AnimatedVisibility(visible = isRecordingVoice) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "●  ЗАПИСЬ  ·  ${formatVoiceDuration(recordingElapsedMillis)}",
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.labelLarge
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "Отпустите — отправить  ·  Смахните — отменить",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.labelSmall
                )
            }
        }

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .heightIn(min = 48.dp)
                .imeNestedScroll(),""",
    "recording status and send/cancel hint"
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
    "@OptIn(ExperimentalLayoutApi::class, ExperimentalHazeMaterialsApi::class)",
    "input bar gesture API opt-in"
)

patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """            ActionMode.RECORD_AUDIO -> {
                screenState.setValue { it.copy(actionMode = ActionMode.RECORD_VIDEO) }
            }

            ActionMode.RECORD_VIDEO -> {
                screenState.setValue { it.copy(actionMode = ActionMode.RECORD_AUDIO) }
            }""",
    """            ActionMode.RECORD_AUDIO, ActionMode.RECORD_VIDEO -> Unit""",
    "remove audio/video mode toggle; recording is handled by press-and-hold"
)

print("Installed VK voice-message upload, attachment serialization, hold-to-record composer, swipe cancellation, and message sending.")


# Voice Studio -> existing conversation composer bridge.
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """class MessagesHistoryViewModelImpl(""",
    """private typealias VoiceSendCompletion = () -> Unit
private typealias VoiceSendFailure = (State.Error) -> Unit

class MessagesHistoryViewModelImpl(""",
    "voice send callback type aliases"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """    private var lastMessageText: String? = null""",
    """    private var lastMessageText: String? = null
    private val sendingVoiceFiles = mutableSetOf<String>()
    private val sentVoiceFiles = mutableSetOf<String>()""",
    "voice send duplicate guards"
)

# Extend the existing sendMessage completion callbacks so temporary voice files
# are removed only after VK confirms messages.send success.
vm_path = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
vm_source = vm_path.read_text(encoding="utf-8")
import re
send_match = re.search(r"(?m)^([ \t]*)private fun sendMessage\s*\(([^)]*)\)\s*\{", vm_source)
if not send_match:
    raise RuntimeError("sendMessage declaration missing while adding voice completion callbacks")
indent, params = send_match.group(1), send_match.group(2)
if "onComplete:" not in params:
    new_decl = (
        indent + "private fun sendMessage(\n"
        + indent + "    attachments: List<VkAttachment>? = null,\n"
        + indent + "    messageText: String? = screenState.value.message.text,\n"
        + indent + "    onSuccess: VoiceSendCompletion = {},\n"
        + indent + "    onFailure: VoiceSendFailure = {},\n"
        + indent + "    onComplete: VoiceSendCompletion = {}\n"
        + indent + ") {"
    )
    vm_source = vm_source[:send_match.start()] + new_decl + vm_source[send_match.end():]
    send_match = re.search(r"(?m)^([ \t]*)private fun sendMessage\s*\(([^)]*)\)\s*\{", vm_source)
    body_start = send_match.end()
    next_function = re.search(r"(?m)^    private fun ", vm_source[body_start:])
    body_end = body_start + next_function.start() if next_function else len(vm_source)
    body = vm_source[body_start:body_end]
    old_any = "any = { sendingMessages.remove(newMessage) },"
    if body.count(old_any) != 1:
        raise RuntimeError("sendMessage completion anchor missing")
    body = body.replace(old_any, "any = { sendingMessages.remove(newMessage); onComplete() },", 1)
    old_error = """                    syncUiMessages()
                },
                success = { response ->"""
    if body.count(old_error) != 1:
        raise RuntimeError("sendMessage error callback anchor missing")
    body = body.replace(old_error, """                    syncUiMessages()
                    onFailure(error)
                },
                success = { response ->""", 1)
    old_success = """                    syncUiMessages()
                }
            )
        }
    }"""
    if body.count(old_success) != 1:
        raise RuntimeError("sendMessage success callback anchor missing")
    body = body.replace(old_success, """                    syncUiMessages()
                    onSuccess()
                }
            )
        }
    }""", 1)
    vm_source = vm_source[:body_start] + body + vm_source[body_end:]
    vm_path.write_text(vm_source, encoding="utf-8")

# Carry the selected file path through the existing typed MessagesHistory route.
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/model/MessagesHistoryArguments.kt",
    """data class MessagesHistoryArguments(val convoId: Long) : Parcelable""",
    """data class MessagesHistoryArguments(
    val convoId: Long,
    val voiceFilePath: String? = null
) : Parcelable""",
    "messages history voice route argument"
)
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/navigation/MessagesHistoryNavigation.kt",
    """fun NavController.navigateToMessagesHistory(convoId: Long) {
    this.navigate(MessagesHistory(MessagesHistoryArguments(convoId)))
}""",
    """fun NavController.navigateToMessagesHistory(convoId: Long) {
    navigateToMessagesHistory(convoId, null)
}

fun NavController.navigateToMessagesHistory(convoId: Long, voiceFilePath: String?) {
    this.navigate(MessagesHistory(MessagesHistoryArguments(convoId, voiceFilePath)))
}""",
    "messages history voice navigation"
)

# Automatically hand the one-shot file argument to the existing ViewModel handler.
patch(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    """        screenState.setValue { old -> old.copy(convoId = arguments.convoId) }""",
    """        screenState.setValue { old -> old.copy(convoId = arguments.convoId) }

        val voiceFilePath = arguments.voiceFilePath
        if (!voiceFilePath.isNullOrBlank() &&
            savedStateHandle.get<String>("voice_file_consumed") != voiceFilePath
        ) {
            savedStateHandle["voice_file_consumed"] = voiceFilePath
            onVoiceMessageRecorded(File(voiceFilePath))
        }""",
    "messages history consume pending studio recording"
)

# Thread the existing navigation callback from the Media Hub to the typed route.
# The profile navigation generator may format the same destination with extra
# initialTab arguments; target only the typed Media Hub route, not profile shortcuts.
main_screen_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_screen_source = main_screen_path.read_text(encoding="utf-8")
import re
media_route_pattern = r'(composable<YagodkaMediaHub>\s*\{\s*YagodkaMediaHubScreen\()([^)]*)(\))'
def add_voice_route_callback(match):
    args = match.group(2).strip().rstrip(",")
    if "onNavigateToMessagesHistory" in args:
        return match.group(0)
    separator = ",\n" if args else ""
    return match.group(1) + args + separator + "                                onNavigateToMessagesHistory = onNavigateToMessagesHistory" + match.group(3)
main_screen_source, media_route_count = re.subn(
    media_route_pattern,
    add_voice_route_callback,
    main_screen_source,
    count=1,
    flags=re.DOTALL
)
if media_route_count != 1:
    raise RuntimeError("Media Hub typed destination callback anchor missing or ambiguous")
main_screen_path.write_text(main_screen_source, encoding="utf-8")
patch(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    """    onNavigateToMessagesHistory: (convoId: Long) -> Unit,""",
    """    onNavigateToMessagesHistory: (convoId: Long, voiceFilePath: String?) -> Unit,""",
    "main graph voice navigation callback"
)
root_screen_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
if root_screen_path.is_file():
    patch(
        "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
        """                                onNavigateToMessagesHistory = navController::navigateToMessagesHistory,""",
        """                                onNavigateToMessagesHistory = { peerId, voiceFilePath ->
                                        navController.navigateToMessagesHistory(peerId, voiceFilePath)
                                    },""",
        "root route file forwarding"
    )
else:
    print("Skipping legacy RootScreen voice-route forwarding; current YAGODKA navigation is separate.")

print("Voice Studio now selects an existing conversation and opens its composer with the selected local file; VK upload/send remains on the existing repository and messages.send path.")
