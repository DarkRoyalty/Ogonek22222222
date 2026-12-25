plugins {
    alias(libs.plugins.fast.android.library)
}

android {
    namespace = "com.vknofeelings.yagodka.hostcompat"
}

dependencies {
    implementation(projects.core.yagodkaRuntime)
    testImplementation(libs.junit)
}
