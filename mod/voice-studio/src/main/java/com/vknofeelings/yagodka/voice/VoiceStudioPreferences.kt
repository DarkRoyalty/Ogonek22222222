package com.vknofeelings.yagodka.voice

import android.content.Context

/**
 * Voice Studio preferences facade.
 *
 * Capture settings are persisted by VoiceConfigStore. Recording titles remain
 * separate local metadata and never affect the audio configuration.
 */
class VoiceStudioPreferences(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences(
        TITLES_PREFERENCES_NAME,
        Context.MODE_PRIVATE,
    )
    private val configStore = VoiceConfigStore(context)

    var profile: VoiceRecordingProfile
        get() = VoiceRecordingProfile.fromId(configStore.profileId)
        set(value) { configStore.profileId = value.id }

    var bitrateKbps: Int
        get() = configStore.bitrateKbps
        set(value) { configStore.bitrateKbps = value }

    var noiseSuppression: Boolean
        get() = configStore.noiseSuppression
        set(value) { configStore.noiseSuppression = value }

    var echoCancellation: Boolean
        get() = configStore.echoCancellation
        set(value) { configStore.echoCancellation = value }

    var automaticGainControl: Boolean
        get() = configStore.automaticGainControl
        set(value) { configStore.automaticGainControl = value }

    fun recordingConfig(): VoiceRecordingConfig = configStore.snapshot()

    fun title(fileName: String): String =
        prefs.getString("title:$fileName", null)?.take(80)
            ?: fileName.substringBeforeLast('.', fileName)

    fun rename(fileName: String, title: String) {
        val clean = title.trim().take(80)
        if (clean.isBlank()) prefs.edit().remove("title:$fileName").apply()
        else prefs.edit().putString("title:$fileName", clean).apply()
    }

    fun removeTitle(fileName: String) {
        prefs.edit().remove("title:$fileName").apply()
    }

    private companion object {
        const val TITLES_PREFERENCES_NAME = "yagodka_voice_studio"
    }
}

/** Immutable capture options copied when a recording starts. */
data class VoiceRecordingConfig(
    val profile: VoiceRecordingProfile = VoiceRecordingProfile.CLEAN,
    val bitrateKbps: Int = 96,
    val noiseSuppression: Boolean = true,
    val echoCancellation: Boolean = true,
    val automaticGainControl: Boolean = false,
) {
    init { require(bitrateKbps in 48..128) }
}
