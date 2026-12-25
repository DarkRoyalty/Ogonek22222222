package com.vknofeelings.app

import com.vknofeelings.app.ui.YagodkaPage
import com.vknofeelings.yagodka.runtime.FeatureAvailability
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test

class YagodkaFeatureCatalogTest {
    private val registry = YagodkaFeatureCatalog.createRegistry()

    @Test
    fun rootNavigationPagesAreRegistered() {
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.HOME))
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.SERVICES))
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.MESSAGES))
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.PROFILE))
    }

    @Test
    fun existingVoiceAndSettingsRemainRegistered() {
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.VOICE))
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.SETTINGS))
    }

    @Test
    fun mediaOutsideMigrationScopeIsNotRegistered() {
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.MUSIC))
        assertTrue(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.VIDEO))
        assertFalse(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.MEDIA))
    }

    @Test
    fun webBackedRoutesAreNotReportedAsNativeReady() {
        assertTrue(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.HOME))
        assertTrue(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.VOICE))
        assertFalse(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.SETTINGS))
        assertFalse(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.FEED))
        assertFalse(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.SEARCH))
        assertFalse(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.MUSIC))
        assertFalse(YagodkaFeatureCatalog.isReady(registry, YagodkaPage.VIDEO))
        assertTrue(YagodkaFeatureCatalog.availability(registry, YagodkaPage.FEED) == FeatureAvailability.EXPERIMENTAL)
        assertTrue(YagodkaFeatureCatalog.availability(registry, YagodkaPage.SETTINGS) == FeatureAvailability.EXPERIMENTAL)
    }

    @Test
    fun musicAndVideoRemainRegisteredAsExperimental() {
        assertTrue(YagodkaFeatureCatalog.availability(registry, YagodkaPage.MUSIC) == FeatureAvailability.EXPERIMENTAL)
        assertTrue(YagodkaFeatureCatalog.availability(registry, YagodkaPage.VIDEO) == FeatureAvailability.EXPERIMENTAL)
    }

    @Test
    fun registeredRoutesResolveToStableFeatureIds() {
        assertNotNull(registry.find("screen.messages.web"))
        assertNotNull(registry.find("screen.auth.diagnostics"))
    }
}
