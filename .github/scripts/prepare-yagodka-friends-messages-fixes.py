#!/usr/bin/env python3
"""Compact Friends and harden conversation-list rendering without adding VK API methods."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def ensure_import(path: Path, line: str) -> None:
    source = path.read_text(encoding="utf-8")
    if line not in source:
        package_end = source.find("\n", source.find("package "))
        if package_end < 0:
            raise RuntimeError(f"{path}: package declaration missing")
        source = source[:package_end + 1] + "\n" + line + source[package_end + 1:]
        path.write_text(source, encoding="utf-8")


def matching_brace(source: str, opening: int) -> int:
    depth = 0
    in_string = False
    in_char = False
    escaped = False
    line_comment = False
    block_comment = False
    index = opening
    while index < len(source):
        char = source[index]
        next_char = source[index + 1] if index + 1 < len(source) else ""
        if line_comment:
            if char == "\n":
                line_comment = False
        elif block_comment:
            if char == "*" and next_char == "/":
                block_comment = False
                index += 1
        elif in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif in_char:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == "'":
                in_char = False
        elif char == "/" and next_char == "/":
            line_comment = True
            index += 1
        elif char == "/" and next_char == "*":
            block_comment = True
            index += 1
        elif char == '"':
            in_string = True
        elif char == "'":
            in_char = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    raise RuntimeError("Unbalanced Kotlin braces while rewriting FriendsList.kt")


def find_item(source: str, marker: str):
    marker_at = source.find(marker)
    if marker_at < 0:
        return None
    item_start = source.rfind("        item {", 0, marker_at)
    if item_start < 0 or item_start < source.rfind("        LazyColumn(", 0, marker_at):
        raise RuntimeError(f"Could not locate LazyColumn item containing {marker!r}")
    brace = source.find("{", item_start)
    return item_start, matching_brace(source, brace) + 1


def remove_item(source: str, marker: str, required: bool = True) -> str:
    bounds = find_item(source, marker)
    if bounds is None:
        if required:
            raise RuntimeError(f"Expected FriendsList item containing {marker!r}")
        return source
    start, end = bounds
    return source[:start] + source[end:]


# --- Friends: remove duplicate hero blocks and keep the live VK list near the top. ---
friends_path = root / "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends = friends_path.read_text(encoding="utf-8")

for line in (
    "import androidx.compose.foundation.horizontalScroll\n",
    "import androidx.compose.foundation.rememberScrollState\n",
    "import androidx.compose.foundation.layout.heightIn\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.material3.OutlinedTextFieldDefaults\n",
    "import androidx.compose.material3.HorizontalDivider\n",
):
    ensure_import(friends_path, line)

# Reload after import insertion so the transformed in-memory source does not
# overwrite the imports that ensure_import just added to disk.
friends = friends_path.read_text(encoding="utf-8")

# Replace the oversized "ТВОЁ ОКРУЖЕНИЕ" block with a single compact heading.
header = find_item(friends, '"ТВОЁ ОКРУЖЕНИЕ"')
if header is None:
    raise RuntimeError("Friends screen hero heading was not found")
start, end = header
compact_header = """        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            Row(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Друзья",
                    style = MaterialTheme.typography.titleLarge,
                    color = MaterialTheme.colorScheme.onBackground,
                    fontWeight = FontWeight.Bold
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "$onlineCount онлайн",
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }"""
friends = friends[:start] + compact_header + friends[end:]

# The second YAGODKA hero duplicates the Friends title; remove it.
friends = remove_item(friends, '"Твои люди"', required=False)

# Remove a decorative friends-count Surface card if the generated screen contains one.
for match in list(re.finditer(r"(?m)^        item \{", friends))[::-1]:
    block_start = match.start()
    brace = friends.find("{", block_start)
    block_end = matching_brace(friends, brace) + 1
    block = friends[block_start:block_end]
    if "Surface(" in block and re.search(r"друз|friend", block, re.IGNORECASE) and re.search(
        r"allFriends\.size|filteredFriends\.size|uiFriends\.size", block
    ):
        friends = friends[:block_start] + friends[block_end:]
        break

# Compact the existing live search field; keep the existing all/online filters.
old_search = """                OutlinedTextField(
                    value = searchQuery,
                    onValueChange = { searchQuery = it },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true,
                    label = { Text("Поиск друзей") },
                    placeholder = { Text("Имя или фамилия") }
                )"""
new_search = """                OutlinedTextField(
                    value = searchQuery,
                    onValueChange = { searchQuery = it },
                    modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                    singleLine = true,
                    placeholder = {
                        Text(
                            "Поиск друзей",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 1
                        )
                    },
                    shape = RoundedCornerShape(999.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedTextColor = MaterialTheme.colorScheme.onSurface,
                        unfocusedTextColor = MaterialTheme.colorScheme.onSurface,
                        cursorColor = MaterialTheme.colorScheme.primary,
                        focusedBorderColor = MaterialTheme.colorScheme.primary,
                        unfocusedBorderColor = MaterialTheme.colorScheme.primary.copy(alpha = 0.28f),
                        focusedContainerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.14f),
                        unfocusedContainerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.14f)
                    )
                )"""
if friends.count(old_search) != 1:
    raise RuntimeError("Could not uniquely locate the existing Friends search field")
friends = friends.replace(old_search, new_search, 1)

old_chips = """                Row(horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp)) {
                    FilterChip("""
new_chips = """                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(min = 44.dp)
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp)
                ) {
                    FilterChip("""
if friends.count(old_chips) != 1:
    raise RuntimeError("Could not uniquely locate the Friends filter chips")
friends = friends.replace(old_chips, new_chips, 1)

# Remove the separate "important" heading and put one count heading above both real friend groups.
friends = remove_item(friends, '"Важные"', required=False)
friends = remove_item(friends, '"Все друзья"', required=False)
friends = friends.replace(
    "        if (importantFriends.isNotEmpty()) {\n",
    """        item {
            YagodkaSectionHeader(
                title = "Мои друзья · " + filteredFriends.size.toString(),
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp)
            )
        }

        if (importantFriends.isNotEmpty()) {
""",
    1
)

# Replace the old search/QR/add-friend/recommendations card with one pill action and compact requests.
add_friend = find_item(friends, '"Добавить друга"')
if add_friend is None:
    raise RuntimeError("Could not locate the old Add friend card")
start, end = add_friend
if "friendRequestRows" not in friends:
    raise RuntimeError("Existing friend-request handler state is missing; do not invent a replacement API.")
if "var showAllFriendRequests" not in friends:
    anchor = '    var friendRequestBusyIds by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<Set<Long>>(emptySet()) }\n'
    if friends.count(anchor) != 1:
        raise RuntimeError("Cannot add compact friend-request expansion state")
    friends = friends.replace(
        anchor,
        anchor + '    var showAllFriendRequests by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf(false) }\n',
        1
    )
    add_friend = find_item(friends, '"Добавить друга"')
    start, end = add_friend

compact_requests_item = """        item {
            Column(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                OutlinedButton(
                    onClick = loadFriendSuggestions,
                    enabled = !peopleLoading,
                    modifier = Modifier.fillMaxWidth().heightIn(min = 40.dp, max = 44.dp),
                    shape = RoundedCornerShape(999.dp)
                ) {
                    Text("Обновить рекомендации")
                }

                LaunchedEffect(friendRequestTab) {
                    loadFriendRequests()
                }

                if (friendRequestsLoading || friendRequestRows.isNotEmpty() || friendRequestsError != null) {
                    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text(
                            "Заявки в друзья",
                            style = MaterialTheme.typography.titleSmall,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            TextButton(onClick = {
                                if (friendRequestTab != "incoming") {
                                    friendRequestTab = "incoming"
                                    friendRequestRows = emptyList()
                                    showAllFriendRequests = false
                                }
                            }) {
                                Text(if (friendRequestTab == "incoming") "• Входящие" else "Входящие")
                            }
                            TextButton(onClick = {
                                if (friendRequestTab != "outgoing") {
                                    friendRequestTab = "outgoing"
                                    friendRequestRows = emptyList()
                                    showAllFriendRequests = false
                                }
                            }) {
                                Text(if (friendRequestTab == "outgoing") "• Исходящие" else "Исходящие")
                            }
                        }
                        if (friendRequestsLoading) {
                            androidx.compose.material3.LinearProgressIndicator(
                                modifier = Modifier.fillMaxWidth()
                            )
                        }
                        friendRequestsError?.let {
                            Text(it, color = MaterialTheme.colorScheme.error)
                            TextButton(onClick = loadFriendRequests) { Text("Повторить") }
                        }
                        friendRequestRows
                            .take(if (showAllFriendRequests) friendRequestRows.size else 2)
                            .forEach { request ->
                                val id = ((request["user_id"] as? Number) ?: (request["id"] as? Number))
                                    ?.toLong() ?: 0L
                                if (id > 0L) {
                                    val first = request["first_name"] as? String ?: ""
                                    val last = request["last_name"] as? String ?: ""
                                    Row(
                                        modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                                    ) {
                                        AsyncImage(
                                            model = request["photo_100"] as? String,
                                            contentDescription = null,
                                            modifier = Modifier.size(48.dp).clip(CircleShape)
                                        )
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(
                                                listOf(first, last).filter { it.isNotBlank() }
                                                    .joinToString(" ").ifBlank { "Пользователь VK" },
                                                maxLines = 1,
                                                color = MaterialTheme.colorScheme.onSurface
                                            )
                                        }
                                        if (friendRequestTab == "incoming") {
                                            TextButton(
                                                enabled = id !in friendRequestBusyIds,
                                                onClick = { handleFriendRequest(id, true) }
                                            ) { Text("Принять") }
                                            TextButton(
                                                enabled = id !in friendRequestBusyIds,
                                                onClick = { handleFriendRequest(id, false) }
                                            ) { Text("Отклонить") }
                                        } else {
                                            TextButton(
                                                enabled = id !in friendRequestBusyIds,
                                                onClick = { handleFriendRequest(id, false) }
                                            ) { Text("Отменить") }
                                        }
                                    }
                                    HorizontalDivider(
                                        color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.35f)
                                    )
                                }
                            }
                        if (friendRequestRows.size > 2) {
                            TextButton(
                                onClick = { showAllFriendRequests = !showAllFriendRequests },
                                modifier = Modifier.align(Alignment.End)
                            ) {
                                Text(if (showAllFriendRequests) "Свернуть" else "Показать все")
                            }
                        }
                    }
                }
            }
        }"""
friends = friends[:start] + compact_requests_item + friends[end:]

# Recommendations are rendered compactly below the live friend list.
bottom = find_item(friends, "screenState.isPaginating")
if bottom is None:
    raise RuntimeError("Could not locate Friends pagination footer for the recommendations section")
insert_at = bottom[0]
suggestions_item = """        if (peopleSuggestions.isNotEmpty()) {
            item {
                Column(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    YagodkaSectionHeader(
                        title = "Возможные друзья",
                        modifier = Modifier.padding(horizontal = 4.dp)
                    )
                    peopleSuggestions.take(3).forEach { person ->
                        val id = (person["id"] as? Number)?.toLong() ?: 0L
                        if (id > 0L) {
                            Row(
                                modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                AsyncImage(
                                    model = person["photo_100"] as? String,
                                    contentDescription = null,
                                    modifier = Modifier.size(48.dp).clip(CircleShape)
                                )
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(
                                        listOfNotNull(
                                            person["first_name"] as? String,
                                            person["last_name"] as? String
                                        ).joinToString(" "),
                                        maxLines = 1,
                                        color = MaterialTheme.colorScheme.onSurface
                                    )
                                }
                                TextButton(
                                    onClick = { sendFriendRequest(id) },
                                    enabled = id !in requestSentIds
                                ) {
                                    Text(if (id in requestSentIds) "Отправлено" else "Добавить")
                                }
                            }
                        }
                    }
                }
            }
        }

"""
friends = friends[:insert_at] + suggestions_item + friends[insert_at:]
friends_path.write_text(friends, encoding="utf-8")

# --- Messages: tolerate incomplete sticker_pack_preview metadata from VK. ---
sticker_model = root / "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkStickerPackPreviewData.kt"
model_source = sticker_model.read_text(encoding="utf-8")
old_fields = """    val id: Long,
    val title: String,
    val description: String?,
    val author: String?,
    val icon: Icon?,
    val price: Price?,
    val can_purchase: Boolean,
    val url: String
"""
new_fields = """    val id: Long = 0L,
    val title: String = "",
    val description: String? = null,
    val author: String? = null,
    val icon: Icon? = null,
    val price: Price? = null,
    val can_purchase: Boolean? = false,
    val url: String = ""
"""
if model_source.count(old_fields) != 1:
    raise RuntimeError("StickerPackPreviewData fields changed; refusing a blind model rewrite")
model_source = model_source.replace(old_fields, new_fields, 1)
model_source = model_source.replace(
    "    data class Icon(\n        val base_url: String\n    )",
    "    data class Icon(\n        val base_url: String = \"\"\n    )",
    1
)
model_source = model_source.replace(
    "    data class Price(\n        val current: Long,\n        val regular: Long\n    )",
    "    data class Price(\n        val current: Long = 0L,\n        val regular: Long = 0L\n    )",
    1
)
sticker_model.write_text(model_source, encoding="utf-8")

# --- Conversations: stop clipping the search field and give filter chips real height. ---
convos_path = root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
convos = convos_path.read_text(encoding="utf-8")
ensure_import(convos_path, "import androidx.compose.foundation.layout.heightIn\n")
old_height = """                            .padding(horizontal = 16.dp, vertical = 3.dp)
                            .height(48.dp)
                            .clip(RoundedCornerShape(999.dp))
                            .border(1.dp, Color(0x29FF8CDC), RoundedCornerShape(999.dp)),"""
new_height = """                            .padding(horizontal = 16.dp, vertical = 4.dp)
                            .heightIn(min = 56.dp)
                            .border(1.dp, Color(0x29FF8CDC), RoundedCornerShape(999.dp)),"""
if convos.count(old_height) != 1:
    raise RuntimeError("Conversation search field clipping/height anchor missing or ambiguous")
convos = convos.replace(old_height, new_height, 1)
convos = convos.replace(
    'text = "Поиск по диалогам, меткам и сообщениям",',
    'text = "Поиск по диалогам",',
    1
)
convos = convos.replace(
    'text = "Поиск по диалогам и сообщениям",',
    'text = "Поиск по диалогам",',
    1
)
old_chip_row = """                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 2.dp),"""
new_chip_row = """                        .fillMaxWidth()
                        .heightIn(min = 48.dp)
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 4.dp),"""
if convos.count(old_chip_row) != 1:
    raise RuntimeError("Conversation filter-chip row anchor missing or ambiguous")
convos = convos.replace(old_chip_row, new_chip_row, 1)
convos = convos.replace('"people" to "Люди"', '"people" to "Личные"', 1)
convos_path.write_text(convos, encoding="utf-8")
# The earlier ensure_import() call updates the file on disk, but the local
# in-memory source is written afterwards. Re-apply the import after that write.
ensure_import(convos_path, "import androidx.compose.foundation.layout.heightIn\\n")

print("Friends compacted; sticker-pack metadata defaults added; conversation search/chips no longer use a clipped 48dp field.")
