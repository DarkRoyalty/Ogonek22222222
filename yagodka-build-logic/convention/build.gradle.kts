import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    `kotlin-dsl`
}

group = "dev.yagodka.buildlogic"

java {
    sourceCompatibility = JavaVersion.VERSION_21
    targetCompatibility = JavaVersion.VERSION_21
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_21
    }
}

dependencies {
    compileOnly(libs.kotlin.gradlePlugin)
    compileOnly(libs.android.gradlePlugin)
    compileOnly(libs.compose.gradlePlugin)
}

tasks {
    validatePlugins {
        enableStricterValidation = true
        failOnWarning = true
    }
}

gradlePlugin {
    plugins {
        register("yagodkaAndroidLibrary") {
            id = "yagodka.android.library"
            implementationClass = "YagodkaAndroidLibraryConventionPlugin"
        }
        register("yagodkaAndroidLibraryCompose") {
            id = "yagodka.android.library.compose"
            implementationClass = "YagodkaAndroidLibraryComposeConventionPlugin"
        }
    }
}
