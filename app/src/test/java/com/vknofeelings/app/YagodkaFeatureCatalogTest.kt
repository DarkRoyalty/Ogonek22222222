package com.vknofeelings.app

import com.vknofeelings.app.ui.YagodkaPage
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
        assertFalse(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.MUSIC))
        assertFalse(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.VIDEO))
        assertFalse(YagodkaFeatureCatalog.isRegistered(registry, YagodkaPage.MEDIA))
    }

    @Test
    fun registeredRoutesResolveToStableFeatureIds() {
        assertNotNull(registry.find("screen.messages.web"))
        assertNotNull(registry.find("screen.auth.diagnostics"))
    }
}
