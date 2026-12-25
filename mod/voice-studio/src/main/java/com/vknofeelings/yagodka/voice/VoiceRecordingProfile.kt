package com.vknofeelings.yagodka.voice

/**
 * Capture presets for VK voice notes.
 *
 * ORIGINAL keeps the microphone signal largely untouched.
 * CLEAN adds speech-oriented filtering and compression.
 * STUDIO uses a stronger speech compressor while retaining headroom.
 */
enum class VoiceRecordingProfile(
    val id: Int,
    val usesSpeechAudioSource: Boolean,
) {
    ORIGINAL(0, false),
    CLEAN(1, true),
    STUDIO(2, true);

    companion object {
        fun fromId(id: Int): VoiceRecordingProfile =
            entries.firstOrNull { it.id == id } ?: CLEAN
    }
}
