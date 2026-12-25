enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")

pluginManagement {
    // YAGODKA owns its build logic. Fast Messenger's legacy conventions are not loaded.
    includeBuild("yagodka-build-logic")
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "YagodkaNext"

// Only first-party YAGODKA extension modules participate in this build.
include(":core:yagodka-runtime")
include(":core:vk-host-compat")
include(":mod:yagodka-ui")
include(":mod:voice-studio")

include(":yagodka-preview")
