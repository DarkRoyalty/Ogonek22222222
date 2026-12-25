package com.vknofeelings.yagodka.voice

import org.junit.After
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Test

class VoiceStudioHostBridgeRegistryTest {
    @After
    fun tearDown() {
        VoiceStudioHostBridgeRegistry.bridge?.let(VoiceStudioHostBridgeRegistry::clear)
    }

    @Test
    fun installPublishesBridge() {
        val bridge = VoiceStudioHostBridge { emptyList() }
        VoiceStudioHostBridgeRegistry.install(bridge)
        assertSame(bridge, VoiceStudioHostBridgeRegistry.bridge)
    }

    @Test
    fun clearRemovesOnlyTheBridgeOwnedByCaller() {
        val first = VoiceStudioHostBridge { emptyList() }
        val second = VoiceStudioHostBridge { emptyList() }
        VoiceStudioHostBridgeRegistry.install(first)
        VoiceStudioHostBridgeRegistry.install(second)
        VoiceStudioHostBridgeRegistry.clear(first)
        assertSame(second, VoiceStudioHostBridgeRegistry.bridge)
    }

    @Test
    fun clearRemovesCurrentBridge() {
        val bridge = VoiceStudioHostBridge { emptyList() }
        VoiceStudioHostBridgeRegistry.install(bridge)
        VoiceStudioHostBridgeRegistry.clear(bridge)
        assertNull(VoiceStudioHostBridgeRegistry.bridge)
    }
}
