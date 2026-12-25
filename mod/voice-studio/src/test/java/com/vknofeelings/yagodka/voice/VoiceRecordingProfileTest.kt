package com.vknofeelings.yagodka.voice

import org.junit.Assert.assertEquals
import org.junit.Test

class VoiceRecordingProfileTest {
    @Test
    fun mapsKnownProfileIds() {
        assertEquals(VoiceRecordingProfile.ORIGINAL, VoiceRecordingProfile.fromId(0))
        assertEquals(VoiceRecordingProfile.CLEAN, VoiceRecordingProfile.fromId(1))
        assertEquals(VoiceRecordingProfile.STUDIO, VoiceRecordingProfile.fromId(2))
    }

    @Test
    fun fallsBackToCleanForUnknownProfileIds() {
        assertEquals(VoiceRecordingProfile.CLEAN, VoiceRecordingProfile.fromId(-1))
        assertEquals(VoiceRecordingProfile.CLEAN, VoiceRecordingProfile.fromId(99))
    }

    @Test
    fun keepsRecordingBitrateWithinSupportedRange() {
        val config = VoiceRecordingConfig(bitrateKbps = 128)
        assertEquals(128, config.bitrateKbps)
    }
}
