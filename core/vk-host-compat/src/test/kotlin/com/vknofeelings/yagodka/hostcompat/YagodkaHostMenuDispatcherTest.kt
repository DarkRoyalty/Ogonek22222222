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
