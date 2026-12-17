plugins {
    alias(libs.plugins.fast.android.feature)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "dev.meloda.yagodka.voice"
}

dependencies {
    implementation(project(":core:datastore"))
    implementation("io.github.jaredmdobson:concentus:1.0.2")
}
