#!/usr/bin/env python3
"""Connect the Android photo picker to the existing official VK message-photo upload flow."""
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

interface = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
patch(interface,
    "package dev.meloda.fast.messageshistory\n\n",
    "package dev.meloda.fast.messageshistory\n\nimport android.net.Uri\n")
patch(interface,
    "    fun onAttachmentButtonClicked()\n",
    "    fun onAttachmentButtonClicked()\n    fun onPhotoSelected(uri: Uri)\n")

view_model = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
patch(view_model,
    "import android.os.Bundle\n",
    "import android.os.Bundle\nimport android.net.Uri\n")
patch(view_model,
    "import dev.meloda.fast.data.UserConfig\n",
    "import dev.meloda.fast.data.UserConfig\nimport dev.meloda.fast.data.api.photos.PhotosRepository\n")
patch(view_model,
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkAttachment\nimport dev.meloda.fast.model.api.requests.PhotosSaveMessagePhotoRequest\n")
patch(view_model,
    "import kotlinx.coroutines.withContext\n",
    "import kotlinx.coroutines.withContext\nimport okhttp3.MediaType.Companion.toMediaTypeOrNull\nimport okhttp3.MultipartBody\nimport okhttp3.RequestBody.Companion.toRequestBody\n")
patch(view_model,
    "    private val messagesUseCase: MessagesUseCase,\n",
    "    private val messagesUseCase: MessagesUseCase,\n    private val photosRepository: PhotosRepository,\n")
patch(view_model,
    """    override fun onAttachmentButtonClicked() {

    }
""",
    """    override fun onAttachmentButtonClicked() {
        // The Compose route opens the system photo picker.
    }

    override fun onPhotoSelected(uri: Uri) {
        viewModelScope.launch {
            runCatching {
                val resolver = applicationContext.contentResolver
                val mimeType = resolver.getType(uri) ?: "image/jpeg"
                val bytes = withContext(Dispatchers.IO) {
                    resolver.openInputStream(uri)?.use { it.readBytes() }
                        ?: throw IllegalStateException("Не удалось прочитать выбранное фото.")
                }
                if (bytes.isEmpty()) {
                    throw IllegalStateException("Выбранный файл пуст.")
                }

                val uploadServer = photosRepository.getMessagesUploadServer(
                    screenState.value.convoId
                ).successOrElse {
                    throw IllegalStateException(it.toString())
                }.requireResponse()

                val part = MultipartBody.Part.createFormData(
                    "photo",
                    "yagodka_photo",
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
            }.onSuccess { photo ->
                sendMessage(attachments = listOf(photo))
            }.onFailure { error ->
                baseError.setValue {
                    BaseError.SimpleError(
                        message = error.message ?: "Не удалось загрузить фотографию в VK."
                    )
                }
            }
        }
    }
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
    "import androidx.activity.compose.rememberLauncherForActivityResult\nimport androidx.activity.result.contract.ActivityResultContracts\nimport androidx.compose.runtime.Composable\n")
patch(route,
    "    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()\n",
    """    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()
    val photoPicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        uri?.let(viewModel::onPhotoSelected)
    }
""")
patch(route,
    "        onAttachmentButtonClicked = viewModel::onAttachmentButtonClicked,\n",
    """        onAttachmentButtonClicked = {
            photoPicker.launch("image/*")
        },
""")

print("YAGODKA photo sending connected: system picker -> VK upload server -> saveMessagesPhoto -> messages.send attachment.")
print("Document picker/upload remains separate and is not advertised as complete.")
