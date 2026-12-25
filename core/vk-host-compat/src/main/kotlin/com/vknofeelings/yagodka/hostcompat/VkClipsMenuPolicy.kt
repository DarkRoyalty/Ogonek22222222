package com.vknofeelings.yagodka.hostcompat

/**
 * Narrow visibility policy for the Clips drawer entry in the one audited VK APK.
 *
 * This class does not modify VK resources or install hooks. A supported host
 * integration may consult it while rendering a menu item; all unknown builds
 * and all other menu entries remain visible and owned by VK.
 */
object VkClipsMenuPolicy {
    const val ORIGINAL_VK_10_2_CLIPS_MENU_ITEM_ID: Int = 0x7f0b1d5b

    /**
     * Returns false only for the exact audited source APK and Clips item.
     * The caller must pass the source identity verified before host integration.
     */
    fun shouldDisplayMenuItem(
        host: HostBuildIdentity,
        menuItemId: Int,
    ): Boolean {
        val isAuditedHost = host.sourcePackageName == "com.vkontakte.android" &&
            host.sourceVersionName == "10.2" &&
            host.sourceVersionCode == KnownHostBuilds.ORIGINAL_VK_10_2_VERSION_CODE &&
            host.sourceApkSha256.equals(
                KnownHostBuilds.ORIGINAL_VK_10_2_SOURCE_SHA256,
                ignoreCase = true,
            )

        return !(isAuditedHost && menuItemId == ORIGINAL_VK_10_2_CLIPS_MENU_ITEM_ID)
    }

    /**
     * Filters a host-provided menu collection without changing item objects,
     * order, click listeners, or identifiers. The host remains responsible for
     * rendering and dispatching every retained item.
     */
    fun <T> filterMenuItems(
        host: HostBuildIdentity,
        items: List<T>,
        itemId: (T) -> Int,
    ): List<T> = items.filter { item ->
        shouldDisplayMenuItem(host, itemId(item))
    }
}
