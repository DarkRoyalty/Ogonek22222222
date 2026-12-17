package dev.meloda.yagodka.voice

/**
 * Capture presets for VK voice notes. No equalizer or artificial ambience is applied.
 * Speech processing is delegated to the Android audio source and varies by device.
 */
enum class VoiceRecordingProfile(
    val id: Int,
    val sampleRateHz: Int,
    val usesSpeechAudioSource: Boolean
) {
    ORIGINAL(0, 48_000, false),
    CLEAN(1, 48_000, true),
    STUDIO(2, 48_000, true);

    companion object {
        fun fromId(id: Int): VoiceRecordingProfile =
            entries.firstOrNull { it.id == id } ?: CLEAN
    }
}
