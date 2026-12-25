plugins {
    alias(libs.plugins.yagodka.android.library.compose)
}

android {
    namespace = "com.vknofeelings.hostcompat"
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
