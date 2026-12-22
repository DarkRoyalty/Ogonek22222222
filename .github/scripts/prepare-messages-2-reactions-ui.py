#!/usr/bin/env python3
"""Connect VK reaction counters, picker UI, selection and refresh."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
def patch(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    # MessagesList has one identical attachment callback in incoming and outgoing branches.
    if rel.endswith("/MessagesList.kt") and old.startswith("                                message = item,"):
        if n not in (1, 2):
            raise RuntimeError(f"{rel}: expected one or two message-list anchors, found {n}: {old[:120]!r}")
    elif n != 1:
        raise RuntimeError(f"{rel}: expected one anchor, found {n}: {old[:120]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

ui = "core/ui/src/main/kotlin/dev/meloda/fast/ui/model/vk/MessageUiItem.kt"
patch(ui, "import dev.meloda.fast.common.ImmutableList\n",
"""import dev.meloda.fast.common.ImmutableList

data class MessageReactionUi(
    val reactionId: Int,
    val count: Int,
    val selectedByMe: Boolean,
    val imageUrl: String?,
    val reactedPeers: List<MessageReactedPeerUi> = emptyList(),
    val reactedPeersLoaded: Boolean = false
)

data class MessageReactionAssetUi(
    val reactionId: Int,
    val imageUrl: String?
)

data class MessageReactedPeerUi(
    val userId: Long,
    val reactionId: Int,
    val fullName: String,
    val avatarUrl: String?
)
""")
patch(ui, "        val replySummary: AnnotatedString?\n",
"""        val replySummary: AnnotatedString?,
        val reactions: List<MessageReactionUi> = emptyList(),
        val availableReactions: List<MessageReactionAssetUi> = emptyList()
""")

mapper = "core/domain/src/main/kotlin/dev/meloda/fast/domain/util/MessageUiMapper.kt"
patch(mapper, "    isSelected: Boolean\n): MessageUiItem = when {",
"""    isSelected: Boolean,
    reactions: List<dev.meloda.fast.ui.model.vk.MessageReactionUi> = emptyList(),
    availableReactions: List<dev.meloda.fast.ui.model.vk.MessageReactionAssetUi> = emptyList()
): MessageUiItem = when {""")
patch(mapper, "        replySummary = replyMessage?.extractReplySummary(resourceProvider.resources)\n",
"""        replySummary = replyMessage?.extractReplySummary(resourceProvider.resources),
        reactions = reactions,
        availableReactions = availableReactions
""")

iface = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
patch(iface, "    fun onAttachmentButtonClicked()\n",
"    fun onAttachmentButtonClicked()\n    fun onReactionSelected(cmId: Long, reactionId: Int)\n    fun onReactionDetailsRequested(cmId: Long, reactionId: Int)\n")

vm = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
patch(vm, "import dev.meloda.fast.ui.model.vk.MessageUiItem\n",
"""import dev.meloda.fast.ui.model.vk.MessageUiItem
import dev.meloda.fast.ui.model.vk.MessageReactionUi
import dev.meloda.fast.ui.model.vk.MessageReactionAssetUi
import dev.meloda.fast.ui.model.vk.MessageReactedPeerUi
""")
patch(vm, "    private var editMessage: VkMessage? = null\n",
"""    private var editMessage: VkMessage? = null
    private var reactionCountersByCmId: Map<Long, List<MessageReactionUi>> = emptyMap()
    private var availableReactionAssets: List<MessageReactionAssetUi> = emptyList()
    private var reactedPeersByMessageReaction: Map<Pair<Long, Int>, List<MessageReactedPeerUi>> = emptyMap()
""")
patch(vm, "        loadConvo()\n        loadMessagesHistory()\n",
"        loadConvo()\n        loadMessagesHistory()\n        loadReactionAssets()\n")
patch(vm, "    override fun onMessageInputChanged(newText: TextFieldValue) {\n",
"""    override fun onReactionSelected(cmId: Long, reactionId: Int) {
        val peerId = screenState.value.convoId
        val isSelected = reactionCountersByCmId[cmId].orEmpty()
            .firstOrNull { it.reactionId == reactionId }?.selectedByMe == true
        val request = if (isSelected) messagesUseCase.deleteReaction(peerId, cmId)
        else messagesUseCase.sendReaction(peerId, cmId, reactionId)
        request.listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = { refreshMessageReactions() }
            )
        }
    }

    override fun onReactionDetailsRequested(cmId: Long, reactionId: Int) {
        val peerId = screenState.value.convoId
        messagesUseCase.getReactedPeers(peerId, cmId, reactionId).listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = { response ->
                    val profiles = response.profiles.associateBy { it.id }
                    val peers = response.reactions.mapNotNull { item ->
                        val profile = profiles[item.userId] ?: return@mapNotNull null
                        MessageReactedPeerUi(
                            userId = profile.id,
                            reactionId = item.reactionId,
                            fullName = listOf(profile.firstName, profile.lastName).joinToString(" ").trim(),
                            avatarUrl = profile.photo100 ?: profile.photo50
                        )
                    }
                    reactedPeersByMessageReaction = reactedPeersByMessageReaction + ((cmId to reactionId) to peers)
                    syncUiMessages()
                }
            )
        }
    }

    override fun onMessageInputChanged(newText: TextFieldValue) {
""")
patch(vm, "                    this.messages.emit(fullMessages)\n                    syncUiMessages()\n                    canPaginate.setValue { itemsCountSufficient }\n",
"""                    this.messages.emit(fullMessages)
                    syncUiMessages()
                    refreshMessageReactions()
                    canPaginate.setValue { itemsCountSufficient }
""")
patch(vm, "        messages.setValue { newMessages }\n\n        syncUiMessages()\n    }\n\n    private fun handleEditedMessage",
"""        messages.setValue { newMessages }

        syncUiMessages()
        refreshMessageReactions()
    }

    private fun handleEditedMessage""")
patch(vm, "                convo = screenState.value.convo,\n                isSelected = screenState.value.editCmId == message.cmId ||\n",
"""                convo = screenState.value.convo,
                reactions = reactionCountersByCmId[message.cmId].orEmpty().map { reaction ->
                    reaction.copy(
                        reactedPeers = reactedPeersByMessageReaction[message.cmId to reaction.reactionId].orEmpty(),
                        reactedPeersLoaded = reactedPeersByMessageReaction.containsKey(message.cmId to reaction.reactionId)
                    )
                },
                availableReactions = availableReactionAssets,
                isSelected = screenState.value.editCmId == message.cmId ||
""")
patch(vm, "    companion object {\n        const val MESSAGES_LOAD_COUNT = 30\n        const val MAX_ATTACHMENT_BYTES = 50 * 1024 * 1024\n    }\n",
"""    private fun loadReactionAssets() {
        messagesUseCase.getReactionsAssets().listenValue(viewModelScope) { state ->
            state.processState(
                error = { /* VK catalog is optional; do not fabricate reaction IDs. */ },
                success = { response ->
                    val assetsById = (response.assets + response.overrideAssets).associateBy { it.reactionId }
                    availableReactionAssets = response.reactionIds.distinct().map { id ->
                        MessageReactionAssetUi(id, assetsById[id]?.links?.staticUrl)
                    }
                    if (messages.value.isNotEmpty()) refreshMessageReactions()
                    else syncUiMessages()
                }
            )
        }
    }

    private fun refreshMessageReactions() {
        val peerId = screenState.value.convoId
        val cmIds = messages.value.map { it.cmId }.filter { it > 0L }.distinct()
        if (peerId <= 0L || cmIds.isEmpty()) {
            reactionCountersByCmId = emptyMap()
            syncUiMessages()
            return
        }
        messagesUseCase.getMessagesReactions(peerId, cmIds).listenValue(viewModelScope) { state ->
            state.processState(
                error = { /* Keep last known counters if VK is temporarily unavailable. */ },
                success = { response ->
                    val assetById = availableReactionAssets.associateBy { it.reactionId }
                    reactionCountersByCmId = response.items.associate { item ->
                        item.cmId to item.counters.map { counter ->
                            MessageReactionUi(
                                reactionId = counter.reactionId,
                                count = counter.count,
                                selectedByMe = UserConfig.userId in counter.userIds,
                                imageUrl = assetById[counter.reactionId]?.imageUrl
                            )
                        }
                    }
                    syncUiMessages()
                }
            )
        }
    }

    companion object {
        const val MESSAGES_LOAD_COUNT = 30
        const val MAX_ATTACHMENT_BYTES = 50 * 1024 * 1024
    }
""")

bubble = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt"
patch(bubble, "import androidx.compose.material3.LocalContentColor\n",
"""import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.TextButton
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.mutableStateOf
import coil.compose.AsyncImage
""")
patch(bubble, "import dev.meloda.fast.ui.model.vk.SendingStatus\n",
"""import dev.meloda.fast.ui.model.vk.SendingStatus
import dev.meloda.fast.ui.model.vk.MessageReactionUi
import dev.meloda.fast.ui.model.vk.MessageReactionAssetUi
""")
patch(bubble, "    onBubbleWidthChange: (Int) -> Unit = {},\n    isGroupStart: Boolean = true,\n    isGroupEnd: Boolean = true,\n) {",
"""    onBubbleWidthChange: (Int) -> Unit = {},
    isGroupStart: Boolean = true,
    isGroupEnd: Boolean = true,
    reactions: List<MessageReactionUi> = emptyList(),
    availableReactions: List<MessageReactionAssetUi> = emptyList(),
    onReactionSelected: (Int) -> Unit = {},
    onReactionDetailsRequested: (Int) -> Unit = {},
) {""")
patch(bubble,
"""            }
        }
    }
}

@Immutable
private data class MessageBubbleColors""",
"""            }

            if (reactions.isNotEmpty() || availableReactions.isNotEmpty()) {
                var reactionMenuExpanded by remember { mutableStateOf(false) }
                var reactionDetailsId by remember { mutableStateOf<Int?>(null) }
                Row(
                    modifier = Modifier
                        .padding(start = 4.dp, top = 3.dp)
                        .align(if (isOut) Alignment.End else Alignment.Start),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    reactions.forEach { reaction ->
                        Surface(
                            onClick = {
                                reactionDetailsId = reaction.reactionId
                                onReactionDetailsRequested(reaction.reactionId)
                            },
                            shape = CircleShape,
                            color = if (reaction.selectedByMe) MaterialTheme.colorScheme.primaryContainer
                                else MaterialTheme.colorScheme.surfaceVariant,
                            contentColor = if (reaction.selectedByMe) MaterialTheme.colorScheme.onPrimaryContainer
                                else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier
                                .padding(end = 4.dp)
                                .border(
                                    width = 1.dp,
                                    color = MaterialTheme.colorScheme.primary.copy(
                                        alpha = if (reaction.selectedByMe) 0.48f else 0.12f
                                    ),
                                    shape = CircleShape
                                )
                        ) {
                            Row(
                                modifier = Modifier.padding(horizontal = 7.dp, vertical = 4.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                if (reaction.imageUrl != null) {
                                    AsyncImage(
                                        model = reaction.imageUrl,
                                        contentDescription = null,
                                        modifier = Modifier.size(18.dp)
                                    )
                                } else {
                                    Text(reaction.reactionId.toString())
                                }
                                Text(
                                    text = reaction.count.toString(),
                                    modifier = Modifier.padding(start = 4.dp),
                                    style = MaterialTheme.typography.labelSmall
                                )
                            }
                        }
                    }
                    Box {
                        IconButton(
                            onClick = { reactionMenuExpanded = true },
                            modifier = Modifier.size(30.dp)
                        ) { Text("+") }
                        DropdownMenu(
                            expanded = reactionMenuExpanded,
                            onDismissRequest = { reactionMenuExpanded = false }
                        ) {
                            availableReactions.forEach { asset ->
                                DropdownMenuItem(
                                    text = {
                                        Row(verticalAlignment = Alignment.CenterVertically) {
                                            if (asset.imageUrl != null) {
                                                AsyncImage(
                                                    model = asset.imageUrl,
                                                    contentDescription = null,
                                                    modifier = Modifier.size(24.dp)
                                                )
                                            }
                                            Text(
                                                text = "Реакция " + asset.reactionId,
                                                modifier = Modifier.padding(start = 8.dp)
                                            )
                                        }
                                    },
                                    onClick = {
                                        reactionMenuExpanded = false
                                        onReactionSelected(asset.reactionId)
                                    }
                                )
                            }
                        }
                    }
                }
                val selectedReaction = reactions.firstOrNull { it.reactionId == reactionDetailsId }
                if (reactionDetailsId != null && selectedReaction != null) {
                    AlertDialog(
                        onDismissRequest = { reactionDetailsId = null },
                        title = { Text("Кто поставил реакцию") },
                        text = {
                            Column {
                                if (selectedReaction.reactedPeers.isEmpty()) {
                                    Text(if (selectedReaction.reactedPeersLoaded) "Список участников недоступен." else "Загружаем участников…")
                                }
                                selectedReaction.reactedPeers.forEach { peer ->
                                    Row(
                                        modifier = Modifier.padding(vertical = 5.dp),
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        if (peer.avatarUrl != null) {
                                            AsyncImage(
                                                model = peer.avatarUrl,
                                                contentDescription = null,
                                                modifier = Modifier.size(36.dp).clip(CircleShape)
                                            )
                                        }
                                        Text(
                                            text = peer.fullName,
                                            modifier = Modifier.padding(start = 10.dp)
                                        )
                                    }
                                }
                            }
                        },
                        confirmButton = {
                            TextButton(onClick = { reactionDetailsId = null }) { Text("Закрыть") }
                        }
                    )
                }
            }
        }
    }
}

@Immutable
private data class MessageBubbleColors""")

incoming = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubbleIncoming.kt"
patch(incoming, "    onReplyClick: () -> Unit = {}\n) {",
"    onReplyClick: () -> Unit = {},\n    onReactionSelected: (Int) -> Unit = {},\n    onReactionDetailsRequested: (Int) -> Unit = {}\n) {")
patch(incoming, "                        onReplyClick = currentOnReplyClick,\n",
"""                        onReplyClick = currentOnReplyClick,
                        isGroupStart = !message.isInChat || message.showName,
                        isGroupEnd = message.showAvatar,
                        reactions = message.reactions,
                        availableReactions = message.availableReactions,
                        onReactionSelected = onReactionSelected,
                        onReactionDetailsRequested = onReactionDetailsRequested,
""")

outgoing = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubbleOutgoing.kt"
patch(outgoing, "    onReplyClick: () -> Unit = {}\n) {",
"    onReplyClick: () -> Unit = {},\n    onReactionSelected: (Int) -> Unit = {},\n    onReactionDetailsRequested: (Int) -> Unit = {}\n) {")
patch(outgoing, "                    onReplyClick = currentOnReplyClick\n",
"""                    onReplyClick = currentOnReplyClick,
                    reactions = message.reactions,
                    availableReactions = message.availableReactions,
                    onReactionSelected = onReactionSelected,
                    onReactionDetailsRequested = onReactionDetailsRequested
""")

listing = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt"
patch(listing,
"""                            IncomingMessageBubble(
                                modifier =
                                    Modifier
                                        .padding(vertical = 4.dp)""",
"""                            IncomingMessageBubble(
                                modifier =
                                    Modifier
                                        .padding(
                                            top = if (item.showName || !item.isInChat) 4.dp else 1.dp,
                                            bottom = if (item.showAvatar) 4.dp else 1.dp
                                        )""")
patch(listing, "    onRequestMessageReply: (cmId: Long) -> Unit = {}\n) {",
"    onRequestMessageReply: (cmId: Long) -> Unit = {},\n    onReactionSelected: (cmId: Long, reactionId: Int) -> Unit = { _, _ -> },\n    onReactionDetailsRequested: (cmId: Long, reactionId: Int) -> Unit = { _, _ -> }\n) {")
patch(listing, "                                message = item,\n                                onClick = { attachment ->",
"""                                message = item,
                                onReactionSelected = { reactionId -> onReactionSelected(item.cmId, reactionId) },
                                onReactionDetailsRequested = { reactionId -> onReactionDetailsRequested(item.cmId, reactionId) },
                                onClick = { attachment ->""")
patch(listing, "                                message = item,\n                                onClick = { attachment ->",
"""                                message = item,
                                onReactionSelected = { reactionId -> onReactionSelected(item.cmId, reactionId) },
                                onReactionDetailsRequested = { reactionId -> onReactionDetailsRequested(item.cmId, reactionId) },
                                onClick = { attachment ->""")

screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
patch(screen, "    onRequestReplyToMessage: (cmId: Long) -> Unit = {},\n    onKeyboardShown: () -> Unit",
"    onRequestReplyToMessage: (cmId: Long) -> Unit = {},\n    onReactionSelected: (cmId: Long, reactionId: Int) -> Unit = { _, _ -> },\n    onReactionDetailsRequested: (cmId: Long, reactionId: Int) -> Unit = { _, _ -> },\n    onKeyboardShown: () -> Unit")
patch(screen, "                onRequestMessageReply = onRequestReplyToMessage\n",
"                onRequestMessageReply = onRequestReplyToMessage,\n                onReactionSelected = onReactionSelected,\n                onReactionDetailsRequested = onReactionDetailsRequested\n")

route = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
patch(route, "        onRequestReplyToMessage = viewModel::onRequestReplyToMessage,\n",
"        onRequestReplyToMessage = viewModel::onRequestReplyToMessage,\n        onReactionSelected = viewModel::onReactionSelected,\n        onReactionDetailsRequested = viewModel::onReactionDetailsRequested,\n")

print("VK reaction counters, picker, selected-state styling, send/remove operations and refresh wired.")
