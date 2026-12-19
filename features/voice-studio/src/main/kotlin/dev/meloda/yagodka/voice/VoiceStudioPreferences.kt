package dev.meloda.yagodka.voice

import android.content.Context
import dev.meloda.fast.datastore.AppSettings

/** Voice capture options share the same persistent settings as the main Settings screen. */
class VoiceStudioPreferences(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences("yagodka_voice_studio", Context.MODE_PRIVATE)

    var profile: VoiceRecordingProfile
        get() = VoiceRecordingProfile.fromId(AppSettings.Voice.profileId)
        set(value) { AppSettings.Voice.profileId = value.id }

    var bitrateKbps: Int
        get() = AppSettings.Voice.bitrateKbps.coerceIn(48, 128)
        set(value) { AppSettings.Voice.bitrateKbps = value.coerceIn(48, 128) }

    var noiseSuppression: Boolean
        get() = AppSettings.Voice.noiseSuppression
        set(value) { AppSettings.Voice.noiseSuppression = value }

    var echoCancellation: Boolean
        get() = AppSettings.Voice.echoCancellation
        set(value) { AppSettings.Voice.echoCancellation = value }

    var automaticGainControl: Boolean
        get() = AppSettings.Voice.automaticGainControl
        set(value) { AppSettings.Voice.automaticGainControl = value }

    fun title(fileName: String): String =
        prefs.getString("title:$fileName", null)?.take(80) ?: fileName.substringBeforeLast('.', fileName)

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
