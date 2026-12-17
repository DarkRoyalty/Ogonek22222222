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
                            Text(entry.alias?.takeIf(String::isNotBlank) ?: "Беседа \${entry.peerId}", fontWeight = FontWeight.SemiBold)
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
