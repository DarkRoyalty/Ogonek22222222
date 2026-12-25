package com.vknofeelings.yagodka.hostcompat

import androidx.activity.ComponentActivity
import androidx.activity.result.ActivityResultLauncher
import com.vknofeelings.yagodka.voice.VoiceStudioContract
import com.vknofeelings.yagodka.voice.VoiceStudioHostBridge
import com.vknofeelings.yagodka.voice.VoiceStudioHostBridgeRegistry
import dev.yagodka.ui.YagodkaSettingsContract

/**
 * Lifecycle-aware bridge to the YAGODKA settings and Voice Studio Activities.
 *
 * Register from the host Activity's onCreate, before it reaches STARTED.
 * VK remains responsible for its own navigation, authentication and composer.
 */
class YagodkaVkHostAdapter private constructor(
    private val host: YagodkaVkHostPort,
    private val bridge: VoiceStudioHostBridge,
    private val voiceStudioLauncher: ActivityResultLauncher<Unit>,
    private val settingsLauncher: ActivityResultLauncher<Unit>,
) {
    fun openVoiceStudio() {
        voiceStudioLauncher.launch(Unit)
    }

    fun openYagodkaSettings() {
        settingsLauncher.launch(Unit)
    }

    /** Default menu routing opens the YAGODKA settings surface or Voice Studio. */
    fun onMenuEntrySelected(entry: YagodkaHostEntry) {
        onMenuEntrySelected(entry, ::openYagodkaSettings)
    }

    /** Allows the host to override only the settings destination when required. */
    fun onMenuEntrySelected(
        entry: YagodkaHostEntry,
        onOpenSettings: () -> Unit,
    ) {
        YagodkaHostMenuDispatcher.dispatch(
            entry = entry,
            onOpenSettings = onOpenSettings,
            onOpenVoiceStudio = ::openVoiceStudio,
        )
    }

    /** Call when the owning host Activity is permanently disposed. */
    fun dispose() {
        VoiceStudioHostBridgeRegistry.clear(bridge)
    }

    companion object {
        fun register(
            activity: ComponentActivity,
            host: YagodkaVkHostPort,
        ): YagodkaVkHostAdapter {
            val bridge = VoiceStudioHostBridge {
                host.loadVisibleConversations()
            }
            VoiceStudioHostBridgeRegistry.install(bridge)

            val voiceStudioLauncher =
                activity.registerForActivityResult(VoiceStudioContract()) { result ->
                    if (result != null) host.onVoiceStudioResult(result)
                }
            val settingsLauncher =
                activity.registerForActivityResult(YagodkaSettingsContract()) { categoryId ->
                    when (categoryId) {
                        null -> Unit
                        "voice_studio" -> voiceStudioLauncher.launch(Unit)
                        "vk_original" -> host.onOpenOriginalVkSettings()
                        else -> host.onYagodkaSettingsCategorySelected(categoryId)
                    }
                }
            return YagodkaVkHostAdapter(
                host = host,
                bridge = bridge,
                voiceStudioLauncher = voiceStudioLauncher,
                settingsLauncher = settingsLauncher,
            )
        }
    }
}
