plugins {
    id("com.android.application") version "8.7.3" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21" apply false
    id("vkid.manifest.placeholders") version "1.1.0" apply true
}

// Resolve nullable Gradle providers explicitly to non-null strings.
val vkidClientId: String =
    providers.environmentVariable("VKID_CLIENT_ID").orNull
        ?: providers.gradleProperty("VKIDClientID").orNull
        ?: "54943948"

val vkidClientSecret: String =
    providers.environmentVariable("VKID_CLIENT_SECRET").orNull
        ?: providers.gradleProperty("VKIDClientSecret").orNull
        ?: ""

vkidManifestPlaceholders {
    init(
        clientId = vkidClientId,
        clientSecret = vkidClientSecret,
    )
}
