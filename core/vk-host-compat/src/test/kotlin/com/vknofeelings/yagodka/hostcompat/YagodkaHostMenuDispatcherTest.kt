package com.vknofeelings.yagodka.hostcompat

import org.junit.Assert.assertEquals
import org.junit.Test

class YagodkaHostMenuDispatcherTest {

    @Test
    fun menuContainsOnlyTheTwoYagodkaEntries() {
        assertEquals(
            listOf(
                YagodkaHostMenuItem(YagodkaHostEntry.SETTINGS, "YAGODKA"),
                YagodkaHostMenuItem(YagodkaHostEntry.VOICE_STUDIO, "Voice Studio"),
            ),
            YagodkaHostMenu.items,
        )
    }

    @Test
    fun settingsEntryRoutesToSettingsCallback() {
        var settingsOpened = false
        var voiceStudioOpened = false

        YagodkaHostMenuDispatcher.dispatch(
            entry = YagodkaHostEntry.SETTINGS,
            onOpenSettings = { settingsOpened = true },
            onOpenVoiceStudio = { voiceStudioOpened = true },
        )

        assertEquals(true, settingsOpened)
        assertEquals(false, voiceStudioOpened)
    }

    @Test
    fun unknownHostEntryFallsThroughToOriginalVkDispatcher() {
        var settingsOpened = false
        var voiceStudioOpened = false
        var originalVkOpened = false

        YagodkaHostMenuDispatcher.dispatchOrOriginal(
            entry = null,
            onOpenSettings = { settingsOpened = true },
            onOpenVoiceStudio = { voiceStudioOpened = true },
            onOriginalEntry = { originalVkOpened = true },
        )

        assertEquals(false, settingsOpened)
        assertEquals(false, voiceStudioOpened)
        assertEquals(true, originalVkOpened)
    }

    @Test
    fun recognizedYagodkaEntryDoesNotInvokeOriginalVkDispatcher() {
        var originalVkOpened = false
        YagodkaHostMenuDispatcher.dispatchOrOriginal(
            entry = YagodkaHostEntry.VOICE_STUDIO,
            onOpenSettings = {},
            onOpenVoiceStudio = {},
            onOriginalEntry = { originalVkOpened = true },
        )
        assertEquals(false, originalVkOpened)
    }

    @Test
    fun stableYagodkaIdsAreRecognizedAndUnknownVkIdsPassThrough() {
        assertEquals(YagodkaHostEntry.SETTINGS, YagodkaHostEntry.fromStableId("yagodka.settings"))
        assertEquals(YagodkaHostEntry.VOICE_STUDIO, YagodkaHostEntry.fromStableId("yagodka.voice_studio"))
        assertEquals(null, YagodkaHostEntry.fromStableId("menu_messages"))

        var originalVkOpened = false
        YagodkaHostMenuDispatcher.dispatchStableIdOrOriginal(
            stableId = "menu_messages",
            onOpenSettings = {},
            onOpenVoiceStudio = {},
            onOriginalEntry = { originalVkOpened = true },
        )
        assertEquals(true, originalVkOpened)
    }

    @Test
    fun voiceStudioEntryRoutesToVoiceStudioCallback() {
        var settingsOpened = false
        var voiceStudioOpened = false

        YagodkaHostMenuDispatcher.dispatch(
            entry = YagodkaHostEntry.VOICE_STUDIO,
            onOpenSettings = { settingsOpened = true },
            onOpenVoiceStudio = { voiceStudioOpened = true },
        )

        assertEquals(false, settingsOpened)
        assertEquals(true, voiceStudioOpened)
    }
}
