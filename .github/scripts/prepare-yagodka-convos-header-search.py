#!/usr/bin/env python3
"""Add the VK-style compact conversations header and local search over loaded dialogs."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")


def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)


def add_import(line: str) -> None:
    global source
    if line in source:
        return
    anchor = "import androidx.compose.material3.IconButton\n"
    if source.count(anchor) != 1:
        raise RuntimeError(f"{relative}: import anchor missing for {line}")
    source = source.replace(anchor, anchor + line, 1)


for line in (
    "import androidx.compose.material3.OutlinedTextField\n",
    "import androidx.compose.material3.OutlinedTextFieldDefaults\n",
    "import androidx.compose.material3.TextButton\n",
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.text.font.FontWeight\n",
    "import androidx.compose.ui.unit.sp\n",
):
    add_import(line)

replace_once(
    "    val maxLines = if (currentTheme.enableMultiline) 2 else 1\n",
    """    val maxLines = if (currentTheme.enableMultiline) 2 else 1
    var conversationSearchVisible by remember { mutableStateOf(false) }
    var conversationSearchQuery by remember { mutableStateOf("") }
    val filteredConvos = remember(screenState.convos, conversationSearchQuery) {
        if (conversationSearchQuery.isBlank()) {
            screenState.convos
        } else {
            val query = conversationSearchQuery.trim()
            buildImmutableList {
                screenState.convos.values.filter { convo ->
                    convo.title.contains(query, ignoreCase = true) ||
                        convo.message.text.contains(query, ignoreCase = true)
                }.forEach { add(it) }
            }
        }
    }
""",
    "conversation search state"
)

replace_once(
    """                        if (dropDownItems.isNotEmpty()) {
                            DropdownMenu(
                                modifier = Modifier.defaultMinSize(minWidth = 140.dp),
                                expanded = dropDownMenuExpanded,
                                onDismissRequest = { dropDownMenuExpanded = false },
                                offset = DpOffset(x = (-4).dp, y = (-60).dp)
                            ) {
                                dropDownItems.forEach { it.invoke() }
                            }
                        }
                    },""",
    """                        if (dropDownItems.isNotEmpty()) {
                            DropdownMenu(
                                modifier = Modifier.defaultMinSize(minWidth = 140.dp),
                                expanded = dropDownMenuExpanded,
                                onDismissRequest = { dropDownMenuExpanded = false },
                                offset = DpOffset(x = (-4).dp, y = (-60).dp)
                            ) {
                                dropDownItems.forEach { it.invoke() }
                            }
                        }
                        if (!isArchive) {
                            IconButton(
                                onClick = {
                                    conversationSearchVisible = !conversationSearchVisible
                                    if (!conversationSearchVisible) conversationSearchQuery = ""
                                }
                            ) {
                                Text("⌕", color = Color(0xFFFF8CDC), fontSize = 25.sp, fontWeight = FontWeight.Bold)
                            }
                            IconButton(onClick = { handleIntent(ConvoIntent.CreateChatClick) }) {
                                Icon(
                                    painter = painterResource(R.drawable.ic_edit_round_24),
                                    contentDescription = "Новое сообщение",
                                    tint = Color(0xFFFF8CDC)
                                )
                            }
                        }
                    },""",
    "search and compose header actions"
)

replace_once(
    "                val showHorizontalProgressBar by remember(screenState) {",
    """                if (conversationSearchVisible && !isArchive) {
                    OutlinedTextField(
                        value = conversationSearchQuery,
                        onValueChange = { conversationSearchQuery = it },
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 7.dp),
                        singleLine = true,
                        shape = androidx.compose.foundation.shape.RoundedCornerShape(999.dp),
                        placeholder = { Text("Поиск по диалогам", color = Color(0xFFB8A8C2)) },
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedTextColor = Color(0xFFF9F2FC),
                            unfocusedTextColor = Color(0xFFF9F2FC),
                            focusedBorderColor = Color(0xFFFF8CDC),
                            unfocusedBorderColor = Color(0x29FF8CDC),
                            cursorColor = Color(0xFFFF8CDC),
                            focusedContainerColor = Color(0x08FFFFFF),
                            unfocusedContainerColor = Color(0x08FFFFFF)
                        )
                    )
                }

                val showHorizontalProgressBar by remember(screenState) {""",
    "glass search pill"
)

replace_once(
    "                            text = stringResource(\\n",
    "                            text = if (networkState != NetworkState.DISCONNECTED && !screenState.isLoading && !isArchive) \"Сообщения\" else stringResource(\\n",
    "messages list title"
)
replace_once(
    "                            style = MaterialTheme.typography.headlineSmall\\n",
    "                            style = MaterialTheme.typography.headlineSmall.copy(\\n                                fontSize = 20.sp,\\n                                fontWeight = FontWeight.Bold,\\n                                color = Color(0xFFF9F2FC)\\n                            )\\n",
    "bold white messages title"
)

# Pass the filtered immutable list through a dedicated optional override. This preserves
# every existing ConvosList caller and avoids rewriting its existing source argument.
list_relative = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt"
list_path = root / list_relative
list_source = list_path.read_text(encoding="utf-8")

def replace_list_once(old: str, new: str, label: str) -> None:
    global list_source
    count = list_source.count(old)
    if count != 1:
        raise RuntimeError(f"{list_relative}: expected one {label} anchor, found {count}")
    list_source = list_source.replace(old, new, 1)

replace_list_once(
    "import androidx.compose.material3.IconButtonDefaults\n",
    "import androidx.compose.material3.IconButtonDefaults\nimport androidx.compose.material3.Text\n",
    "search empty-state Text import"
)

replace_list_once(
    "    onProfileClicked: (Long) -> Unit = {}\n",
    "    onProfileClicked: (Long) -> Unit = {},\n    convosOverride: ImmutableList<UiConvo>? = null\n",
    "optional filtered conversation list parameter"
)
replace_list_once(
    "            items = convos.values,\n",
    "            items = (convosOverride ?: convos).values,\n",
    "filtered conversation items source"
)
replace_list_once(
    "        items(\n            items = (convosOverride ?: convos).values,\n",
    """        if (convosOverride != null && convosOverride.values.isEmpty()) {
            item {
                Text(
                    text = "Диалоги не найдены",
                    modifier = Modifier.fillMaxWidth().padding(24.dp),
                    color = Color(0xFFB8A8C2)
                )
            }
        }
        items(
            items = (convosOverride ?: convos).values,
""",
    "search empty-state LazyColumn item"
)

replace_once(
    "                onProfileClicked = onProfileClicked\n",
    "                onProfileClicked = onProfileClicked,\n                convosOverride = filteredConvos\n",
    "filtered conversation list forwarding"
)
list_path.write_text(list_source, encoding="utf-8")


fab_start = source.find("        floatingActionButton = {")
if fab_start < 0:
    raise RuntimeError("Conversation floating compose action not found")
brace_open = source.find("{", fab_start)
depth = 0
fab_end = -1
in_string = False
escaped = False
for index in range(brace_open, len(source)):
    ch = source[index]
    if in_string:
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == '"':
            in_string = False
        continue
    if ch == '"':
        in_string = True
    elif ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            fab_end = index
            break
if fab_end < 0:
    raise RuntimeError("Could not match floating compose action block")
source = source[:fab_start] + "        floatingActionButton = {}" + source[fab_end + 1:]

for required in (
    "conversationSearchVisible", "conversationSearchQuery", "convo.title.contains",
    "convo.message.text.contains", "convosOverride = filteredConvos", 'Text("⌕"',
    "ConvoIntent.CreateChatClick", "OutlinedTextField"
):
    if required not in source:
        raise RuntimeError(f"Conversation header/search is missing: {required}")
if "Диалоги не найдены" not in list_source:
    raise RuntimeError("Conversation search empty state is missing from ConvosList")

path.write_text(source, encoding="utf-8")
print("YAGODKA conversation header/search installed: local search, real compose route, loaded-data filtering and existing LazyColumn keys.")
