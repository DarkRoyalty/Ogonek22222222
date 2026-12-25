package com.vknofeelings.yagodka.hostcompat

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class HostBuildConstraintTest {
    private val signer = "a".repeat(64)

    @Test
    fun exactBuildAndSignerAreRequired() {
        val constraint = HostBuildConstraint(
            packageName = "com.example.host",
            versionName = "1.2.3",
            versionCode = 123,
            signerSha256 = signer,
        )
        val actual = HostBuildIdentity(
            packageName = "com.example.host",
            versionName = "1.2.3",
            versionCode = 123,
            signerSha256 = signer.uppercase(),
        )

        assertEquals(CompatibilityResult.Compatible, constraint.evaluate(actual))
    }

    @Test
    fun missingSignerFailsClosed() {
        val constraint = HostBuildConstraint(
            packageName = "com.example.host",
            versionName = "1.2.3",
            versionCode = 123,
            signerSha256 = signer,
        )
        val actual = HostBuildIdentity(
            packageName = "com.example.host",
            versionName = "1.2.3",
            versionCode = 123,
            signerSha256 = null,
        )

        val result = constraint.evaluate(actual)
        assertTrue(result is CompatibilityResult.Incompatible)
        assertEquals(listOf("signer"), (result as CompatibilityResult.Incompatible).mismatches)
    }
}
