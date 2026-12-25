package com.vknofeelings.yagodka.voice

import android.content.Context

/**
 * Host-independent persistent settings for Voice Studio.
 * All values live in a dedicated YAGODKA preference namespace; no host datastore
 * or authentication/account implementation is required.
 */
class VoiceConfigStore(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences(
        PREFERENCES_NAME,
        Context.MODE_PRIVATE,
    )

    var profileId: Int
        get() = prefs.getInt(KEY_PROFILE, VoiceRecordingProfile.CLEAN.id).coerceIn(0, 2)
        set(value) { prefs.edit().putInt(KEY_PROFILE, value.coerceIn(0, 2)).apply() }

    var bitrateKbps: Int
        get() = prefs.getInt(KEY_BITRATE, 96).coerceIn(48, 128)
        set(value) { prefs.edit().putInt(KEY_BITRATE, value.coerceIn(48, 128)).apply() }

    var noiseSuppression: Boolean
        get() = prefs.getBoolean(KEY_NOISE, true)
        set(value) { prefs.edit().putBoolean(KEY_NOISE, value).apply() }

    var echoCancellation: Boolean
        get() = prefs.getBoolean(KEY_ECHO, true)
        set(value) { prefs.edit().putBoolean(KEY_ECHO, value).apply() }

    var automaticGainControl: Boolean
        get() = prefs.getBoolean(KEY_AGC, false)
        set(value) { prefs.edit().putBoolean(KEY_AGC, value).apply() }

    fun snapshot(): VoiceRecordingConfig = VoiceRecordingConfig(
        profile = VoiceRecordingProfile.fromId(profileId),
        bitrateKbps = bitrateKbps,
        noiseSuppression = noiseSuppression,
        echoCancellation = echoCancellation,
        automaticGainControl = automaticGainControl,
    )

    private companion object {
        const val PREFERENCES_NAME = "yagodka_voice_studio"
        const val KEY_PROFILE = "capture_profile"
        const val KEY_BITRATE = "capture_bitrate_kbps"
        const val KEY_NOISE = "capture_noise_suppression"
        const val KEY_ECHO = "capture_echo_cancellation"
        const val KEY_AGC = "capture_automatic_gain_control"
    }
}
