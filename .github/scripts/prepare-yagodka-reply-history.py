#!/usr/bin/env python3
"""Load older VK message pages when a reply target is outside the current history."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one anchor, found {count}: {old[:120]!r}")
    source = source.replace(old, new, 1)

replace_once(
    """    val listState = rememberLazyListState()
    val hazeState = remember { HazeState(true) }

    val currentOnMessageClicked by rememberUpdatedState(onMessageClicked)
""",
    """    val listState = rememberLazyListState()
    val hazeState = remember { HazeState(true) }

    var pendingReplyCmId by remember { mutableStateOf<Long?>(null) }
    var lastRequestedReplyHistorySize by remember { mutableStateOf(-1) }
    var replyHistoryPagesRequested by remember { mutableStateOf(0) }

    val currentOnMessageClicked by rememberUpdatedState(onMessageClicked)
"""
)

replace_once(
    """    LaunchedEffect(paginationConditionMet) {
        if (paginationConditionMet && !screenState.isPaginating) {
            onPaginationConditionsMet()
        }
    }

    val topBarContainerColorAlpha by animateFloatAsState(
""",
    """    LaunchedEffect(paginationConditionMet) {
        if (paginationConditionMet && !screenState.isPaginating) {
            onPaginationConditionsMet()
        }
    }

    LaunchedEffect(
        pendingReplyCmId,
        uiMessages,
        messages,
        screenState.isLoading,
        screenState.isPaginating,
        screenState.isPaginationExhausted,
        canPaginate,
        baseError
    ) {
        val targetCmId = pendingReplyCmId ?: return@LaunchedEffect
        val targetIndex = uiMessages.values.indexOfMessageByCmId(targetCmId)

        when {
            targetIndex != null -> {
                pendingReplyCmId = null
                coroutineScope.launch {
                    listState.animateScrollToItem(index = targetIndex)
                }
            }

            baseError != null ||
                screenState.isPaginationExhausted ||
                (!screenState.isLoading && !screenState.isPaginating && !canPaginate) ||
                replyHistoryPagesRequested >= 20 -> {
                pendingReplyCmId = null
            }

            !screenState.isLoading &&
                !screenState.isPaginating &&
                canPaginate &&
                messages.values.size != lastRequestedReplyHistorySize -> {
                lastRequestedReplyHistorySize = messages.values.size
                replyHistoryPagesRequested += 1
                onPaginationConditionsMet()
            }
        }
    }

    val topBarContainerColorAlpha by animateFloatAsState(
"""
)

replace_once(
    """                onRequestScrollToCmId = { cmId ->
                    val index = uiMessages.values.indexOfMessageByCmId(cmId)
                    if (index == null) { // сообщения нет в списке
                        // pizdets
                    } else {
                        coroutineScope.launch {
                            listState.animateScrollToItem(index = index)
                        }
                    }
                },
""",
    """                onRequestScrollToCmId = { cmId ->
                    val index = uiMessages.values.indexOfMessageByCmId(cmId)
                    if (index == null) {
                        pendingReplyCmId = cmId
                        lastRequestedReplyHistorySize = -1
                        replyHistoryPagesRequested = 0
                    } else {
                        pendingReplyCmId = null
                        coroutineScope.launch {
                            listState.animateScrollToItem(index = index)
                        }
                    }
                },
"""
)

path.write_text(source, encoding="utf-8")
print("Reply navigation now loads older VK history pages until the target is found, pagination ends, an error occurs, or 20 pages have been requested.")
