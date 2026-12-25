plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose)
}

android {
    namespace = "com.vknofeelings.yagodka.preview"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.vknofeelings.yagodka.preview"
        minSdk = 23
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0-preview"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }
    buildFeatures {
        compose = true
    }
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.bundles.compose)
    implementation(libs.core.ktx)
    implementation(project(":mod:yagodka-ui"))
    implementation(project(":mod:voice-studio"))
}
