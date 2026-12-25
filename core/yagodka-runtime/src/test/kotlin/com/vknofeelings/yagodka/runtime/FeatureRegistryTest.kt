package com.vknofeelings.yagodka.runtime

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class FeatureRegistryTest {
    @Test
    fun registrationIsStableAndRejectsDuplicateIds() {
        val registry = FeatureRegistry()
        val feature = FeatureDescriptor(
            id = "voice.studio",
            title = "Voice Studio",
            category = FeatureCategory.VOICE,
        )

        assertTrue(registry.register(feature) is FeatureRegistry.RegistrationResult.Registered)
        assertTrue(registry.register(feature) is FeatureRegistry.RegistrationResult.Duplicate)
        assertEquals(listOf(feature), registry.snapshot())
    }

    @Test
    fun categoryQueryReturnsOnlyMatchingFeatures() {
        val registry = FeatureRegistry()
        registry.register(FeatureDescriptor("voice.studio", "Voice Studio", FeatureCategory.VOICE))
        registry.register(FeatureDescriptor("profile.actions", "Profile actions", FeatureCategory.PROFILE))

        assertEquals(
            listOf("voice.studio"),
            registry.byCategory(FeatureCategory.VOICE).map { it.id },
        )
    }
}
