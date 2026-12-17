plugins {
    alias(libs.plugins.fast.android.feature)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "dev.meloda.yagodka.voice"
}

dependencies {
    implementation(project(":core:datastore"))
}
