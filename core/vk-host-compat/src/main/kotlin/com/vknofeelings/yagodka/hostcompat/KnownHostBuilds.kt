package com.vknofeelings.yagodka.hostcompat

/**
 * Audited source artifacts. These values identify inputs; they do not contain or
 * reproduce any VK implementation code.
 */
object KnownHostBuilds {
    const val ORIGINAL_VK_10_2_VERSION_CODE = 62837L
    const val ORIGINAL_VK_10_2_SOURCE_SHA256 =
        "8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495"

    fun originalVk10_2(derivedApplicationId: String): HostBuildIdentity =
        HostBuildIdentity(
            sourcePackageName = "com.vkontakte.android",
            sourceVersionName = "10.2",
            sourceVersionCode = ORIGINAL_VK_10_2_VERSION_CODE,
            sourceApkSha256 = ORIGINAL_VK_10_2_SOURCE_SHA256,
            derivedApplicationId = derivedApplicationId,
        )
}
