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

tasks.register("exportReleaseCompileClasspath") {
    doLast {
        val compileClasspath = configurations.getByName("releaseCompileClasspath")
        val output = rootProject.layout.buildDirectory
            .file("host-mod-classpath/${project.name}-release.txt")
            .get()
            .asFile
        output.parentFile.mkdirs()
        output.writeText(
            compileClasspath.files.joinToString(System.getProperty("path.separator")) { it.absolutePath }
        )
        println("Exported ${project.path} release compile classpath to ${output.absolutePath}")
    }
}
