package dev.meloda.yagodka.voice

import android.content.Context

/** Device-local Voice Studio preferences. */
class VoiceStudioPreferences(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences("yagodka_voice_studio", Context.MODE_PRIVATE)

    var profile: VoiceRecordingProfile
        get() = VoiceRecordingProfile.fromId(prefs.getInt("profile", VoiceRecordingProfile.CLEAN.id))
        set(value) { prefs.edit().putInt("profile", value.id).apply() }

    var bitrateKbps: Int
        get() = prefs.getInt("bitrate_kbps", 96).coerceIn(48, 128)
        set(value) { prefs.edit().putInt("bitrate_kbps", value.coerceIn(48, 128)).apply() }

    var noiseSuppression: Boolean
        get() = prefs.getBoolean("noise_suppression", true)
        set(value) { prefs.edit().putBoolean("noise_suppression", value).apply() }

    var echoCancellation: Boolean
        get() = prefs.getBoolean("echo_cancellation", true)
        set(value) { prefs.edit().putBoolean("echo_cancellation", value).apply() }

    var automaticGainControl: Boolean
        get() = prefs.getBoolean("automatic_gain_control", false)
        set(value) { prefs.edit().putBoolean("automatic_gain_control", value).apply() }

    fun title(fileName: String): String =
        prefs.getString("title:$fileName", null)?.take(80) ?: fileName.removeSuffix(".ogg")

    fun rename(fileName: String, title: String) {
        val clean = title.trim().take(80)
        if (clean.isBlank()) prefs.edit().remove("title:$fileName").apply()
        else prefs.edit().putString("title:$fileName", clean).apply()
    }

    fun removeTitle(fileName: String) {
        prefs.edit().remove("title:$fileName").apply()
    }
}

/** Immutable capture options copied when a recording starts. */
data class VoiceRecordingConfig(
    val profile: VoiceRecordingProfile = VoiceRecordingProfile.CLEAN,
    val bitrateKbps: Int = 96,
    val noiseSuppression: Boolean = true,
    val echoCancellation: Boolean = true,
    val automaticGainControl: Boolean = false
) {
    init { require(bitrateKbps in 48..128) }
}
