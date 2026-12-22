#!/usr/bin/env python3
"""Build sticker-pack groups from the existing favorite-sticker response only.

No store.getProducts or other VK endpoint is introduced. product_id is already
part of VkStickerData and the existing store.getFavoriteStickers response.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
screen = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
source = screen.read_text(encoding="utf-8")
if "import androidx.compose.foundation.layout.size\n" not in source:
    anchor = "import androidx.compose.foundation.layout.padding\n"
    if source.count(anchor) != 1:
        raise RuntimeError("sticker pack size import anchor missing")
    source = source.replace(anchor, anchor + "import androidx.compose.foundation.layout.size\n", 1)


def patch(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count == 0 and new in source:
        return
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    source = source.replace(old, new, 1)


patch(
    '    var selectedEmojiCategory by remember { mutableStateOf("Недавние") }\n',
    '    var selectedEmojiCategory by remember { mutableStateOf("Недавние") }\n'
    '    var selectedStickerPackId by remember { mutableStateOf<Long?>(null) }\n',
    "selected sticker pack state"
)

patch(
    """                        } else if (favoriteStickers.values.isEmpty()) {
                            Text(
                                text = "В избранном VK пока нет стикеров. Добавьте наборы в избранное в своём аккаунте VK.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(vertical = 24.dp)
                            )
                        } else {
                            LazyVerticalGrid(
""",
    """                        } else if (favoriteStickers.values.isEmpty()) {
                            Text(
                                text = "В избранном VK пока нет стикеров. Добавьте наборы в избранное в своём аккаунте VK.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(vertical = 24.dp)
                            )
                        } else {
                            val stickerPacksByProduct = favoriteStickers.values
                                .filter { it.productId > 0L }
                                .groupBy { it.productId }
                            val selectedStickerList = selectedStickerPackId
                                ?.let { stickerPacksByProduct[it] }
                                ?: favoriteStickers.values

                            if (stickerPacksByProduct.isNotEmpty()) {
                                androidx.compose.foundation.layout.Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .horizontalScroll(rememberScrollState()),
                                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                                ) {
                                    TextButton(onClick = { selectedStickerPackId = null }) {
                                        Text(
                                            "Избранное",
                                            color = if (selectedStickerPackId == null)
                                                MaterialTheme.colorScheme.primary
                                            else MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                    stickerPacksByProduct.entries.sortedBy { it.key }.forEach { (productId, packStickers) ->
                                        TextButton(onClick = { selectedStickerPackId = productId }) {
                                            androidx.compose.foundation.layout.Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                                AsyncImage(
                                                    model = packStickers.firstOrNull()?.getUrl(width = 64),
                                                    contentDescription = "Набор стикеров $productId",
                                                    contentScale = ContentScale.Fit,
                                                    modifier = Modifier.size(42.dp)
                                                )
                                                Text(
                                                    "Набор $productId",
                                                    color = if (selectedStickerPackId == productId)
                                                        MaterialTheme.colorScheme.primary
                                                    else MaterialTheme.colorScheme.onSurfaceVariant,
                                                    style = MaterialTheme.typography.labelSmall,
                                                    maxLines = 1
                                                )
                                            }
                                        }
                                    }
                                }
                            }

                            LazyVerticalGrid(
""",
    "render sticker packs from existing favorite data"
)

patch(
    "                                items(favoriteStickers.values, key = { it.id }) { sticker ->\n",
    "                                items(selectedStickerList, key = { it.id }) { sticker ->\n",
    "filter sticker grid by selected existing pack"
)

screen.write_text(source, encoding="utf-8")
print("Sticker picker uses only existing favorite stickers, grouped by their existing product_id; no new VK API method added.")
