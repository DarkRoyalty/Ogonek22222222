package com.vknofeelings.yagodka.hostcompat

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class HostBuildConstraintTest {
    private val sourceHash = "a".repeat(64)

    @Test
    fun exactSourceAndDerivedIdentityAreRequired() {
        val constraint = HostBuildConstraint(
            sourcePackageName = "com.vkontakte.android",
            sourceVersionName = "10.2",
            sourceVersionCode = 62837,
            sourceApkSha256 = sourceHash,
            derivedApplicationId = "com.vknofeelings.app",
        )
        val actual = HostBuildIdentity(
            sourcePackageName = "com.vkontakte.android",
            sourceVersionName = "10.2",
            sourceVersionCode = 62837,
            sourceApkSha256 = sourceHash.uppercase(),
            derivedApplicationId = "com.vknofeelings.app",
        )

        assertEquals(CompatibilityResult.Compatible, constraint.evaluate(actual))
    }

    @Test
    fun auditedVkBaselineUsesSeparateYagodkaApplicationId() {
        val identity = KnownHostBuilds.originalVk10_2("com.vknofeelings.app")

        assertEquals("com.vkontakte.android", identity.sourcePackageName)
        assertEquals(62837L, identity.sourceVersionCode)
        assertEquals("com.vknofeelings.app", identity.derivedApplicationId)
    }

    @Test
    fun differentSourceArtifactFailsClosed() {
        val constraint = HostBuildConstraint(
            sourcePackageName = "com.vkontakte.android",
            sourceVersionName = "10.2",
            sourceVersionCode = 62837,
            sourceApkSha256 = sourceHash,
            derivedApplicationId = "com.vknofeelings.app",
        )
        val actual = HostBuildIdentity(
            sourcePackageName = "com.vkontakte.android",
            sourceVersionName = "10.2",
            sourceVersionCode = 62837,
            sourceApkSha256 = "b".repeat(64),
            derivedApplicationId = "com.vknofeelings.app",
        )

        val result = constraint.evaluate(actual)
        assertTrue(result is CompatibilityResult.Incompatible)
        assertEquals(
            listOf("sourceApkSha256"),
            (result as CompatibilityResult.Incompatible).mismatches,
        )
    }
}
