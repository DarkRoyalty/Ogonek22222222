plugins {
    alias(libs.plugins.yagodka.android.library)
}

android {
    namespace = "com.vknofeelings.yagodka.runtime"
}

dependencies {
    implementation(libs.kotlinx.coroutines.core)
    testImplementation(libs.junit)
}
