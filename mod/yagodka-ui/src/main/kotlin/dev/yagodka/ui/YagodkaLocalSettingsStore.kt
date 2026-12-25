package dev.yagodka.ui

import android.content.Context

/**
 * Persistence for YAGODKA-owned presentation preferences only.
 *
 * VK account, privacy, notification delivery and server settings remain owned by
 * the original VK host and are deliberately not mirrored here.
 */
data class YagodkaLocalSettings(
    val compactDialogs: Boolean = false,
    val showBackdropGlow: Boolean = true,
    val reduceMotion: Boolean = false,
    val hideMessagePreview: Boolean = false,
    val cacheLimitMb: Int = 512,
)

class YagodkaLocalSettingsStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        PREFERENCES_NAME,
        Context.MODE_PRIVATE,
    )

    fun read(): YagodkaLocalSettings = YagodkaLocalSettings(
        compactDialogs = preferences.getBoolean(KEY_COMPACT_DIALOGS, false),
        showBackdropGlow = preferences.getBoolean(KEY_BACKDROP_GLOW, true),
        reduceMotion = preferences.getBoolean(KEY_REDUCE_MOTION, false),
        hideMessagePreview = preferences.getBoolean(KEY_HIDE_PREVIEW, false),
        cacheLimitMb = preferences.getInt(KEY_CACHE_LIMIT, 512).coerceIn(MIN_CACHE_MB, MAX_CACHE_MB),
    )

    fun write(settings: YagodkaLocalSettings) {
        preferences.edit()
            .putBoolean(KEY_COMPACT_DIALOGS, settings.compactDialogs)
            .putBoolean(KEY_BACKDROP_GLOW, settings.showBackdropGlow)
            .putBoolean(KEY_REDUCE_MOTION, settings.reduceMotion)
            .putBoolean(KEY_HIDE_PREVIEW, settings.hideMessagePreview)
            .putInt(KEY_CACHE_LIMIT, settings.cacheLimitMb.coerceIn(MIN_CACHE_MB, MAX_CACHE_MB))
            .apply()
    }

    fun setCompactDialogs(enabled: Boolean) {
        preferences.edit().putBoolean(KEY_COMPACT_DIALOGS, enabled).apply()
    }

    fun setBackdropGlow(enabled: Boolean) {
        preferences.edit().putBoolean(KEY_BACKDROP_GLOW, enabled).apply()
    }

    fun setReduceMotion(enabled: Boolean) {
        preferences.edit().putBoolean(KEY_REDUCE_MOTION, enabled).apply()
    }

    fun setHideMessagePreview(enabled: Boolean) {
        preferences.edit().putBoolean(KEY_HIDE_PREVIEW, enabled).apply()
    }

    fun setCacheLimitMb(value: Int) {
        preferences.edit().putInt(KEY_CACHE_LIMIT, value.coerceIn(MIN_CACHE_MB, MAX_CACHE_MB)).apply()
    }

    private companion object {
        const val PREFERENCES_NAME = "yagodka_local_settings"
        const val KEY_COMPACT_DIALOGS = "compact_dialogs"
        const val KEY_BACKDROP_GLOW = "backdrop_glow"
        const val KEY_REDUCE_MOTION = "reduce_motion"
        const val KEY_HIDE_PREVIEW = "hide_message_preview"
        const val KEY_CACHE_LIMIT = "cache_limit_mb"
        const val MIN_CACHE_MB = 128
        const val MAX_CACHE_MB = 4096
    }
}
