plugins {
    id("com.android.application") version "8.7.3" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21" apply false
    id("vkid.manifest.placeholders") version "1.1.0" apply true
}

val vkidClientId = providers.environmentVariable("VKID_CLIENT_ID")
    .orElse(providers.gradleProperty("VKIDClientID"))
    .orElse("54943948")
    .get()
val vkidClientSecret = providers.environmentVariable("VKID_CLIENT_SECRET")
    .orElse(providers.gradleProperty("VKIDClientSecret"))
    .orElse("")
    .get()

vkidManifestPlaceholders {
    init(
        clientId = vkidClientId,
        clientSecret = vkidClientSecret,
    )
}
