#!/usr/bin/env python3
"""Connect Android photo and document pickers to the existing VK upload APIs."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Expose the document upload-server endpoint through the repository already registered in Koin.
files_repository = "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt"
patch(files_repository,
    """    suspend fun uploadFile(url: String, file: MultipartBody.Part) = filesService.upload(url, file)
""",
    """    suspend fun getMessagesUploadServer(peerId: Long, type: String = "doc") =
        filesService.getUploadServer(
            mapOf(
                "peer_id" to peerId.toString(),
                "type" to type
            )
        )

    suspend fun uploadFile(url: String, file: MultipartBody.Part) = filesService.upload(url, file)
""")

interface = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
patch(interface,
    "package dev.meloda.fast.messageshistory\n\n",
    "package dev.meloda.fast.messageshistory\n\nimport android.net.Uri\n")
patch(interface,
    "    fun onAttachmentButtonClicked()\n",
    "    fun onAttachmentButtonClicked()\n    fun onPhotoSelected(uri: Uri)\n    fun onVideoSelected(uri: Uri)\n    fun onDocumentSelected(uri: Uri)\n")

view_model = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
patch(view_model,
    "import android.os.Bundle\n",
    "import android.os.Bundle\nimport android.net.Uri\nimport android.provider.OpenableColumns\n")
patch(view_model,
    "import android.provider.OpenableColumns\n",
    "import android.provider.OpenableColumns\nimport com.slack.eithernet.successOrElse\n")
patch(view_model,
    "import dev.meloda.fast.data.UserConfig\n",
    "import dev.meloda.fast.data.UserConfig\nimport dev.meloda.fast.data.api.photos.PhotosRepository\nimport dev.meloda.fast.data.api.videos.VideosRepository\n")
patch(view_model,
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkVideoDomain\nimport dev.meloda.fast.model.api.requests.PhotosSaveMessagePhotoRequest\n")
patch(view_model,
    "import kotlinx.coroutines.withContext\n",
    "import kotlinx.coroutines.withContext\nimport okhttp3.MediaType.Companion.toMediaTypeOrNull\nimport okhttp3.MultipartBody\nimport okhttp3.RequestBody.Companion.toRequestBody\nimport java.io.ByteArrayOutputStream\n")
patch(view_model,
    "    private val messagesUseCase: MessagesUseCase,\n",
    "    private val messagesUseCase: MessagesUseCase,\n    private val photosRepository: PhotosRepository,\n    private val videosRepository: VideosRepository,\n")

patch(view_model,
    """    override fun onAttachmentButtonClicked() {

    }
""",
    """    override fun onAttachmentButtonClicked() {
        // The Compose route displays the attachment type chooser.
    }

    override fun onPhotoSelected(uri: Uri) {
        uploadAndSendAttachment(uri, isPhoto = true)
    }

    override fun onDocumentSelected(uri: Uri) {
        uploadAndSendAttachment(uri, isPhoto = false)
    }

    override fun onVideoSelected(uri: Uri) {
        uploadAndSendVideo(uri)
    }

    private fun uploadAndSendVideo(uri: Uri) {
        viewModelScope.launch {
            try {
                val resolver = applicationContext.contentResolver
                val mimeType = resolver.getType(uri) ?: "video/mp4"
                val fileName = resolver.query(
                    uri,
                    arrayOf(OpenableColumns.DISPLAY_NAME),
                    null,
                    null,
                    null
                )?.use { cursor ->
                    if (cursor.moveToFirst()) cursor.getString(0) else null
                }?.takeIf { it.isNotBlank() } ?: "yagodka_video.mp4"

                val bytes = withContext(Dispatchers.IO) {
                    resolver.openInputStream(uri)?.use { input ->
                        val output = ByteArrayOutputStream()
                        val buffer = ByteArray(8192)
                        var total = 0
                        while (true) {
                            val count = input.read(buffer)
                            if (count < 0) break
                            total += count
                            if (total > MAX_ATTACHMENT_BYTES) {
                                throw IllegalStateException("Видео превышает лимит 50 МБ.")
                            }
                            output.write(buffer, 0, count)
                        }
                        output.toByteArray()
                    } ?: throw IllegalStateException("Не удалось прочитать выбранное видео.")
                }
                if (bytes.isEmpty()) throw IllegalStateException("Выбранное видео пустое.")

                val saveResponse = videosRepository.save().successOrElse {
                    throw IllegalStateException(it.toString())
                }.requireResponse()

                val part = MultipartBody.Part.createFormData(
                    "video_file",
                    fileName,
                    bytes.toRequestBody(mimeType.toMediaTypeOrNull())
                )
                val uploaded = videosRepository.upload(saveResponse.uploadUrl, part).successOrElse {
                    throw IllegalStateException(it.toString())
                }
                if (!uploaded.error.isNullOrBlank()) {
                    throw IllegalStateException(uploaded.error)
                }

                val video = VkVideoDomain(
                    id = uploaded.videoid,
                    ownerId = uploaded.ownerid,
                    images = emptyList(),
                    firstFrames = null,
                    accessKey = saveResponse.accessKey,
                    title = saveResponse.title.ifBlank { fileName },
                    views = 0,
                    duration = 0,
                    isShortVideo = false
                )
                sendMessage(attachments = listOf(video))
            } catch (error: Exception) {
                baseError.setValue {
                    BaseError.SimpleError(
                        message = error.message ?: "Не удалось загрузить видео в VK."
                    )
                }
            }
        }
    }

    private fun uploadAndSendAttachment(uri: Uri, isPhoto: Boolean) {
        viewModelScope.launch {
            try {
                val resolver = applicationContext.contentResolver
                val mimeType = resolver.getType(uri) ?: "application/octet-stream"
                val fileName = resolver.query(
                    uri,
                    arrayOf(OpenableColumns.DISPLAY_NAME),
                    null,
                    null,
                    null
                )?.use { cursor ->
                    if (cursor.moveToFirst()) cursor.getString(0) else null
                }?.takeIf { it.isNotBlank() } ?: if (isPhoto) "yagodka_photo.jpg" else "yagodka_file"

                val bytes = withContext(Dispatchers.IO) {
                    resolver.openInputStream(uri)?.use { input ->
                        val output = ByteArrayOutputStream()
                        val buffer = ByteArray(8192)
                        var total = 0
                        while (true) {
                            val count = input.read(buffer)
                            if (count < 0) break
                            total += count
                            if (total > MAX_ATTACHMENT_BYTES) {
                                throw IllegalStateException("Файл превышает лимит 50 МБ.")
                            }
                            output.write(buffer, 0, count)
                        }
                        output.toByteArray()
                    } ?: throw IllegalStateException("Не удалось прочитать выбранный файл.")
                }
                if (bytes.isEmpty()) throw IllegalStateException("Выбранный файл пуст.")

                val attachment: VkAttachment = if (isPhoto) {
                    val uploadServer = photosRepository.getMessagesUploadServer(
                        screenState.value.convoId
                    ).successOrElse {
                        throw IllegalStateException(it.toString())
                    }.requireResponse()

                    val part = MultipartBody.Part.createFormData(
                        "photo",
                        fileName,
                        bytes.toRequestBody(mimeType.toMediaTypeOrNull())
                    )
                    val uploaded = photosRepository.uploadPhoto(
                        uploadServer.uploadUrl,
                        part
                    ).successOrElse {
                        throw IllegalStateException(it.toString())
                    }

                    photosRepository.saveMessagePhoto(
                        PhotosSaveMessagePhotoRequest(
                            photo = uploaded.photo,
                            server = uploaded.server,
                            hash = uploaded.hash
                        )
                    ).successOrElse {
                        throw IllegalStateException(it.toString())
                    }.requireResponse().firstOrNull()?.toDomain()
                        ?: throw IllegalStateException("VK не вернул сохранённую фотографию.")
                } else {
                    val uploadServer = filesRepository.getMessagesUploadServer(
                        peerId = screenState.value.convoId,
                        type = "doc"
                    ).successOrElse {
                        throw IllegalStateException(it.toString())
                    }.requireResponse()

                    val part = MultipartBody.Part.createFormData(
                        "file",
                        fileName,
                        bytes.toRequestBody(mimeType.toMediaTypeOrNull())
                    )
                    val uploaded = filesRepository.uploadFile(
                        uploadServer.uploadUrl,
                        part
                    ).successOrElse {
                        throw IllegalStateException(it.toString())
                    }
                    val uploadToken = uploaded.file
                        ?: throw IllegalStateException(uploaded.error ?: "VK не принял файл.")

                    filesRepository.saveMessageFile(uploadToken)
                        .successOrElse {
                            throw IllegalStateException(it.toString())
                        }.requireResponse().file?.toDomain()
                        ?: throw IllegalStateException("VK не вернул сохранённый документ.")
                }

                sendMessage(attachments = listOf(attachment))
            } catch (error: Exception) {
                baseError.setValue {
                    BaseError.SimpleError(
                        message = error.message ?: "Не удалось загрузить вложение в VK."
                    )
                }
            }
        }
    }

""")
patch(view_model,
    """    companion object {
        const val MESSAGES_LOAD_COUNT = 30
""",
    """    companion object {
        const val MESSAGES_LOAD_COUNT = 30
        const val MAX_ATTACHMENT_BYTES = 50 * 1024 * 1024
""")

patch(view_model,
    "    private fun sendMessage() {\n",
    "    private fun sendMessage(attachments: List<VkAttachment>? = null) {\n")
patch(view_model,
    """            attachments = null,
            replyMessage = when {
""",
    """            attachments = attachments,
            replyMessage = when {
""")
patch(view_model,
    """            attachments = null,
            formatData = newMessage.formatData,
""",
    """            attachments = attachments,
            formatData = newMessage.formatData,
""")

route = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
patch(route,
    "import androidx.compose.runtime.Composable\n",
    """import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
""")
patch(route,
    "    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()\n",
    """    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()
    var showAttachmentOptions by remember { mutableStateOf(false) }
    val photoPicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        uri?.let(viewModel::onPhotoSelected)
    }
    val documentPicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        uri?.let(viewModel::onDocumentSelected)
    }
    val videoPicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        uri?.let(viewModel::onVideoSelected)
    }
""")
patch(route,
    "        onAttachmentButtonClicked = viewModel::onAttachmentButtonClicked,\n",
    """        onAttachmentButtonClicked = { showAttachmentOptions = true },
""")
patch(route,
    """    HandleDialogs(
        screenState = screenState,
""",
    """    if (showAttachmentOptions) {
        AlertDialog(
            onDismissRequest = { showAttachmentOptions = false },
            title = { Text("Добавить вложение") },
            text = {
                androidx.compose.foundation.layout.Column {
                    TextButton(
                        onClick = {
                            showAttachmentOptions = false
                            photoPicker.launch("image/*")
                        }
                    ) {
                        Text("Фото")
                    }
                    TextButton(
                        onClick = {
                            showAttachmentOptions = false
                            videoPicker.launch("video/*")
                        }
                    ) {
                        Text("Видео")
                    }
                    TextButton(
                        onClick = {
                            showAttachmentOptions = false
                            documentPicker.launch("*/*")
                        }
                    ) {
                        Text("Файл")
                    }
                }
            },
            confirmButton = {}
        )
    }

    HandleDialogs(
        screenState = screenState,
""")


print("YAGODKA attachments connected: photo and document pickers, VK upload/save endpoints, and messages.send.")
print("A 50 MiB in-memory upload limit is applied. Build/device verification is intentionally not run.")
