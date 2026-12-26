enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")

pluginManagement {
    includeBuild("build-logic")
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

// Standalone YAGODKA NEXT Android application and its first-party modules.
include(":app")

include(":core:common")
include(":core:data")
include(":core:database")
include(":core:datastore")
include(":core:domain")
include(":core:logger")
include(":core:model")
include(":core:network")
include(":core:presentation")
include(":core:ui")
include(":core:yagodka-runtime")
include(":core:vk-host-compat")

include(":feature:chatmaterials")
include(":feature:convos")
include(":feature:createchat")
include(":feature:friends")
include(":feature:languagepicker")
include(":feature:messageshistory")
include(":feature:photoviewer")
include(":feature:profile")
include(":feature:settings")

// Kept as separately buildable modules; not required by the app entry point yet.
include(":mod:voice-studio")
include(":mod:yagodka-ui")
include(":yagodka-preview")
