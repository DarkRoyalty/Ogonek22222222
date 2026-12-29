plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.kotlin.plugin.serialization")
}

val otaBaseUrl = providers.gradleProperty("YAGODKA_OTA_BASE_URL").orElse("").get()
val otaManifestPublicKey = providers.gradleProperty("YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64").orElse("").get()
val otaChannel = providers.gradleProperty("YAGODKA_OTA_CHANNEL").orElse("stable-akane").get()
val otaVariant = providers.gradleProperty("YAGODKA_OTA_VARIANT").orElse("akane").get()
fun buildConfigString(value: String) = "\"" + value.replace("\\", "\\\\").replace("\"", "\\\"") + "\""

android {
    namespace = "com.vknofeelings.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.vknofeelings.app"
        minSdk = 26
        targetSdk = 36
        versionCode = 12
        versionName = "1.0.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    defaultConfig {
        buildConfigField("String", "YAGODKA_OTA_BASE_URL", buildConfigString(otaBaseUrl))
        buildConfigField("String", "YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64", buildConfigString(otaManifestPublicKey))
        buildConfigField("String", "YAGODKA_OTA_CHANNEL", buildConfigString(otaChannel))
        buildConfigField("String", "YAGODKA_OTA_VARIANT", buildConfigString(otaVariant))
    }

    // Stable insertion points consumed by the ordered YAGODKA identity/signing generator.
    signingConfigs {
    }

    buildTypes {
        debug {
        }
        release {
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }

}

dependencies {
    // YAGODKA remains the canonical application; Fast Messenger features are integrated as libraries.
    implementation(projects.core.common)
    implementation(projects.core.data)
    implementation(projects.core.database)
    implementation(projects.core.datastore)
    implementation(projects.core.domain)
    implementation(projects.core.logger)
    implementation(projects.core.model)
    implementation(projects.core.network)
    implementation(projects.core.presentation)
    implementation(projects.core.ui)
    implementation(projects.core.yagodkaRuntime)
    implementation(projects.core.vkHostCompat)
    implementation(projects.mod.voiceStudio)
    implementation(projects.mod.yagodkaUi)

    implementation(projects.feature.chatmaterials)
    implementation(projects.feature.convos)
    implementation(projects.feature.createchat)
    implementation(projects.feature.friends)
    implementation(projects.feature.languagepicker)
    implementation(projects.feature.messageshistory)
    implementation(projects.feature.photoviewer)
    implementation(projects.feature.profile)
    implementation(projects.feature.settings)

    // Shared Fast Messenger runtime dependencies.
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.activity:activity-compose:1.10.0")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    implementation(libs.lifecycle.runtime.ktx)
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")
    implementation(libs.compose.lifecycle.runtime)
    implementation(libs.lifecycle.viewmodel.ktx)
    implementation(libs.core.ktx)
    implementation(libs.appcompat)
    implementation(libs.preference.ktx)
    implementation(libs.material)

    implementation(libs.accompanist.permissions)
    implementation(libs.coil)
    implementation(libs.coil.compose)
    implementation(libs.haze)
    implementation(libs.haze.materials)
    implementation(libs.bundles.nanokt)
    implementation(libs.androidx.navigation.compose)
    implementation(libs.kotlin.serialization)

    implementation(libs.koin.core)
    implementation(libs.koin.android)
    implementation(libs.koin.androidx.compose)
    implementation(libs.koin.androidx.compose.navigation)

    implementation(libs.kotlinx.coroutines.core)
    implementation(libs.kotlinx.coroutines.android)

    // YAGODKA-owned networking and media stack stays intact.
    implementation("org.bouncycastle:bcprov-jdk18on:1.80")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")
    implementation("com.squareup.retrofit2:retrofit:2.11.0")
    implementation("com.squareup.retrofit2:converter-gson:2.11.0")
    implementation("androidx.media3:media3-exoplayer:1.5.1")
    implementation("androidx.media3:media3-exoplayer-hls:1.5.1")
    implementation("androidx.media3:media3-ui:1.5.1")
    implementation("androidx.paging:paging-runtime:3.3.5")
    implementation("androidx.paging:paging-compose:3.3.5")

    debugImplementation(libs.compose.ui.tooling)
    debugImplementation(libs.compose.ui.test.manifest)
    testImplementation(libs.junit)
    androidTestImplementation(libs.compose.ui.test.junit4)
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.6.1")
}
