#!/usr/bin/env python3
"""Verify that the Yagodka NEXT Message Engine is present in the prepared source."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
source = path.read_text(encoding="utf-8")

required = {
    "local conversation search": "var searchQuery by remember",
    "derived filtered conversations": "val filteredConvos = remember",
    # Standard filters exclude locally archived conversations.
    "unread filter": '"unread" -> localMeta?.locallyArchived != true && convo.isUnread',
    "pinned filter": '"pinned" -> localMeta?.locallyArchived != true && convo.isPinned',
    "people filter": '"people" -> localMeta?.locallyArchived != true && convo.peerType.isUser()',
    "community filter": '"groups" -> localMeta?.locallyArchived != true && convo.peerType.isGroup()',
    "chat filter": '"chats" -> localMeta?.locallyArchived != true && convo.peerType.isChat()',
    "filtered list binding": "convos = filteredConvos,",
    "empty filtered state": "if (filteredConvos.isEmpty()) {",
}
missing = [label for label, anchor in required.items() if anchor not in source]
if missing:
    raise RuntimeError("Message Engine verification failed; missing: " + ", ".join(missing))

print("Yagodka NEXT Message Engine verified: local search and all six conversation filters are integrated.")
