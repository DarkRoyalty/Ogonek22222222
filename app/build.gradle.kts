plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("vkid.manifest.placeholders")
}

val configuredVkId = providers.environmentVariable("VKID_CLIENT_ID")
    .orElse(providers.gradleProperty("VKIDClientID"))
    .orElse("54943948")
    .get()
val configuredVkSecret = providers.environmentVariable("VKID_CLIENT_SECRET")
    .orElse(providers.gradleProperty("VKIDClientSecret"))
    .orElse("")
    .get()

android {
    namespace = "com.vknofeelings.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.vknofeelings.app"
        minSdk = 26
        targetSdk = 35
        versionCode = 4
        versionName = "0.4.0"

        manifestPlaceholders["VKIDClientID"] = configuredVkId
        manifestPlaceholders["VKIDClientSecret"] = configuredVkSecret
        manifestPlaceholders["VKIDRedirectHost"] = "vk.ru"
        manifestPlaceholders["VKIDRedirectScheme"] = "vk$configuredVkId"

        buildConfigField("boolean", "VKID_CONFIGURED", configuredVkSecret.isNotBlank().toString())
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.activity:activity-compose:1.10.0")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("com.vk.id:vkid:2.7.3")
    debugImplementation("androidx.compose.ui:ui-tooling")
}
