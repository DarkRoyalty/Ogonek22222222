plugins {
    alias(libs.plugins.fast.android.feature)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "dev.meloda.yagodka.voice"
}

dependencies {
    implementation(project(":core:datastore"))

    // VoiceStudioPanel uses Compose Material 3, Foundation and Activity Result launchers.
    implementation(platform(libs.compose.bom))
    implementation(libs.bundles.compose)
    // Activity Result APIs are not versioned by the Compose BOM used in the upstream catalog.
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation(libs.core.ktx)

    // Pure-Java Opus encoder used by the local OGG recorder.
    implementation("io.github.jaredmdobson:concentus:1.0.2")
}
