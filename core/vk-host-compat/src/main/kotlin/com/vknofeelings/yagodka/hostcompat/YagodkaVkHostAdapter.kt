package com.vknofeelings.yagodka.hostcompat

import androidx.activity.ComponentActivity
import androidx.activity.result.ActivityResultLauncher
import dev.meloda.yagodka.voice.VoiceStudioContract
import dev.meloda.yagodka.voice.VoiceStudioHostBridge
import dev.meloda.yagodka.voice.VoiceStudioHostBridgeRegistry

/**
 * Lifecycle-aware bridge to the YAGODKA Voice Studio Activity.
 *
 * Create this in the host Activity's onCreate, before it reaches STARTED.
 * The original VK host remains responsible for its own navigation and message
 * composer; this adapter only returns a content URI and conversation ID.
 */
class YagodkaVkHostAdapter private constructor(
    private val host: YagodkaVkHostPort,
    private val bridge: VoiceStudioHostBridge,
    private val launcher: ActivityResultLauncher<Unit>,
) {
    fun openVoiceStudio() {
        launcher.launch(Unit)
    }

    /** Route a selected YAGODKA menu item without replacing host navigation. */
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

            val launcher = activity.registerForActivityResult(VoiceStudioContract()) { result ->
                if (result != null) host.onVoiceStudioResult(result)
            }
            return YagodkaVkHostAdapter(host, bridge, launcher)
        }
    }
}
