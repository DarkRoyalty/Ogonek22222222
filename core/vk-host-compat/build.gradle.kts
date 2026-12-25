plugins {
    alias(libs.plugins.fast.android.library)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "com.vknofeelings.yagodka.hostcompat"
}

dependencies {
    implementation(projects.core.yagodkaRuntime)
    implementation(projects.mod.voiceStudio)
    implementation(projects.mod.yagodkaUi)
    implementation(platform(libs.compose.bom))
    implementation(libs.bundles.compose)
    implementation(libs.compose.activity)
    testImplementation(libs.junit)
}
