#!/usr/bin/env python3
"""Verify the VK sticker picker uses existing favorites and messages.send only."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

checks = {
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt": [
        "store.getFavoriteStickers"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt": [
        "favoriteStickers.values", "groupBy { it.productId }", "selectedStickerPackId",
        "AsyncImage(", "LazyVerticalGrid(", "onStickerSelected(sticker)", "Набор $productId"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt": [
        "onStickerSelected(sticker: VkStickerDomain)", "stickerId = sticker.id"
    ],
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt": [
        'stickerId?.let { this["sticker_id"] = it.toString() }'
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt": [
        "firstAttachment is VkStickerDomain", "Color.Transparent"
    ],
}

errors = []
for relative, markers in checks.items():
    path = root / relative
    if not path.is_file():
        errors.append(f"Missing generated file: {relative}")
        continue
    source = path.read_text(encoding="utf-8")
    for marker in markers:
        if marker not in source:
            errors.append(f"{relative}: missing marker {marker!r}")

service = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt"
if service.is_file():
    source = service.read_text(encoding="utf-8")
    if "store.getProducts" in source or "getPurchasedStickerPacks" in source:
        errors.append("Unexpected sticker-pack VK API method found; this task must reuse existing data only.")

if errors:
    raise SystemExit("\n".join(errors))

print("VK sticker picker verified: existing favorite data grouped by product_id, native sticker_id send, no new VK API method.")
