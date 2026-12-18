#!/usr/bin/env python3
"""Wire Android document picker, pending attachment queue and official VK uploads."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative, old, new):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

def write(relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

write(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/model/PendingMessageAttachment.kt",
    """package dev.meloda.fast.messageshistory.model

import java.io.File

data class PendingMessageAttachment(
    val file: File,
    val name: String,
    val mimeType: String,
    val sizeBytes: Long
)
"""
)

# Expose the existing VK documents upload-server endpoint.
patch(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt",
    "    suspend fun uploadFile(url: String, file: MultipartBody.Part) = filesService.upload(url, file)\n",
    """    suspend fun getMessagesUploadServer(peerId: Long, type: String) =
        filesService.getUploadServer(
            mapOf("peer_id" to peerId.toString(), "type" to type)
        )

    suspend fun uploadFile(url: String, file: MultipartBody.Part) = filesService.upload(url, file)
"""
)

# Serialize VK attachment IDs in messages.send.
patch(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt",
    """            // TODO: 05/05/2024, Danil Nikolaev: add attachments
//            attachments?.let {
//                this["attachment"] = it.joinToString() { attachment ->
//                    attachment.asString(true)
//                }
//            }
""",
    """            attachments?.takeIf { it.isNotEmpty() }?.let { values ->
                this["attachment"] = values.joinToString(separator = ",") { it.toString() }
            }
"""
)

iface = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
patch(iface, "    val imagesToPreload: StateFlow<List<String>>\n",
      "    val imagesToPreload: StateFlow<List<String>>\n    val pendingAttachments: StateFlow<List<dev.meloda.fast.messageshistory.model.PendingMessageAttachment>>\n    val isUploadingAttachments: StateFlow<Boolean>\n")
patch(iface, "    fun onAttachmentButtonClicked()\n",
      "    fun onAttachmentButtonClicked()\n    fun onAttachmentsPicked(items: List<dev.meloda.fast.messageshistory.model.PendingMessageAttachment>)\n    fun onPendingAttachmentRemoved(path: String)\n")

vm = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
patch(vm, "import android.widget.Toast\n",
"""import android.widget.Toast
import com.slack.eithernet.ApiResult
import dev.meloda.fast.data.api.files.FilesRepository
import dev.meloda.fast.data.api.photos.PhotosRepository
import dev.meloda.fast.data.api.videos.VideosRepository
import dev.meloda.fast.messageshistory.model.PendingMessageAttachment
import dev.meloda.fast.model.api.domain.VkAttachment
import dev.meloda.fast.model.api.domain.VkFileDomain
import dev.meloda.fast.model.api.domain.VkVideoDomain
import dev.meloda.fast.model.api.requests.PhotosSaveMessagePhotoRequest
import okhttp3.MultipartBody
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.asRequestBody
""")
patch(vm,
"""    private val applicationContext: Context,
    private val messagesUseCase: MessagesUseCase,
""",
"""    private val applicationContext: Context,
    private val messagesUseCase: MessagesUseCase,
    private val photosRepository: PhotosRepository,
    private val filesRepository: FilesRepository,
    private val videosRepository: VideosRepository,
""")
patch(vm, "    override val imagesToPreload = MutableStateFlow<List<String>>(emptyList())\n",
"""    override val imagesToPreload = MutableStateFlow<List<String>>(emptyList())
    override val pendingAttachments = MutableStateFlow<List<PendingMessageAttachment>>(emptyList())
    override val isUploadingAttachments = MutableStateFlow(false)
""")
patch(vm,
"""    override fun onAttachmentButtonClicked() {

    }
""",
"""    override fun onAttachmentButtonClicked() {
        // MessagesHistoryRoute launches the Android system document picker.
    }

    override fun onAttachmentsPicked(items: List<PendingMessageAttachment>) {
        val accepted = items.filter { it.file.isFile && it.file.exists() && it.file.length() > 0L }
        if (accepted.isEmpty()) return
        val combined = (pendingAttachments.value + accepted).distinctBy { it.file.absolutePath }
        if (combined.size > 10) {
            Toast.makeText(applicationContext, "В одном сообщении можно отправить не более 10 вложений.", Toast.LENGTH_LONG).show()
        }
        val retained = combined.take(10)
        combined.drop(10).forEach { it.file.delete() }
        pendingAttachments.setValue { retained }
        screenState.setValue { old -> old.copy(actionMode = ActionMode.SEND) }
    }

    override fun onPendingAttachmentRemoved(path: String) {
        pendingAttachments.update { current ->
            current.filterNot { it.file.absolutePath == path }.also { remaining ->
                if (remaining.isEmpty() && screenState.value.message.text.isBlank()) {
                    screenState.setValue { old -> old.copy(actionMode = ActionMode.RECORD_AUDIO) }
                }
            }
        }
    }
""")
patch(vm,
"""                        newText.text.trim().isEmpty() -> ActionMode.RECORD_AUDIO
                        else -> ActionMode.SEND
""",
"""                        newText.text.trim().isEmpty() && pendingAttachments.value.isEmpty() -> ActionMode.RECORD_AUDIO
                        else -> ActionMode.SEND
""")

# Wrap the established send flow with uploads; preserve its reply/optimistic-message logic.
source = (root / vm).read_text(encoding="utf-8")
start = "    private fun sendMessage() {\n"
end = "    private fun confirmDeleteCurrentEditMessage() {\n"
if source.count(start) != 1 or source.count(end) != 1:
    raise RuntimeError("Cannot safely locate sendMessage() block")
a = source.index(start)
b = source.index(end, a)
old_block = source[a:b]
body = old_block.replace(
    "private fun sendMessage() {",
    "private fun sendMessageWithAttachments(attachments: List<VkAttachment>?) {",
    1
)
body = body.replace("attachments = null,", "attachments = attachments,")
body = body.replace(
    "success = { response ->",
    "success = { response ->\n                    pendingAttachments.value.forEach { it.file.delete() }\n                    pendingAttachments.setValue { emptyList() }",
    1
)
wrapper = """    private fun sendMessage() {
        if (isUploadingAttachments.value) return
        val pending = pendingAttachments.value.toList()
        if (screenState.value.message.text.isBlank() && pending.isEmpty()) return
        viewModelScope.launch {
            isUploadingAttachments.setValue { true }
            try {
                val uploaded = pending.map { uploadPendingAttachment(it) }
                sendMessageWithAttachments(uploaded)
            } catch (error: Exception) {
                Toast.makeText(
                    applicationContext,
                    "Не удалось загрузить вложение: " + (error.message ?: "ошибка VK"),
                    Toast.LENGTH_LONG
                ).show()
            } finally {
                isUploadingAttachments.setValue { false }
            }
        }
    }

    private suspend fun uploadPendingAttachment(item: PendingMessageAttachment): VkAttachment {
        val file = item.file
        require(file.exists() && file.isFile && file.length() > 0L) { "Файл недоступен: " + item.name }
        val peerId = screenState.value.convoId
        val mediaType = item.mimeType.toMediaType()

        return when {
            item.mimeType.startsWith("image/") -> {
                val uploadServer = when (val result = photosRepository.getMessagesUploadServer(peerId)) {
                    is ApiResult.Success -> result.value.response
                    else -> null
                } ?: error("VK не выдал сервер загрузки фото")
                val part = MultipartBody.Part.createFormData(
                    "photo", item.name, file.asRequestBody(mediaType)
                )
                val uploaded = when (val result = photosRepository.uploadPhoto(uploadServer.uploadUrl, part)) {
                    is ApiResult.Success -> result.value
                    else -> error("VK не принял фото: " + result)
                }
                val saved = photosRepository.saveMessagePhoto(
                    PhotosSaveMessagePhotoRequest(uploaded.photo, uploaded.server, uploaded.hash)
                )
                val photo = when (saved) {
                    is ApiResult.Success -> saved.value.response?.firstOrNull()
                    else -> null
                } ?: error("VK не сохранил фото")
                photo.toDomain()
            }

            item.mimeType.startsWith("video/") -> {
                val saveResponse = when (val result = videosRepository.save()) {
                    is ApiResult.Success -> result.value.response
                    else -> null
                } ?: error("VK не выдал сервер загрузки видео")
                val part = MultipartBody.Part.createFormData(
                    "video_file", item.name, file.asRequestBody(mediaType)
                )
                val uploaded = when (val result = videosRepository.upload(saveResponse.uploadUrl, part)) {
                    is ApiResult.Success -> result.value
                    else -> error("VK не принял видео: " + result)
                }
                if (!uploaded.error.isNullOrBlank()) error("VK: " + uploaded.error)
                VkVideoDomain(
                    id = uploaded.videoid,
                    ownerId = uploaded.ownerid,
                    images = emptyList(),
                    firstFrames = null,
                    accessKey = saveResponse.accessKey,
                    title = saveResponse.title.ifBlank { item.name },
                    views = 0,
                    duration = 0,
                    isShortVideo = false
                )
            }

            else -> {
                val uploadServer = when (val result = filesRepository.getMessagesUploadServer(peerId, "doc")) {
                    is ApiResult.Success -> result.value.response
                    else -> null
                } ?: error("VK не выдал сервер загрузки документа")
                val part = MultipartBody.Part.createFormData(
                    "file", item.name, file.asRequestBody(mediaType)
                )
                val uploaded = when (val result = filesRepository.uploadFile(uploadServer.uploadUrl, part)) {
                    is ApiResult.Success -> result.value
                    else -> error("VK не принял документ: " + result)
                }
                val uploadFile = uploaded.file ?: error(uploaded.error ?: "VK не вернул файл")
                val saved = when (val result = filesRepository.saveMessageFile(uploadFile)) {
                    is ApiResult.Success -> result.value.response
                    else -> null
                } ?: error("VK не сохранил документ")
                saved.file?.toDomain() ?: error("VK не вернул сохранённый документ")
            }
        }
    }

"""
source = source[:a] + wrapper + body + source[b:]
(root / vm).write_text(source, encoding="utf-8")

route = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
patch(route, "import androidx.compose.runtime.Composable\n",
"""import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalContext
""")
patch(route, "import dev.meloda.fast.messageshistory.MessagesHistoryViewModel\n",
"""import dev.meloda.fast.messageshistory.MessagesHistoryViewModel
import dev.meloda.fast.messageshistory.model.PendingMessageAttachment
""")
patch(route, "    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()\n",
"""    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()
    val pendingAttachments by viewModel.pendingAttachments.collectAsStateWithLifecycle()
    val isUploadingAttachments by viewModel.isUploadingAttachments.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val attachmentPicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenMultipleDocuments()
    ) { uris ->
        viewModel.onAttachmentsPicked(uris.mapNotNull { uri -> copyPickedAttachment(context, uri) })
    }
""")
patch(route, "        onAttachmentButtonClicked = viewModel::onAttachmentButtonClicked,\n",
"""        onAttachmentButtonClicked = { attachmentPicker.launch(arrayOf("*/*")) },
        pendingAttachments = pendingAttachments,
        isUploadingAttachments = isUploadingAttachments,
        onPendingAttachmentRemoved = viewModel::onPendingAttachmentRemoved,
""")
route_source = (root / route).read_text(encoding="utf-8")
route_source += """
private fun copyPickedAttachment(context: Context, uri: Uri): PendingMessageAttachment? =
    runCatching {
        val resolver = context.contentResolver
        val mime = resolver.getType(uri) ?: "application/octet-stream"
        val displayName = resolver.query(
            uri,
            arrayOf(OpenableColumns.DISPLAY_NAME),
            null,
            null,
            null
        )?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }?.takeIf { it.isNotBlank() } ?: "attachment"
        val safeName = displayName.substringAfterLast('/').substringAfterLast('\\\\')
            .replace(Regex("[\\\\\\\\/:*?\\"<>|]"), "_")
            .take(120)
        val directory = java.io.File(context.cacheDir, "message-attachments").apply { mkdirs() }
        val extension = safeName.substringAfterLast('.', "").takeIf { it.isNotBlank() }
            ?: android.webkit.MimeTypeMap.getSingleton().getExtensionFromMimeType(mime).orEmpty()
        val target = java.io.File(
            directory,
            java.util.UUID.randomUUID().toString() +
                if (extension.isBlank()) "" else "." + extension
        )
        resolver.openInputStream(uri)?.use { input ->
            target.outputStream().use { output -> input.copyTo(output) }
        } ?: error("Не удалось прочитать файл")
        PendingMessageAttachment(target, safeName, mime, target.length())
    }.getOrNull()
"""
(root / route).write_text(route_source, encoding="utf-8")

screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
patch(screen, "import androidx.compose.runtime.Composable\n",
"""import androidx.compose.runtime.Composable
import dev.meloda.fast.messageshistory.model.PendingMessageAttachment
""")
patch(screen,
"""    showAttachmentButton: Boolean = false,
    showKeyboard: Boolean,
""",
"""    showAttachmentButton: Boolean = false,
    pendingAttachments: List<PendingMessageAttachment> = emptyList(),
    isUploadingAttachments: Boolean = false,
    onPendingAttachmentRemoved: (String) -> Unit = {},
    showKeyboard: Boolean,
""")
patch(screen,
"""                showAttachmentButton = showAttachmentButton,
                actionMode = screenState.actionMode,
""",
"""                showAttachmentButton = showAttachmentButton,
                pendingAttachments = pendingAttachments,
                isUploadingAttachments = isUploadingAttachments,
                onPendingAttachmentRemoved = onPendingAttachmentRemoved,
                actionMode = screenState.actionMode,
""")

inputBar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
patch(inputBar, "import androidx.compose.foundation.layout.width\n",
"""import androidx.compose.foundation.layout.width
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
""")
patch(inputBar, "import androidx.compose.material3.Icon\n",
"""import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import coil.compose.AsyncImage
import androidx.compose.ui.layout.ContentScale
""")
patch(inputBar, "import dev.meloda.fast.messageshistory.model.ActionMode\n",
"""import dev.meloda.fast.messageshistory.model.ActionMode
import dev.meloda.fast.messageshistory.model.PendingMessageAttachment
""")
patch(inputBar,
"""    showAttachmentButton: Boolean,
    actionMode: ActionMode,
""",
"""    showAttachmentButton: Boolean,
    pendingAttachments: List<PendingMessageAttachment> = emptyList(),
    isUploadingAttachments: Boolean = false,
    onPendingAttachmentRemoved: (String) -> Unit = {},
    actionMode: ActionMode,
""")
patch(inputBar,
"""        AnimatedVisibility(replyTitle != null) {
""",
"""        AnimatedVisibility(pendingAttachments.isNotEmpty() || isUploadingAttachments) {
            Column(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
                verticalArrangement = Arrangement.spacedBy(5.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    pendingAttachments.forEach { item ->
                        Surface(
                            shape = RoundedCornerShape(14.dp),
                            color = MaterialTheme.colorScheme.surfaceVariant
                        ) {
                            Row(
                                modifier = Modifier.padding(start = 10.dp, end = 3.dp, top = 5.dp, bottom = 5.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                if (item.mimeType.startsWith("image/")) {
                                    AsyncImage(
                                        model = item.file,
                                        contentDescription = item.name,
                                        modifier = Modifier.size(42.dp).clip(RoundedCornerShape(9.dp)),
                                        contentScale = ContentScale.Crop
                                    )
                                } else {
                                    Text(
                                        if (item.mimeType.startsWith("video/")) "ВИДЕО" else "ФАЙЛ",
                                        modifier = Modifier.padding(horizontal = 6.dp, vertical = 10.dp),
                                        color = MaterialTheme.colorScheme.primary,
                                        style = MaterialTheme.typography.labelSmall
                                    )
                                }
                                Column(modifier = Modifier.padding(horizontal = 6.dp)) {
                                    Text(item.name, style = MaterialTheme.typography.labelMedium, maxLines = 1)
                                    Text(
                                        if (item.sizeBytes >= 1048576L)
                                            "%.1f МБ".format(item.sizeBytes / 1048576.0)
                                        else (item.sizeBytes / 1024L).coerceAtLeast(1L).toString() + " КБ",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                                IconButton(
                                    onClick = { onPendingAttachmentRemoved(item.file.absolutePath) },
                                    enabled = !isUploadingAttachments
                                ) { Text("×") }
                            }
                        }
                    }
                }
                if (isUploadingAttachments) {
                    Text(
                        "Загружаем вложения в VK…",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.primary
                    )
                }
            }
        }

        AnimatedVisibility(replyTitle != null) {
""")
print("Picker, cache-backed queue, preview/removal, photo/document/video upload and messages.send serialization wired.")
