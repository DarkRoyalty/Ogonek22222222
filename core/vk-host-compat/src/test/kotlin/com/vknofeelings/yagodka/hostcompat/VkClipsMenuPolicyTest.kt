package com.vknofeelings.yagodka.hostcompat

import org.junit.Assert.assertEquals
import org.junit.Test

class VkClipsMenuPolicyTest {
    private val auditedHost = KnownHostBuilds.originalVk10_2("com.yagodka.mod")

    @Test
    fun hidesOnlyClipsEntryForExactAuditedVkApk() {
        assertEquals(
            false,
            VkClipsMenuPolicy.shouldDisplayMenuItem(
                auditedHost,
                VkClipsMenuPolicy.ORIGINAL_VK_10_2_CLIPS_MENU_ITEM_ID,
            ),
        )
    }

    @Test
    fun preservesEveryOtherOriginalVkMenuEntry() {
        assertEquals(
            true,
            VkClipsMenuPolicy.shouldDisplayMenuItem(auditedHost, 0x7f0b1d74),
        )
        assertEquals(
            true,
            VkClipsMenuPolicy.shouldDisplayMenuItem(auditedHost, 0x7f0b1d72),
        )
        assertEquals(
            true,
            VkClipsMenuPolicy.shouldDisplayMenuItem(auditedHost, 0x7f0b1d53),
        )
    }

    @Test
    fun doesNotHideClipsOnAnUnrecognizedVkBuild() {
        val changedHost = auditedHost.copy(sourceApkSha256 = "a".repeat(64))
        assertEquals(
            true,
            VkClipsMenuPolicy.shouldDisplayMenuItem(
                changedHost,
                VkClipsMenuPolicy.ORIGINAL_VK_10_2_CLIPS_MENU_ITEM_ID,
            ),
        )
    }

    @Test
    fun filtersOnlyClipsAndPreservesOriginalItemsAndOrder() {
        data class MenuItem(val id: Int, val title: String)
        val items = listOf(
            MenuItem(0x7f0b1d74, "News"),
            MenuItem(0x7f0b1d5b, "Clips"),
            MenuItem(0x7f0b1d72, "Messages"),
            MenuItem(0x7f0b1d53, "Music"),
        )

        val filtered = VkClipsMenuPolicy.filterMenuItems(
            auditedHost,
            items,
            MenuItem::id,
        )

        assertEquals(
            listOf("News", "Messages", "Music"),
            filtered.map(MenuItem::title),
        )
    }

    @Test
    fun doesNotHideAnyOtherMenuItemEvenOnAuditedBuild() {
        assertEquals(
            true,
            VkClipsMenuPolicy.shouldDisplayMenuItem(auditedHost, 0x7f0b1d5c),
        )
    }
}
