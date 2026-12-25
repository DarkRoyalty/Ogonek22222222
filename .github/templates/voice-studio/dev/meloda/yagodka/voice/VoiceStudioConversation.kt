package dev.meloda.yagodka.voice

/** Minimal host-neutral conversation reference used by the Voice Studio handoff UI. */
data class VoiceStudioConversation(
    val id: Long,
    val title: String,
)
