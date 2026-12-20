#!/usr/bin/env python3
"""Finish the in-chat VK smiley/sticker picker UI without running Android builds."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: {label}: expected one anchor, found {count}: {old[:140]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"

patch(
    screen,
    "import androidx.compose.foundation.layout.Box\n",
    """import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
""",
    "emoji picker layout imports"
)
patch(
    screen,
    "import androidx.compose.foundation.lazy.grid.items\n",
    """import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.rememberScrollState
""",
    "emoji picker scroll import"
)
patch(
    screen,
    "import androidx.compose.material3.Text\n",
    """import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
""",
    "emoji picker button import"
)
patch(
    screen,
    "import androidx.compose.ui.text.input.TextFieldValue\n",
    """import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.TextRange
""",
    "emoji picker text selection import"
)
patch(
    screen,
    "    var showStickerPicker by remember { mutableStateOf(false) }\n",
    """    var showStickerPicker by remember { mutableStateOf(false) }
    var stickerPickerTab by remember { mutableStateOf(0) }
    var selectedEmojiCategory by remember { mutableStateOf("Недавние") }
    var recentEmojis by remember { mutableStateOf(emptyList<String>()) }
    val emojiCategories = listOf(
        "Недавние" to recentEmojis,
        "Эмоции" to listOf("😀","😃","😄","😁","😆","😅","😂","🤣","🥲","🥹","☺️","😊","😇","🙂","🙃","😉","😍","🥰","😘","😗","😙","😚","😋","😛","😜","🤪","😝","🤑","🤗","🤭","🫢","🫣","🤫","🤔","🫡","🤐","🤨","😐","😑","😶","🫥","😏","😒","🙄","😬","😮‍💨","🤥","😌","😔","😪","🤤","😴","😷","🤒","🤕","🤢","🤮","🤧","🥵","🥶","🥴","😵","🤯","🥳","🥸","😎","🤓","🧐","😕","🫤","😟","🙁","☹️","😮","😯","😲","😳","🥺","😦","😧","😨","😰","😥","😢","😭","😱","😖","😣","😞","😓","😩","😫","🥱","😤","😡","😠","🤬","😈","👿","💀","☠️","💩","🤡","👻","👽","👾","🤖"),
        "Жесты" to listOf("👋","🤚","🖐️","✋","🖖","🫱","🫲","🫳","🫴","👌","🤌","🤏","✌️","🤞","🫰","🤟","🤘","🤙","👈","👉","👆","👇","☝️","🫵","👍","👎","✊","👊","🤛","🤜","👏","🙌","👐","🤲","🤝","🙏","✍️","💅","🤳","💪","🦾","🖕"),
        "Сердца" to listOf("❤️","🩷","🧡","💛","💚","💙","🩵","💜","🤎","🖤","🩶","🤍","💔","❤️‍🔥","❤️‍🩹","💕","💞","💓","💗","💖","💘","💝","💟","❣️","💌"),
        "Еда" to listOf("🍏","🍎","🍐","🍊","🍋","🍌","🍉","🍇","🍓","🫐","🍈","🍒","🍑","🥭","🍍","🥥","🥝","🍅","🍆","🥑","🥦","🥬","🥒","🌶️","🫑","🌽","🥕","🫒","🧄","🧅","🥔","🍠","🥐","🥯","🍞","🥖","🥨","🧀","🥚","🍳","🧈","🥞","🧇","🥓","🥩","🍗","🍖","🌭","🍔","🍟","🍕","🫓","🥪","🥙","🧆","🌮","🌯","🫔","🥗","🥘","🫕","🍝","🍜","🍲","🍛","🍣","🍱","🥟","🦪","🍤","🍙","🍚","🍘","🍥","🥠","🥮","🍢","🍡","🍧","🍨","🍦","🥧","🧁","🍰","🎂","🍮","🍭","🍬","🍫","🍿","🍩","🍪","🌰","🥜","🍯"),
        "Животные" to listOf("🐶","🐱","🐭","🐹","🐰","🦊","🐻","🐼","🐻‍❄️","🐨","🐯","🦁","🐮","🐷","🐸","🐵","🙈","🙉","🙊","🐒","🐔","🐧","🐦","🐤","🦆","🦅","🦉","🦇","🐺","🐗","🐴","🦄","🐝","🪱","🐛","🦋","🐌","🐞","🐜","🪰","🪲","🪳","🦟","🦗","🕷️","🦂","🐢","🐍","🦎","🦖","🦕","🐙","🦑","🦐","🦞","🦀","🐡","🐠","🐟","🐬","🐳","🐋","🦈","🦭","🐊","🐅","🐆","🦓","🦍","🦧","🦣","🐘","🦛","🦏","🐪","🐫","🦒","🦘","🦬","🐃","🐂","🐄","🐎","🐖","🐏","🐑","🦙","🐐","🦌","🐕","🐩","🦮","🐕‍🦺","🐈","🐈‍⬛","🪽","🪶","🐓","🦃","🦤","🦚","🦜","🦢","🪿","🦩","🕊️","🐇","🦝","🦨","🦡","🦫","🦦","🦥","🐁","🐀","🐿️","🦔"),
        "Символы" to listOf("🔥","✨","⭐","🌟","💫","⚡","☀️","🌈","☁️","❄️","☃️","🌙","🌸","🌹","🌷","🌻","🍀","🌿","💐","🎉","🎊","🎁","🎈","🎀","🏆","🥇","💎","👑","💍","🕯️","💡","📌","📍","✅","❌","❗","❓","💯","🔔","🔕","🎵","🎶","❤️")
    )
""",
    "emoji picker state and categories"
)

patch(
    screen,
    """                        Text(
                            text = "Стикеры VK",
                            style = MaterialTheme.typography.titleLarge,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        Text(
                            text = "Избранное",
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(top = 8.dp, bottom = 12.dp)
                        )
                        if (favoriteStickers.values.isEmpty()) {
""",
    """                        Text(
                            text = "Смайлы и стикеры",
                            style = MaterialTheme.typography.titleLarge,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        androidx.compose.foundation.layout.Row(
                            modifier = Modifier.fillMaxWidth().padding(top = 8.dp, bottom = 8.dp),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            TextButton(onClick = { stickerPickerTab = 0 }) {
                                Text(
                                    "Смайлы",
                                    color = if (stickerPickerTab == 0) MaterialTheme.colorScheme.primary
                                    else MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            TextButton(onClick = { stickerPickerTab = 1 }) {
                                Text(
                                    "Стикеры VK",
                                    color = if (stickerPickerTab == 1) MaterialTheme.colorScheme.primary
                                    else MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                        if (stickerPickerTab == 0) {
                            androidx.compose.foundation.layout.Row(
                                modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                                horizontalArrangement = Arrangement.spacedBy(2.dp)
                            ) {
                                emojiCategories.forEach { (category, _) ->
                                    TextButton(onClick = { selectedEmojiCategory = category }) {
                                        Text(
                                            category,
                                            color = if (selectedEmojiCategory == category)
                                                MaterialTheme.colorScheme.primary
                                            else MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                            }
                            val selectedEmojis = emojiCategories.firstOrNull {
                                it.first == selectedEmojiCategory
                            }?.second.orEmpty()
                            if (selectedEmojis.isEmpty()) {
                                Text(
                                    "Недавно использованные смайлы появятся здесь.",
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.padding(vertical = 24.dp)
                                )
                            } else {
                                LazyVerticalGrid(
                                    columns = GridCells.Fixed(8),
                                    modifier = Modifier.fillMaxWidth().heightIn(max = 360.dp),
                                    verticalArrangement = Arrangement.spacedBy(2.dp),
                                    horizontalArrangement = Arrangement.spacedBy(2.dp)
                                ) {
                                    items(selectedEmojis, key = { it }) { emoji ->
                                        TextButton(
                                            onClick = {
                                                val current = screenState.message
                                                val start = current.selection.start.coerceIn(0, current.text.length)
                                                val end = current.selection.end.coerceIn(start, current.text.length)
                                                val updatedText = current.text.replaceRange(start, end, emoji)
                                                onMessageInputChanged(
                                                    TextFieldValue(
                                                        text = updatedText,
                                                        selection = TextRange(start + emoji.length)
                                                    )
                                                )
                                                recentEmojis = (listOf(emoji) + recentEmojis.filterNot { it == emoji }).take(32)
                                                selectedEmojiCategory = "Недавние"
                                            }
                                        ) {
                                            Text(emoji, style = MaterialTheme.typography.headlineSmall)
                                        }
                                    }
                                }
                            }
                        } else if (favoriteStickers.values.isEmpty()) {
""",
    "replace sticker-only picker with emoji/sticker tabs"
)

print("VK in-chat emoji picker installed: categories, recent selection, cursor-aware insertion, and existing native sticker tab.")
