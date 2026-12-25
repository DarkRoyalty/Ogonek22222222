package com.vknofeelings.yagodka.hostcompat

import com.vknofeelings.yagodka.voice.VoiceStudioConversation
import com.vknofeelings.yagodka.voice.VoiceStudioResult

/**
 * The only host-facing port required by YAGODKA.
 *
 * The VK-side implementation must use data and actions already available to
 * the signed-in host UI. It must not expose credentials or create a new login.
 */
interface YagodkaVkHostPort {
    suspend fun loadVisibleConversations(): List<VoiceStudioConversation>

    /** Called after the user returns a recording from Voice Studio. */
    fun onVoiceStudioResult(result: VoiceStudioResult)

    /** Host-owned routing for a selected YAGODKA settings category. */
    fun onYagodkaSettingsCategorySelected(categoryId: String) = Unit

    /** Must open the original VK settings destination, not a replacement. */
    fun onOpenOriginalVkSettings() = Unit
}

/** Stable YAGODKA entry identifiers for a host menu/drawer adapter. */
enum class YagodkaHostEntry {
    SETTINGS,
    VOICE_STUDIO,
}

/** Describes an entry; the host decides where its native menu should display it. */
data class YagodkaHostMenuItem(
    val entry: YagodkaHostEntry,
    val title: String,
)

object YagodkaHostMenu {
    val items: List<YagodkaHostMenuItem> = listOf(
        YagodkaHostMenuItem(YagodkaHostEntry.SETTINGS, "YAGODKA"),
        YagodkaHostMenuItem(YagodkaHostEntry.VOICE_STUDIO, "Voice Studio"),
    )
}

/** Pure routing contract so host menu integration can be tested independently. */
object YagodkaHostMenuDispatcher {
    fun dispatch(
        entry: YagodkaHostEntry,
        onOpenSettings: () -> Unit,
        onOpenVoiceStudio: () -> Unit,
    ) {
        when (entry) {
            YagodkaHostEntry.SETTINGS -> onOpenSettings()
            YagodkaHostEntry.VOICE_STUDIO -> onOpenVoiceStudio()
        }
    }

    /**
     * Routes only YAGODKA-owned entries. A null/unrecognized entry is returned
     * to the host's original dispatcher unchanged; this is the required
     * pass-through behavior for every native VK menu item.
     */
    fun dispatchOrOriginal(
        entry: YagodkaHostEntry?,
        onOpenSettings: () -> Unit,
        onOpenVoiceStudio: () -> Unit,
        onOriginalEntry: () -> Unit,
    ) {
        if (entry == null) {
            onOriginalEntry()
        } else {
            dispatch(entry, onOpenSettings, onOpenVoiceStudio)
        }
    }
}
