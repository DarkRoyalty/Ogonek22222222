#!/usr/bin/env python3
"""Verify compact Friends, resilient sticker-pack parsing and unclipped conversation filters."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing generated source: {relative}")
    return path.read_text(encoding="utf-8")


friends = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt")
for token in (
    'text = "Друзья"',
    'Text("Обновить рекомендации")',
    '"Заявки в друзья"',
    'take(if (showAllFriendRequests) friendRequestRows.size else 2)',
    '"Показать все"',
    'title = "Мои друзья · " + filteredFriends.size.toString()',
    'OutlinedTextFieldDefaults.colors(',
    'horizontalScroll(rememberScrollState())',
    'title = "Возможные друзья"',
):
    if token not in friends:
        raise SystemExit(f"Compact Friends UI missing: {token}")
for forbidden in ('"ТВОЁ ОКРУЖЕНИЕ"', '"Твои люди"', '"Добавить друга"', 'Text("Найти")', 'Text("QR")'):
    if forbidden in friends:
        raise SystemExit(f"Decorative or removed Friends UI remains: {forbidden}")
if 'if (friendRequestsLoading || friendRequestRows.isNotEmpty() || friendRequestsError != null)' not in friends:
    raise SystemExit("Empty friend-request block is not hidden.")
if 'key = UiFriend::userId' not in friends:
    raise SystemExit("Friends LazyColumn stable keys were lost.")

friend_item = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt")
for token in ('heightIn(min = 64.dp)', 'Box(modifier = Modifier.size(48.dp))', 'onProfileClicked(friend)'):
    if token not in friend_item:
        raise SystemExit(f"Friend row/profile routing requirement missing: {token}")

model = read("core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkStickerPackPreviewData.kt")
for token in (
    'val can_purchase: Boolean? = false',
    'val description: String? = null',
    'val author: String? = null',
    'val icon: Icon? = null',
    'val price: Price? = null',
    'val id: Long = 0L',
    'val title: String = ""',
    'val url: String = ""',
):
    if token not in model:
        raise SystemExit(f"StickerPackPreviewData is not tolerant of missing fields: {token}")

convos = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt")
for token in (
    '.heightIn(min = 56.dp)',
    '.heightIn(min = 48.dp)',
    '.horizontalScroll(rememberScrollState())',
    '"people" to "Личные"',
    'focusedTextColor = Color(0xFFF9F2FC)',
    'unfocusedTextColor = Color(0xFFF9F2FC)',
    'text = "Поиск по диалогам"',
):
    if token not in convos:
        raise SystemExit(f"Conversation search/filter clipping fix missing: {token}")
if '.height(48.dp)' in convos or '.clip(RoundedCornerShape(999.dp))' in convos:
    raise SystemExit("Conversation search still has the clipping modifier/height.")

print("Friends layout, friend profile route, VK sticker-pack parsing and conversation search/filter layout verified.")
