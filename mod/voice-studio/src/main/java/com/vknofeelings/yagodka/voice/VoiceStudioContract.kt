package com.vknofeelings.yagodka.voice

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.activity.result.contract.ActivityResultContract
import androidx.core.content.IntentCompat

/** Result returned after the user explicitly selects a completed recording. */
data class VoiceStudioResult(
    val conversationId: Long,
    val audioUri: Uri,
)

/**
 * Public Android Activity Result contract for a host-owned launcher.
 *
 * It carries only a content URI and an optional conversation identifier;
 * it never exposes authentication or account/session credentials.
 */
class VoiceStudioContract : ActivityResultContract<Unit, VoiceStudioResult?>() {
    override fun createIntent(context: Context, input: Unit): Intent =
        VoiceStudioActivity.createIntent(context)

    override fun parseResult(resultCode: Int, intent: Intent?): VoiceStudioResult? {
        if (resultCode != android.app.Activity.RESULT_OK || intent == null) return null
        val uri = IntentCompat.getParcelableExtra(
            intent,
            VoiceStudioActivity.EXTRA_AUDIO_URI,
            Uri::class.java,
        ) ?: return null
        val conversationId = intent.getLongExtra(
            VoiceStudioActivity.EXTRA_CONVERSATION_ID,
            INVALID_CONVERSATION_ID,
        )
        return VoiceStudioResult(conversationId, uri)
    }

    private companion object {
        const val INVALID_CONVERSATION_ID = -1L
    }
}
