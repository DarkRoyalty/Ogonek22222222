package com.vknofeelings.yagodka.voice

import android.content.ClipData
import android.content.Context
import android.content.Intent
import android.graphics.Color as AndroidColor
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.core.content.FileProvider
import java.io.File

/**
 * Activity entry point contributed by the YAGODKA extension.
 *
 * The original VK host may launch this Activity through an explicit,
 * same-package Intent and receive a content URI as an Activity result.
 * It does not inspect or alter VK session/authentication state.
 */
class VoiceStudioActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = AndroidColor.rgb(14, 8, 16)
        window.navigationBarColor = AndroidColor.rgb(14, 8, 16)

        val hostBridge = VoiceStudioHostBridgeRegistry.bridge
        setContent {
            VoiceStudioPanel(
                onClose = { finish() },
                onLoadConversations = {
                    hostBridge?.loadConversations().orEmpty()
                },
                onSendToMessage = if (hostBridge != null) {
                    { conversationId, file -> returnRecording(conversationId, file) }
                } else {
                    null
                },
            )
        }
    }

    private fun returnRecording(conversationId: Long, file: File) {
        val uri = FileProvider.getUriForFile(
            this,
            "$packageName.yagodka.voice.files",
            file.canonicalFile,
        )
        val result = Intent().apply {
            putExtra(EXTRA_CONVERSATION_ID, conversationId)
            putExtra(EXTRA_AUDIO_URI, uri)
            clipData = ClipData.newUri(contentResolver, file.name, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        setResult(RESULT_OK, result)
        finish()
    }

    companion object {
        /** Explicit same-package launch intent for a verified host adapter. */
        fun createIntent(context: Context): Intent = Intent(context, VoiceStudioActivity::class.java)

        const val EXTRA_CONVERSATION_ID = "com.vknofeelings.yagodka.voice.extra.CONVERSATION_ID"
        const val EXTRA_AUDIO_URI = "com.vknofeelings.yagodka.voice.extra.AUDIO_URI"
    }
}
