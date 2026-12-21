package dev.meloda.yagodka.voice

import android.content.Context
import android.content.SharedPreferences

/**
 * The single persistent source of truth for Voice Studio capture settings.
 *
 * Defaults intentionally match the existing VoiceRecordingConfig defaults.
 * The store is app-owned and does not depend on fast-messenger internals.
 */
class VoiceConfigStore(context: Context) {
    private val preferences: SharedPreferences = context.applicationContext
        .getSharedPreferences(PREFERENCES_NAME, Context.MODE_PRIVATE)

    var profileId: Int
        get() = preferences.getInt(KEY_PROFILE, DEFAULT_PROFILE_ID)
        set(value) = preferences.edit().putInt(KEY_PROFILE, value.coerceIn(0, 2)).apply()

    var bitrateKbps: Int
        get() = preferences.getInt(KEY_BITRATE, DEFAULT_BITRATE_KBPS).coerceIn(MIN_BITRATE_KBPS, MAX_BITRATE_KBPS)
        set(value) = preferences.edit().putInt(KEY_BITRATE, value.coerceIn(MIN_BITRATE_KBPS, MAX_BITRATE_KBPS)).apply()

    var noiseSuppression: Boolean
        get() = preferences.getBoolean(KEY_NOISE_SUPPRESSION, DEFAULT_NOISE_SUPPRESSION)
        set(value) = preferences.edit().putBoolean(KEY_NOISE_SUPPRESSION, value).apply()

    var echoCancellation: Boolean
        get() = preferences.getBoolean(KEY_ECHO_CANCELLATION, DEFAULT_ECHO_CANCELLATION)
        set(value) = preferences.edit().putBoolean(KEY_ECHO_CANCELLATION, value).apply()

    var automaticGainControl: Boolean
        get() = preferences.getBoolean(KEY_AUTOMATIC_GAIN_CONTROL, DEFAULT_AUTOMATIC_GAIN_CONTROL)
        set(value) = preferences.edit().putBoolean(KEY_AUTOMATIC_GAIN_CONTROL, value).apply()

    fun snapshot(): VoiceRecordingConfig = VoiceRecordingConfig(
        profile = VoiceRecordingProfile.fromId(profileId),
        bitrateKbps = bitrateKbps,
        noiseSuppression = noiseSuppression,
        echoCancellation = echoCancellation,
        automaticGainControl = automaticGainControl,
    )

    private companion object {
        const val PREFERENCES_NAME = "yagodka_voice_config"
        const val KEY_PROFILE = "profile_id"
        const val KEY_BITRATE = "bitrate_kbps"
        const val KEY_NOISE_SUPPRESSION = "noise_suppression"
        const val KEY_ECHO_CANCELLATION = "echo_cancellation"
        const val KEY_AUTOMATIC_GAIN_CONTROL = "automatic_gain_control"

        const val DEFAULT_PROFILE_ID = 1
        const val DEFAULT_BITRATE_KBPS = 96
        const val DEFAULT_NOISE_SUPPRESSION = true
        const val DEFAULT_ECHO_CANCELLATION = true
        const val DEFAULT_AUTOMATIC_GAIN_CONTROL = false
        const val MIN_BITRATE_KBPS = 48
        const val MAX_BITRATE_KBPS = 128
    }
}
