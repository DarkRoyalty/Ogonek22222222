package dev.meloda.yagodka.voice

import android.content.Context
import dev.meloda.fast.datastore.AppSettings

/**
 * The single persistent source of truth for Voice Studio capture settings.
 *
 * Defaults intentionally match the existing VoiceRecordingConfig defaults.
 * The store is app-owned and does not depend on fast-messenger internals.
 */
class VoiceConfigStore(context: Context) {
    // One source of truth: the controls in Settings -> Voice Studio are read
    // directly by the recorder. No shadow preferences or duplicated toggles.
    var profileId: Int
        get() = AppSettings.Voice.profileId.coerceIn(0, 2)
        set(value) { AppSettings.Voice.profileId = value.coerceIn(0, 2) }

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

    fun snapshot(): VoiceRecordingConfig = VoiceRecordingConfig(
        profile = VoiceRecordingProfile.fromId(profileId),
        bitrateKbps = bitrateKbps,
        noiseSuppression = noiseSuppression,
        echoCancellation = echoCancellation,
        automaticGainControl = automaticGainControl,
    )
}
