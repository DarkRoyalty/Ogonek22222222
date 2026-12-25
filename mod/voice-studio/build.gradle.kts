plugins {
    alias(libs.plugins.fast.android.library)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "dev.meloda.yagodka.voice"
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.bundles.compose)
    implementation(libs.core.ktx)
    implementation(libs.kotlinx.coroutines.android)
    implementation("io.github.jaredmdobson:concentus:1.0.2")
    testImplementation(libs.junit)
}
