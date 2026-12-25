plugins {
    alias(libs.plugins.yagodka.android.library.compose)
}

android {
    namespace = "dev.yagodka.ui"
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.bundles.compose)
    implementation(libs.core.ktx)
    implementation(libs.compose.activity)
}
