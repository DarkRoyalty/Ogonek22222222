package dev.meloda.yagodka.voice

/**
 * Voice-note capture presets. No equalizer or artificial ambience is applied.
 */
enum class VoiceRecordingProfile(
    val sampleRateHz: Int,
    val bitRateBps: Int,
    val noiseSuppression: Boolean
) {
    ORIGINAL(48_000, 64_000, false),
    CLEAN(48_000, 64_000, true),
    STUDIO(48_000, 96_000, true)
}
