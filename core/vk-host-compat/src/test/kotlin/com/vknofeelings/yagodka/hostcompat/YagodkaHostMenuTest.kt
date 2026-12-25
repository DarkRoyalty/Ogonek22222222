package com.vknofeelings.yagodka.hostcompat

import org.junit.Assert.assertEquals
import org.junit.Test

class YagodkaHostMenuTest {
    @Test
    fun menuContainsOnlyYagodkaOwnedEntryPoints() {
        assertEquals(
            listOf(YagodkaHostEntry.SETTINGS, YagodkaHostEntry.VOICE_STUDIO),
            YagodkaHostMenu.items.map { it.entry },
        )
    }

    @Test
    fun menuDispatcherRoutesSettingsAndVoiceStudio() {
        val events = mutableListOf<String>()
        YagodkaHostMenuDispatcher.dispatch(
            YagodkaHostEntry.SETTINGS,
            onOpenSettings = { events += "settings" },
            onOpenVoiceStudio = { events += "voice" },
        )
        YagodkaHostMenuDispatcher.dispatch(
            YagodkaHostEntry.VOICE_STUDIO,
            onOpenSettings = { events += "settings" },
            onOpenVoiceStudio = { events += "voice" },
        )
        assertEquals(listOf("settings", "voice"), events)
    }

    @Test
    fun menuLabelsAreStableAndNonBlank() {
        assertEquals(listOf("YAGODKA", "Voice Studio"), YagodkaHostMenu.items.map { it.title })
        assert(YagodkaHostMenu.items.all { it.title.isNotBlank() })
    }
}
