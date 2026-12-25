plugins {
    alias(libs.plugins.fast.android.library)
}

android {
    namespace = "com.vknofeelings.yagodka.runtime"
}

dependencies {
    implementation(libs.kotlinx.coroutines.core)
    testImplementation(libs.junit)
}
