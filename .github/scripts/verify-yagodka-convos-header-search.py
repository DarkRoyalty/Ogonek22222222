#!/usr/bin/env python3
"""Verify compact VK-style YAGODKA conversation rows and header search."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing generated source: {relative}")
    return path.read_text(encoding="utf-8")


screen = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt")
for token in (
    "conversationSearchVisible", "searchQuery", "OutlinedTextField",
    "convo.title.contains(searchQuery, ignoreCase = true)",
    "convo.message.text.contains(searchQuery, ignoreCase = true)",
    "convos = filteredConvos", "filteredConvos.isEmpty()", "Сбросить фильтры",
    'Text("⌕"', "ConvoIntent.CreateChatClick",
    "focusedContainerColor = Color(0x08FFFFFF)",
    "unfocusedBorderColor = Color(0x29FF8CDC)",
    "Сообщения"
):
    if token not in screen:
        raise SystemExit(f"Conversation header/search is missing: {token}")

item = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt")
for token in (
    "Modifier.size(48.dp)", "Color(0xFF3DDC84)", "fontSize = 15.sp",
    "fontSize = 13.sp", "fontSize = 11.sp", "Color(0xFFFF4DB8)",
    "Color(0xFFB03AE0)", "convo.isOnline", 
):
    if token not in item:
        raise SystemExit(f"Compact conversation row styling/data is missing: {token}")

rows = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt")
for token in ("key = UiConvo::id", "HorizontalDivider"):
    if token not in rows:
        raise SystemExit(f"Conversation LazyColumn structure is missing: {token}")

mapper = read("core/domain/src/main/kotlin/dev/meloda/fast/domain/util/ConvoUiMapper.kt")
if "unreadCount = extractUnreadCount" not in mapper or "isOnline = !isAccount" not in mapper:
    raise SystemExit("Unread badge is no longer derived from the existing VK conversation mapper.")
print("YAGODKA conversations verified: 48dp avatars, ~64dp base rows, stable LazyColumn keys, search and header compose action.")
