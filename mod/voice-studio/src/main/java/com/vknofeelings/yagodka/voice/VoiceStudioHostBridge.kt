package com.vknofeelings.yagodka.voice

/**
 * Narrow callback supplied by the host integration layer.
 *
 * Implementations may expose conversation identifiers/titles already visible
 * to the signed-in user. They must not export cookies, tokens or account secrets.
 */
fun interface VoiceStudioHostBridge {
    suspend fun loadConversations(): List<VoiceStudioConversation>
}

/** Process-local bridge registry; the host installs its adapter before launch. */
object VoiceStudioHostBridgeRegistry {
    @Volatile
    var bridge: VoiceStudioHostBridge? = null
        private set

    fun install(value: VoiceStudioHostBridge) {
        bridge = value
    }

    fun clear(value: VoiceStudioHostBridge) {
        if (bridge === value) bridge = null
    }
}
