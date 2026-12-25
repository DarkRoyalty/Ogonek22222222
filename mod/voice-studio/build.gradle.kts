plugins {
    alias(libs.plugins.yagodka.android.library.compose)
}

android {
    namespace = "com.vknofeelings.yagodka.voice"
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.bundles.compose)
    implementation(libs.core.ktx)
    implementation(libs.kotlinx.coroutines.android)
    implementation("io.github.jaredmdobson:concentus:1.0.2")
    testImplementation(libs.junit)
}
