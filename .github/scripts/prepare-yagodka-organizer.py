#!/usr/bin/env python3
"""Add the local conversation organizer to the Yagodka Systems Hub."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
source = path.read_text(encoding="utf-8")

def rep(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"YagodkaSystemsScreen.kt: expected one anchor, found {count}: {old[:100]!r}")
    source = source.replace(old, new, 1)

rep(
    "import androidx.compose.material3.OutlinedButton\n",
    "import androidx.compose.material3.OutlinedButton\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Checkbox\n"
)
rep(
    "import dev.meloda.fast.yagodka.data.BackupValidation\n",
    "import dev.meloda.fast.yagodka.data.BackupValidation\nimport dev.meloda.fast.yagodka.data.ConversationMetadata\n"
)
rep(
    '    var cacheBytes by remember { mutableStateOf(privacyCenter.cacheSizeBytes(context)) }\n',
    '''    var cacheBytes by remember { mutableStateOf(privacyCenter.cacheSizeBytes(context)) }
    var peerIdInput by remember { mutableStateOf("") }
    var aliasInput by remember { mutableStateOf("") }
    var categoryInput by remember { mutableStateOf("") }
    var labelsInput by remember { mutableStateOf("") }
    var conversationItems by remember { mutableStateOf(conversationStore.getAll()) }
    var showArchived by remember { mutableStateOf(false) }
'''
)
anchor = '''        item {
            HubCard("Приватность и память",'''
organizer = '''        item {
            HubCard("Органайзер бесед", "Личные категории, метки и псевдонимы. Все изменения хранятся только на устройстве.") {
                OutlinedTextField(
                    value = peerIdInput,
                    onValueChange = { peerIdInput = it.filter(Char::isDigit).take(14) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("VK peer ID") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = aliasInput,
                    onValueChange = { aliasInput = it.take(80) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Псевдоним беседы") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = categoryInput,
                    onValueChange = { categoryInput = it.take(64) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Категория") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = labelsInput,
                    onValueChange = { labelsInput = it.take(240) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Метки через запятую") },
                    singleLine = true
                )
                Button(onClick = {
                    val peerId = peerIdInput.toLongOrNull()
                    if (peerId == null || peerId <= 0L) {
                        status = "Укажи корректный положительный peer ID."
                    } else {
                        val existing = conversationStore.get(peerId)
                        conversationStore.upsert(
                            ConversationMetadata(
                                peerId = peerId,
                                category = categoryInput.trim().ifBlank { null },
                                labels = labelsInput.split(",").map(String::trim).filter(String::isNotBlank).distinct(),
                                locallyArchived = existing?.locallyArchived ?: false,
                                alias = aliasInput.trim().ifBlank { null }
                            )
                        )
                        conversationItems = conversationStore.getAll()
                        peerIdInput = ""
                        aliasInput = ""
                        categoryInput = ""
                        labelsInput = ""
                        status = "Локальная карточка беседы сохранена."
                    }
                }) { Text("Сохранить беседу") }
                OutlinedButton(onClick = { showArchived = !showArchived }) {
                    Text(if (showArchived) "Показать все беседы" else "Показать архив")
                }
                val visibleItems = conversationItems.filter { it.locallyArchived == showArchived }
                if (visibleItems.isEmpty()) {
                    Text(if (showArchived) "В архиве пока пусто." else "Добавь peer ID, чтобы создать локальную карточку.")
                } else {
                    visibleItems.forEach { entry ->
                        Column(modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp)) {
                            Text(entry.alias?.takeIf(String::isNotBlank) ?: "Беседа ${entry.peerId}", fontWeight = FontWeight.SemiBold)
                            Text(
                                listOfNotNull(entry.category, entry.labels.takeIf { it.isNotEmpty() }?.joinToString(" · "))
                                    .joinToString("  •  ").ifBlank { "Без категории и меток" },
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                                Checkbox(
                                    checked = entry.locallyArchived,
                                    onCheckedChange = { archived ->
                                        conversationStore.upsert(entry.copy(locallyArchived = archived))
                                        conversationItems = conversationStore.getAll()
                                        status = if (archived) "Беседа перемещена в локальный архив." else "Беседа возвращена из локального архива."
                                    }
                                )
                                Text(if (entry.locallyArchived) "В локальном архиве" else "Архивировать локально")
                            }
                        }
                    }
                }
            }
        }
        item {
            HubCard("Приватность и память",'''
rep(anchor, organizer)
path.write_text(source, encoding="utf-8")
print("Yagodka local conversation organizer installed.")


# Connect local aliases, labels and archive state to the real VK conversation list.
metadata_file = root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/YagodkaLocalConvoMetadata.kt"
metadata_file.write_text(r'''package dev.meloda.fast.convos.presentation

import android.content.Context
import org.json.JSONArray

internal data class YagodkaLocalConvoMetadata(
    val alias: String?,
    val category: String?,
    val labels: List<String>,
    val locallyArchived: Boolean
)

internal fun loadYagodkaLocalConvoMetadata(context: Context, peerId: Long): YagodkaLocalConvoMetadata? {
    val raw = context.getSharedPreferences(
        "yagodka_local_conversations",
        Context.MODE_PRIVATE
    ).getString("conversation_metadata_v1", null) ?: return null
    return runCatching {
        val rows = JSONArray(raw)
        (0 until rows.length())
            .mapNotNull { rows.optJSONObject(it) }
            .firstOrNull { it.optLong("peerId", -1L) == peerId }
            ?.let { row ->
                val labelsJson = row.optJSONArray("labels") ?: JSONArray()
                YagodkaLocalConvoMetadata(
                    alias = row.optString("alias").takeIf { it.isNotBlank() && it != "null" },
                    category = row.optString("category").takeIf { it.isNotBlank() && it != "null" },
                    labels = (0 until labelsJson.length()).mapNotNull { labelsJson.optString(it).takeIf(String::isNotBlank) },
                    locallyArchived = row.optBoolean("locallyArchived", false)
                )
            }
    }.getOrNull()
}

internal fun isYagodkaLocallyArchived(context: Context, peerId: Long): Boolean =
    loadYagodkaLocalConvoMetadata(context, peerId)?.locallyArchived == true
''', encoding="utf-8")

def patch_feature(relative: str, old: str, new: str) -> None:
    target = root / relative
    content = target.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:100]!r}")
    target.write_text(content.replace(old, new, 1), encoding="utf-8")

convos_screen = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
patch_feature(
    convos_screen,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\nimport androidx.compose.ui.platform.LocalContext\n"
)
patch_feature(
    convos_screen,
    "    val currentTheme = LocalThemeConfig.current\n",
    "    val currentTheme = LocalThemeConfig.current\n    val localContext = LocalContext.current\n"
)
patch_feature(
    convos_screen,
    "    val filteredConvos = remember(screenState.convos, searchQuery, selectedFilter) {\n",
    "    val filteredConvos = remember(screenState.convos, searchQuery, selectedFilter, localContext) {\n"
)
patch_feature(
    convos_screen,
    '''                    val matchesSearch = searchQuery.isBlank() ||
                        convo.title.contains(searchQuery, ignoreCase = true) ||
                        convo.message.text.contains(searchQuery, ignoreCase = true)
                    val matchesFilter = when (selectedFilter) {
                        "unread" -> convo.isUnread
                        "pinned" -> convo.isPinned
                        "people" -> convo.peerType.isUser()
                        "groups" -> convo.peerType.isGroup()
                        "chats" -> convo.peerType.isChat()
                        else -> true
                    }
''',
    '''                    val localMeta = loadYagodkaLocalConvoMetadata(localContext, convo.id)
                    val localSearchText = listOfNotNull(
                        localMeta?.alias,
                        localMeta?.category,
                        localMeta?.labels?.joinToString(" ")
                    ).joinToString(" ")
                    val matchesSearch = searchQuery.isBlank() ||
                        convo.title.contains(searchQuery, ignoreCase = true) ||
                        convo.message.text.contains(searchQuery, ignoreCase = true) ||
                        localSearchText.contains(searchQuery, ignoreCase = true)
                    val matchesFilter = when (selectedFilter) {
                        "local_archive" -> localMeta?.locallyArchived == true
                        "unread" -> localMeta?.locallyArchived != true && convo.isUnread
                        "pinned" -> localMeta?.locallyArchived != true && convo.isPinned
                        "people" -> localMeta?.locallyArchived != true && convo.peerType.isUser()
                        "groups" -> localMeta?.locallyArchived != true && convo.peerType.isGroup()
                        "chats" -> localMeta?.locallyArchived != true && convo.peerType.isChat()
                        else -> localMeta?.locallyArchived != true
                    }
''')
patch_feature(
    convos_screen,
    '''                        "chats" to "Беседы"
''',
    '''                        "chats" to "Беседы",
                        "local_archive" to "Локальный архив"
''')
patch_feature(
    convos_screen,
    "text = \"Поиск по диалогам и сообщениям\",",
    "text = \"Поиск по диалогам, меткам и сообщениям\","
)

convo_item = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
patch_feature(
    convo_item,
    "import androidx.compose.ui.platform.LocalHapticFeedback\n",
    "import androidx.compose.ui.platform.LocalHapticFeedback\nimport androidx.compose.ui.platform.LocalContext\n"
)
patch_feature(
    convo_item,
    "    val hapticFeedback = LocalHapticFeedback.current\n",
    "    val hapticFeedback = LocalHapticFeedback.current\n    val localContext = LocalContext.current\n    val localMeta = remember(convo.id) { loadYagodkaLocalConvoMetadata(localContext, convo.id) }\n"
)
patch_feature(
    convo_item,
    '''                    Text(
                        text = convo.title,
                        minLines = 1,
                        maxLines = maxLines,
                        style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp),
                    )
''',
    '''                    Text(
                        text = localMeta?.alias?.takeIf { it.isNotBlank() } ?: convo.title,
                        minLines = 1,
                        maxLines = maxLines,
                        style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp),
                    )
                    if (localMeta != null && (localMeta.category != null || localMeta.labels.isNotEmpty() || localMeta.locallyArchived)) {
                        Text(
                            text = listOfNotNull(
                                localMeta.category,
                                localMeta.labels.takeIf { it.isNotEmpty() }?.joinToString(" · "),
                                if (localMeta.locallyArchived) "Локальный архив" else null
                            ).joinToString("  •  "),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
''')
print("Yagodka local conversation metadata is now connected to real VK conversation search, labels, aliases and local archive.")
