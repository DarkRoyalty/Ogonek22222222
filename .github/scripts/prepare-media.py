#!/usr/bin/env python3
"""Yagodka NEXT Media 2.0 patch: VK photo/document upload and system pickers."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def rep(path, old, new):
    p = root / path
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{path}: expected exactly one anchor, found {n}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# Real VK document upload flow.
p = "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt"
rep(p, "import dev.meloda.fast.model.api.domain.VkAudioMessageDomain\n",
    "import dev.meloda.fast.model.api.domain.VkAudioMessageDomain\nimport dev.meloda.fast.model.api.domain.VkFileDomain\n")
rep(p, "    suspend fun uploadVoiceMessage(peerId: Long, file: File): VkAudioMessageDomain {\n",
    """    suspend fun uploadDocumentMessage(peerId: Long, file: File): VkFileDomain {
        val server = filesService.getUploadServer(mapOf("peer_id" to peerId.toString(), "type" to "doc"))
            .mapApiDefault().requireVoiceResult("VK document upload server")
        val mime = java.net.URLConnection.guessContentTypeFromName(file.name) ?: "application/octet-stream"
        val part = MultipartBody.Part.createFormData("file", file.name, file.asRequestBody(mime.toMediaType()))
        val uploaded = filesService.upload(server.uploadUrl, part).mapDefault().requireVoiceResult("Document upload")
        val key = uploaded.file?.takeIf(String::isNotBlank)
            ?: throw IllegalStateException(uploaded.error ?: "VK did not return an uploaded document.")
        val saved = filesService.save(mapOf("file" to key)).mapApiDefault().requireVoiceResult("VK document save")
        return saved.file?.toDomain() ?: throw IllegalStateException("VK did not return a document attachment.")
    }

    suspend fun uploadVoiceMessage(peerId: Long, file: File): VkAudioMessageDomain {
""")

# Real VK photo upload flow.
p = "core/data/src/main/kotlin/dev/meloda/fast/data/api/photos/PhotosRepository.kt"
rep(p, "import dev.meloda.fast.model.api.requests.PhotosSaveMessagePhotoRequest\n",
    """import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkPhotoDomain
import dev.meloda.fast.model.api.requests.PhotosSaveMessagePhotoRequest
import dev.meloda.fast.network.mapApiDefault
import dev.meloda.fast.network.mapDefault
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
""")
rep(p, "    suspend fun saveMessagePhoto(body: PhotosSaveMessagePhotoRequest) =\n        photosService.save(body.map)\n}",
    """    suspend fun saveMessagePhoto(body: PhotosSaveMessagePhotoRequest) =
        photosService.save(body.map)

    suspend fun uploadMessagePhoto(peerId: Long, file: File): VkPhotoDomain {
        val server = getMessagesUploadServer(peerId).mapApiDefault().photoResult("photo upload server")
        val mime = java.net.URLConnection.guessContentTypeFromName(file.name) ?: "image/jpeg"
        val part = MultipartBody.Part.createFormData("photo", file.name, file.asRequestBody(mime.toMediaType()))
        val uploaded = uploadPhoto(server.uploadUrl, part).mapDefault().photoResult("photo upload")
        val saved = saveMessagePhoto(PhotosSaveMessagePhotoRequest(uploaded.photo, uploaded.server, uploaded.hash))
            .mapApiDefault().photoResult("photo save")
        return saved.firstOrNull()?.toDomain() ?: error("VK did not return a saved photo.")
    }

    private fun <T : Any, E : Any> ApiResult<T, E>.photoResult(step: String): T = when (this) {
        is ApiResult.Success -> value
        is ApiResult.Failure -> throw IllegalStateException("$step failed: $this")
    }
}""")

# ViewModel interface and route.
p = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
rep(p, "import java.io.File\n", "import android.net.Uri\nimport java.io.File\n")
rep(p, "    fun sendVoiceMessage(file: File)\n", "    fun sendVoiceMessage(file: File)\n    fun sendMediaAttachment(uri: Uri, isPhoto: Boolean)\n")
p = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
rep(p, "        onActionButtonClicked = viewModel::onActionButtonClicked,\n",
    "        onActionButtonClicked = viewModel::onActionButtonClicked,\n        onMediaPicked = viewModel::sendMediaAttachment,\n")

# System photo/document pickers and a small attachment chooser.
p = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
rep(p, "import androidx.activity.compose.BackHandler\n",
    "import android.net.Uri\nimport androidx.activity.compose.BackHandler\nimport androidx.activity.compose.rememberLauncherForActivityResult\nimport androidx.activity.result.contract.ActivityResultContracts\n")
rep(p, "import androidx.compose.material3.ExperimentalMaterial3Api\n",
    "import androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.ExperimentalMaterial3Api\nimport androidx.compose.material3.TextButton\nimport androidx.compose.material3.Text\n")
rep(p, "    onAttachmentButtonClicked: () -> Unit = {},\n",
    "    onAttachmentButtonClicked: () -> Unit = {},\n    onMediaPicked: (Uri, Boolean) -> Unit = { _, _ -> },\n")
rep(p, "    val hazeState = remember { HazeState(true) }\n",
    """    val hazeState = remember { HazeState(true) }
    var showMediaPicker by remember { mutableStateOf(false) }
    val photoPicker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri != null) onMediaPicked(uri, true)
    }
    val documentPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) onMediaPicked(uri, false)
    }
""")
rep(p, "                onAttachmentButtonClicked = onAttachmentButtonClicked,\n",
    "                onAttachmentButtonClicked = { showMediaPicker = true },\n")
rep(p, "            when {\n                screenState.isLoading && messages.values.isEmpty() -> {\n",
    """            if (showMediaPicker) {
                AlertDialog(
                    onDismissRequest = { showMediaPicker = false },
                    title = { Text("Добавить вложение") },
                    text = { Text("Выберите, что отправить в этот диалог.") },
                    confirmButton = {
                        TextButton(onClick = {
                            showMediaPicker = false
                            photoPicker.launch("image/*")
                        }) { Text("Фото") }
                    },
                    dismissButton = {
                        TextButton(onClick = {
                            showMediaPicker = false
                            documentPicker.launch(arrayOf("*/*"))
                        }) { Text("Документ") }
                    }
                )
            }
            when {
                screenState.isLoading && messages.values.isEmpty() -> {
""")

# Upload selected Uri off the main thread and send a genuine attachment through messages.send.
p = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
rep(p, "import dev.meloda.fast.data.api.files.FilesRepository\n",
    "import dev.meloda.fast.data.api.files.FilesRepository\nimport dev.meloda.fast.data.api.photos.PhotosRepository\n")
rep(p, "    private val filesRepository: FilesRepository,\n",
    "    private val filesRepository: FilesRepository,\n    private val photosRepository: PhotosRepository,\n")
rep(p, "import java.io.File\n", "import android.net.Uri\nimport java.io.File\n")
rep(p, "    override fun sendVoiceMessage(file: File) {\n",
    """    override fun sendMediaAttachment(uri: Uri, isPhoto: Boolean) {
        val peerId = screenState.value.convoId
        viewModelScope.launch {
            var temp: File? = null
            try {
                val mime = applicationContext.contentResolver.getType(uri) ?: "application/octet-stream"
                val ext = android.webkit.MimeTypeMap.getSingleton().getExtensionFromMimeType(mime)
                    ?: if (isPhoto) "jpg" else "bin"
                temp = File.createTempFile("yagodka_media_", ".$ext", applicationContext.cacheDir)
                withContext(Dispatchers.IO) {
                    applicationContext.contentResolver.openInputStream(uri)?.use { input ->
                        temp!!.outputStream().use { output -> input.copyTo(output) }
                    } ?: error("Не удалось открыть выбранный файл.")
                }
                val attachment = withContext(Dispatchers.IO) {
                    if (isPhoto) photosRepository.uploadMessagePhoto(peerId, temp!!)
                    else filesRepository.uploadDocumentMessage(peerId, temp!!)
                }
                messagesUseCase.sendMessage(peerId, Random.nextInt(1, Int.MAX_VALUE).toLong(), null, null, listOf(attachment), null)
                    .listenValue(viewModelScope) { state ->
                        state.processState(any = {}, error = {
                            Toast.makeText(applicationContext, "VK не смог отправить вложение", Toast.LENGTH_LONG).show()
                        }, success = { loadMessagesHistory() })
                    }
            } catch (error: Throwable) {
                Toast.makeText(applicationContext, "Ошибка отправки файла: " + (error.message ?: "неизвестная ошибка"), Toast.LENGTH_LONG).show()
            } finally {
                temp?.delete()
            }
        }
    }

    override fun sendVoiceMessage(file: File) {
""")

# Wire uploaded attachments into messages.send (the upstream request model left this TODO disabled).
p = "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt"
rep(p,
    """            // TODO: 05/05/2024, Danil Nikolaev: add attachments
//            attachments?.let {
//                this["attachment"] = it.joinToString() { attachment ->
//                    attachment.asString(true)
//                }
//            }
""",
    """            attachments?.takeIf { it.isNotEmpty() }?.let { items ->
                this["attachment"] = items.joinToString(",") { attachment -> attachment.toString() }
            }
""")

# Extend the serializer so photo/document objects become valid VK attachment keys.
p = "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt"
rep(p, "import dev.meloda.fast.model.api.domain.VkAudioMessageDomain\n",
    "import dev.meloda.fast.model.api.domain.VkAudioMessageDomain\nimport dev.meloda.fast.model.api.domain.VkPhotoDomain\nimport dev.meloda.fast.model.api.domain.VkFileDomain\n")
rep(p, "                        else -> throw IllegalArgumentException(\"Unsupported attachment type for VK message send: \" + attachment.type)\n",
    "                        is VkPhotoDomain -> attachment.toString()\n                        is VkFileDomain -> attachment.toString()\n                        else -> throw IllegalArgumentException(\"Unsupported attachment type for VK message send: \" + attachment.type)\n")

print("Yagodka Media 2.0 photo/document attachment patch applied.")
