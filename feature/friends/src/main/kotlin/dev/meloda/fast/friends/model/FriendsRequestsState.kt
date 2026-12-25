package dev.meloda.fast.friends.model

import androidx.compose.runtime.Immutable
import dev.meloda.fast.ui.model.vk.UiFriend

@Immutable
data class FriendsRequestsState(
    val mode: FriendsRequestsMode = FriendsRequestsMode.INCOMING,
    val users: List<UiFriend> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null
)

enum class FriendsRequestsMode {
    INCOMING, OUTGOING, SUGGESTIONS
}
