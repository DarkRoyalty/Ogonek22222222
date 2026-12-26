package dev.yagodka.ui

import android.app.Activity
import android.content.Context
import android.content.Intent

/**
 * Stable, credential-free entry point for a version-pinned host menu hook.
 *
 * The VK host calls this method with its current Activity/Context. No VK
 * account data, tokens, cookies, or private host services cross this boundary.
 */
object YagodkaModEntrypoint {
    @JvmStatic
    fun openSettings(context: Context) {
        val intent = YagodkaSettingsActivity.createIntent(context)
        if (context !is Activity) {
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        context.startActivity(intent)
    }
}
