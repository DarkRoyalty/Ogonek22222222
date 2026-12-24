#!/usr/bin/env python3
"""YAGODKA NEXT: conversation-local search and the 11-item chat overflow menu."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def edit(path, old, new):
    p = root / path
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{path}: expected one anchor, found {n}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

def add_imports(path, anchor, lines):
    p = root / path
    source = p.read_text(encoding="utf-8")
    newline = chr(10)
    anchor = anchor.replace("\\n", newline)
    if source.count(anchor) != 1:
        raise RuntimeError(f"{path}: import anchor missing or ambiguous")
    normalized = []
    for line in lines:
        line = line.replace("\\n", "").strip()
        if not line.startswith("import "):
            line = "import " + line
        if line not in source and line not in normalized:
            normalized.append(line)
    missing = normalized
    if missing:
        source = source.replace(anchor, anchor + newline.join(missing) + newline, 1)
    p.write_text(source, encoding="utf-8")

def ensure_param(path, declaration):
    p = root / path
    source = p.read_text(encoding="utf-8")
    if declaration not in source:
        anchor = "    onRefresh: () -> Unit = {},\n"
        if source.count(anchor) != 1:
            raise RuntimeError(f"{path}: cannot locate callback parameter insertion point")
        source = source.replace(anchor, anchor + declaration + "\n", 1)
        p.write_text(source, encoding="utf-8")

top = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
add_imports(top, "import androidx.compose.foundation.layout.Box\n", [
    "import androidx.compose.foundation.border",
    "import androidx.compose.foundation.layout.height",
    "import androidx.compose.foundation.layout.heightIn",
    "import androidx.compose.foundation.layout.width",
    "import androidx.compose.foundation.rememberScrollState",
    "import androidx.compose.foundation.shape.RoundedCornerShape",
    "import androidx.compose.foundation.verticalScroll",
])

# The upstream UI module has no search glyph; provide a small vector resource for the toolbar.
search_icon_path = root / "core/ui/src/main/res/drawable/ic_search_round_24.xml"
search_icon_path.parent.mkdir(parents=True, exist_ok=True)
search_icon_path.write_text("""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FFFFFFFF"
        android:pathData="M21,20.29L15.71,15C16.79,13.69 17.5,11.96 17.5,10C17.5,5.86 14.14,2.5 10,2.5C5.86,2.5 2.5,5.86 2.5,10C2.5,14.14 5.86,17.5 10,17.5C11.96,17.5 13.69,16.79 15,15.71L20.29,21L21,20.29ZM4.5,10C4.5,6.96 6.96,4.5 10,4.5C13.04,4.5 15.5,6.96 15.5,10C15.5,13.04 13.04,15.5 10,15.5C6.96,15.5 4.5,13.04 4.5,10Z" />
</vector>
""", encoding="utf-8")
ensure_param(top, "    onSearchClicked: () -> Unit = {},")
ensure_param(top, "    onChatMenuAction: (String) -> Unit = {},")
p = root / top
s = p.read_text(encoding="utf-8")
obsolete_search = """                TextButton(onClick = onSearchClicked) {
                    Text("Поиск", color = Color(0xFFFF8EAC))
                }
"""
if obsolete_search in s:
    s = s.replace(obsolete_search, "", 1)
p.write_text(s, encoding="utf-8")
p = root / top
s = p.read_text(encoding="utf-8")
start = s.find("                val dropDownItems = mutableListOf<@Composable () -> Unit>()")
end = s.find("\n            }\n        }\n    )", start)
if start < 0 or end < 0:
    raise RuntimeError(f"{top}: toolbar action branch not found")
branch = """                IconButton(onClick = { dropDownMenuExpanded = true }) {
                    Icon(
                        painter = painterResource(R.drawable.ic_more_vert_round_24),
                        contentDescription = "Меню беседы",
                        tint = Color(0xFFFF8CDC)
                    )
                }
                DropdownMenu(
                    modifier = Modifier
                        .width(240.dp)
                        .heightIn(max = 600.dp)
                        .background(Color(0xFF0E0810), RoundedCornerShape(18.dp))
                        .border(1.dp, Color(0x29FF8CDC), RoundedCornerShape(18.dp))
                        .verticalScroll(rememberScrollState()),
                    expanded = dropDownMenuExpanded,
                    onDismissRequest = { dropDownMenuExpanded = false },
                    offset = DpOffset(x = (-8).dp, y = 0.dp)
                ) {
                    listOf(
                        "toggle_pin" to "Закрепить / открепить беседу",
                        "delete_conversation" to "Удалить переписку",
                        "save" to "Сохранить",
                        "search" to "Поиск",
                        "date_search" to "Поиск по дате",
                        "materials" to "Материалы из беседы",
                        "screenshot" to "Сделать скриншот",
                        "wallpaper" to "Фон сообщений",
                        "mute" to "Отключить / включить уведомления беседы",
                        "beginning" to "Начало переписки",
                        "mark_read" to "Отметить прочитанным"
                    ).forEach { (key, title) ->
                        DropdownMenuItem(
                            modifier = Modifier.height(48.dp),
                            text = { Text(title, color = Color(0xFFF7EEF7), style = MaterialTheme.typography.bodyMedium) },
                            onClick = {
                                dropDownMenuExpanded = false
                                onChatMenuAction(key)
                            }
                        )
                    }
                }"""
s = s[:start] + branch + s[end:]
p.write_text(s, encoding="utf-8")

container = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt"
ensure_param(container, "    onSearchClicked: () -> Unit = {},")
ensure_param(container, "    onChatMenuAction: (String) -> Unit = {},")
add_imports(container, "import androidx.compose.foundation.layout.Column\n", [
    "import androidx.compose.foundation.border",
    "import androidx.compose.foundation.shape.RoundedCornerShape",
    "import androidx.compose.ui.draw.clip",
])
p = root / container
s = p.read_text(encoding="utf-8")
for forwarding in (
    "            onSearchClicked = onSearchClicked,",
    "            onChatMenuAction = onChatMenuAction,"
):
    if forwarding not in s:
        anchor = "            onEditSelectedMessageClicked = onEditSelectedMessageClicked\n"
        if s.count(anchor) != 1:
            raise RuntimeError(f"{container}: callback forwarding anchor missing")
        s = s.replace(anchor, forwarding + "\n" + anchor, 1)
p.write_text(s, encoding="utf-8")

screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
add_imports(screen, "import androidx.activity.compose.BackHandler\n", [
    "import android.app.DatePickerDialog",
    "import android.content.ClipData",
    "import android.content.ClipboardManager",
    "import android.content.Context",
    "import android.graphics.Bitmap",
    "import android.graphics.Canvas",
    "import androidx.activity.compose.rememberLauncherForActivityResult",
    "import androidx.activity.result.contract.ActivityResultContracts",
    "import android.widget.Toast",
    "import androidx.compose.foundation.rememberScrollState",
    "import androidx.compose.ui.Alignment",
    "import androidx.compose.ui.graphics.Color",
    "import androidx.compose.ui.unit.dp",
    "import coil.compose.AsyncImage",
    "import dev.meloda.fast.common.model.UiImage",
    "import dev.meloda.fast.common.buildImmutableList",
    "import dev.meloda.fast.datastore.AppSettings",
    "import java.io.File",
    "import java.io.FileOutputStream",
    "import androidx.compose.foundation.background",
    "import androidx.compose.foundation.border",
    "import androidx.compose.foundation.clickable",
    "import androidx.compose.foundation.layout.Column",
    "import androidx.compose.foundation.layout.Row",
    "import androidx.compose.foundation.layout.fillMaxWidth",
    "import androidx.compose.foundation.layout.heightIn",
    "import androidx.compose.foundation.layout.size",
    "import androidx.compose.foundation.shape.CircleShape",
    "import androidx.compose.foundation.shape.RoundedCornerShape",
    "import androidx.compose.foundation.verticalScroll",
    "import androidx.compose.foundation.rememberScrollState",
    "import androidx.compose.ui.draw.clip",
    "import androidx.compose.ui.graphics.Color",
    "import androidx.compose.material3.Text",
    "import androidx.compose.material3.OutlinedTextField",
    "import androidx.compose.ui.text.SpanStyle",
    "import androidx.compose.ui.text.buildAnnotatedString",
    "import androidx.compose.ui.text.withStyle",
    "coil.compose.AsyncImage",
    "java.io.File",
    "java.io.FileOutputStream",
    "java.util.Calendar",
    "kotlinx.coroutines.delay",
])
p = root / screen
screen_source = p.read_text(encoding="utf-8").replace("\\nimport ", chr(10) + "import ")
search_state = """    var searchVisible by remember(screenState.convoId) { mutableStateOf(false) }
    var messageSearchQuery by remember(screenState.convoId) { mutableStateOf("") }
"""
query_anchor = "    val coroutineScope = rememberCoroutineScope()" + chr(10)
if screen_source.count(query_anchor) != 1:
    raise RuntimeError(f"{screen}: cannot attach conversation search state")
for declaration in search_state.splitlines():
    matching_lines = [line for line in screen_source.splitlines() if line.strip() == declaration.strip()]
    if len(matching_lines) > 1:
        kept = False
        normalized_lines = []
        for line in screen_source.splitlines():
            if line.strip() == declaration.strip():
                if kept:
                    continue
                kept = True
            normalized_lines.append(line)
        screen_source = chr(10).join(normalized_lines) + chr(10)
    elif not matching_lines:
        screen_source = screen_source.replace(query_anchor, query_anchor + declaration + chr(10), 1)
        query_anchor = declaration + chr(10)
p.write_text(screen_source, encoding="utf-8")

# The main message timeline remains unchanged; search results are rendered as a compact overlay.
anchor = "    val hazeState = remember { HazeState(true) }\n"
extra = """    var selectedSearchDateMillis by remember(screenState.convoId) { mutableStateOf<Long?>(null) }
    var highlightedMessageCmId by remember(screenState.convoId) { mutableStateOf<Long?>(null) }
    var jumpToBeginning by remember(screenState.convoId) { mutableStateOf(false) }
    var showDeleteConversationInfo by remember(screenState.convoId) { mutableStateOf(false) }
    var showConversationMaterials by remember(screenState.convoId) { mutableStateOf(false) }
    var chatWallpaperIndex by remember(screenState.convoId) {
        mutableStateOf(AppSettings.getInt("yagodka_chat_wallpaper_" + screenState.convoId, 0))
    }
    val chatWallpaperColors = listOf(Color(0xFF0E0810), Color(0xFF1A0D1D), Color(0xFF101326))
    val dateMatchedCmIds = remember(messages, selectedSearchDateMillis) {
        selectedSearchDateMillis?.let { selected ->
            val selectedCalendar = Calendar.getInstance().apply { timeInMillis = selected }
            messages.values.filter { message ->
                val messageCalendar = Calendar.getInstance().apply { timeInMillis = message.date * 1000L }
                messageCalendar.get(Calendar.YEAR) == selectedCalendar.get(Calendar.YEAR) &&
                    messageCalendar.get(Calendar.DAY_OF_YEAR) == selectedCalendar.get(Calendar.DAY_OF_YEAR)
            }.map { it.cmId }.toSet()
        }
    }
    val visibleSearchResults: List<MessageUiItem.Message> =
        remember(uiMessages, messageSearchQuery, dateMatchedCmIds) {
            val query = messageSearchQuery.trim()
            uiMessages.values
                .filterIsInstance<MessageUiItem.Message>()
                .filter { item ->
                    val matchesText = query.isBlank() ||
                        item.name.contains(query, ignoreCase = true) ||
                        item.text?.text?.contains(query, ignoreCase = true) == true
                    val matchesDate = dateMatchedCmIds == null || item.cmId in dateMatchedCmIds
                    matchesText && matchesDate
                }
                .take(100)
        }
    val searchResultCount = visibleSearchResults.size
    LaunchedEffect(highlightedMessageCmId) {
        if (highlightedMessageCmId != null) {
            delay(2200)
            highlightedMessageCmId = null
        }
    }
    var beginningPagesRequested by remember(screenState.convoId) { mutableStateOf(0) }
    var lastRequestedBeginningHistorySize by remember(screenState.convoId) { mutableStateOf(-1) }
    LaunchedEffect(
        jumpToBeginning,
        uiMessages.size,
        messages.size,
        screenState.isLoading,
        screenState.isPaginating,
        screenState.isPaginationExhausted,
        canPaginate,
        baseError
    ) {
        if (!jumpToBeginning) return@LaunchedEffect
        val reachedBeginning = baseError != null ||
            screenState.isPaginationExhausted ||
            (!screenState.isLoading && !screenState.isPaginating && !canPaginate) ||
            beginningPagesRequested >= 20
        when {
            reachedBeginning -> {
                if (uiMessages.isNotEmpty()) {
                    listState.animateScrollToItem(uiMessages.size)
                }
                jumpToBeginning = false
                Toast.makeText(context, "Показано начало доступной истории", Toast.LENGTH_SHORT).show()
            }
            !screenState.isLoading &&
                !screenState.isPaginating &&
                canPaginate &&
                messages.size != lastRequestedBeginningHistorySize -> {
                lastRequestedBeginningHistorySize = messages.size
                beginningPagesRequested += 1
                onPaginationConditionsMet()
            }
        }
    }
"""
edit(
    screen,
    anchor,
    anchor + extra
)
# Wire actions into the existing chat toolbar.
menu_callback = """                onChatMenuAction = { action ->
                    when (action) {
                        "new_message" -> onBack()
                        "delete_conversation" -> showDeleteConversationInfo = true
                        "toggle_pin" -> onToggleConversationPinClicked()
                        "mark_read" -> onMarkConversationReadClicked()
                        "archive_conversation" -> onArchiveConversationClicked()
                        "save" -> {
                            if (messages.isEmpty()) {
                                Toast.makeText(context, "Нет загруженных сообщений для копирования.", Toast.LENGTH_SHORT).show()
                            } else {
                                val exportText = messages.values.sortedBy { it.date }.joinToString("\\n\\n") { message ->
                                    val sender = message.user?.fullName ?: message.group?.name ?: message.fromId.toString()
                                    "$sender · " + message.date + "\\n" + message.text.orEmpty()
                                }
                                val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                                clipboard.setPrimaryClip(ClipData.newPlainText("Загруженная переписка", exportText))
                                Toast.makeText(context, "Скопирована загруженная часть переписки (" + messages.size + " сообщений).", Toast.LENGTH_LONG).show()
                            }
                        }
                        "search" -> { searchVisible = true; selectedSearchDateMillis = null }
                        "date_search" -> {
                            val now = Calendar.getInstance()
                            DatePickerDialog(context, { _, year, month, day ->
                                val selected = Calendar.getInstance().apply { set(year, month, day, 0, 0, 0); set(Calendar.MILLISECOND, 0) }
                                selectedSearchDateMillis = selected.timeInMillis
                                searchVisible = true
                                messageSearchQuery = ""
                            }, now.get(Calendar.YEAR), now.get(Calendar.MONTH), now.get(Calendar.DAY_OF_MONTH)).show()
                        }
                        "materials" -> showConversationMaterials = true
                        "screenshot" -> {
                            runCatching {
                                val rootView = view.rootView
                                check(rootView.width > 0 && rootView.height > 0) { "Экран ещё не готов к снимку" }
                                val bitmap = Bitmap.createBitmap(rootView.width, rootView.height, Bitmap.Config.ARGB_8888)
                                rootView.draw(Canvas(bitmap))
                                pendingScreenshot?.recycle()
                                pendingScreenshot = bitmap
                                screenshotLauncher.launch("YAGODKA_chat_" + System.currentTimeMillis() + ".png")
                            }.onFailure { error ->
                                pendingScreenshot?.recycle()
                                pendingScreenshot = null
                                Toast.makeText(context, "Не удалось подготовить скриншот: " + error.message, Toast.LENGTH_LONG).show()
                            }
                        }
                        "wallpaper" -> {
                            chatWallpaperIndex = ((chatWallpaperIndex % chatWallpaperColors.size) + 1) % chatWallpaperColors.size
                            AppSettings.put("yagodka_chat_wallpaper_" + screenState.convoId, chatWallpaperIndex)
                            Toast.makeText(context, "Локальный фон беседы изменён.", Toast.LENGTH_SHORT).show()
                        }
                        "mute" -> onToggleConversationNotificationsClicked()
                        "beginning" -> {
                            beginningPagesRequested = 0
                            lastRequestedBeginningHistorySize = -1
                            jumpToBeginning = true
                        }
                    }
                },"""
screen_path = root / screen
screen_source = screen_path.read_text(encoding="utf-8")
if "onChatMenuAction = { action ->" not in screen_source:
    close_anchor = """                onSearchCloseClicked = {
                    messageSearchQuery = ""
                    searchVisible = false
                    selectedSearchDateMillis = null
                },
"""
    if close_anchor in screen_source:
        screen_source = screen_source.replace(close_anchor, close_anchor + menu_callback + "\n", 1)
    else:
        refresh_anchor = "                onRefresh = onRefresh,\n"
        if screen_source.count(refresh_anchor) != 1:
            raise RuntimeError(f"{screen}: cannot attach chat menu action")
        screen_source = screen_source.replace(refresh_anchor, refresh_anchor + menu_callback + "\n", 1)
screen_path.write_text(screen_source, encoding="utf-8")



# Save screenshots through the Android document picker, so users choose a public or cloud destination.
edit(screen,
     "    val coroutineScope = rememberCoroutineScope()\n",
     """    val coroutineScope = rememberCoroutineScope()
    var pendingScreenshot by remember { mutableStateOf<Bitmap?>(null) }
    val screenshotLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("image/png")
    ) { uri ->
        val bitmap = pendingScreenshot
        pendingScreenshot = null
        if (uri == null) {
            bitmap?.recycle()
            Toast.makeText(context, "Сохранение скриншота отменено.", Toast.LENGTH_SHORT).show()
        } else {
            runCatching {
                val output = context.contentResolver.openOutputStream(uri)
                    ?: error("Не удалось открыть выбранный файл")
                output.use {
                    check(bitmap != null) { "Изображение скриншота недоступно" }
                    check(bitmap.compress(Bitmap.CompressFormat.PNG, 100, it)) {
                        "Не удалось записать PNG"
                    }
                }
            }.onSuccess {
                Toast.makeText(context, "Скриншот сохранён.", Toast.LENGTH_LONG).show()
            }.onFailure { error ->
                Toast.makeText(context, "Не удалось сохранить скриншот: " + error.message, Toast.LENGTH_LONG).show()
            }
            bitmap?.recycle()
        }
    }
""")
# The complete timeline and reply navigation are preserved by the base message pipeline.
# Search results are rendered separately and must not rewrite uiMessages or scroll indices.
edit(screen, "                .fillMaxSize()\n                .padding(start = padding.calculateStartPadding(LayoutDirection.Ltr))",
     "                .fillMaxSize()\n                .background(chatWallpaperColors[chatWallpaperIndex.coerceIn(chatWallpaperColors.indices)])\n                .padding(start = padding.calculateStartPadding(LayoutDirection.Ltr))")
edit(screen, "                uiMessages = uiMessages,\n                isSelectedAtLeastOne = isSelectedAtLeastOne,",
     "                uiMessages = uiMessages,\n                highlightedMessageCmId = highlightedMessageCmId,\n                isSelectedAtLeastOne = isSelectedAtLeastOne,")
edit(screen, "            InputBar(\n", """            if (searchVisible) {
                Column(
                    modifier = Modifier
                        .align(Alignment.TopCenter)
                        .fillMaxWidth()
                        .padding(horizontal = 10.dp, vertical = 8.dp)
                        .heightIn(max = 360.dp)
                        .clip(RoundedCornerShape(18.dp))
                        .background(Color(0xF20E0810))
                        .border(1.dp, Color(0x29FF8CDC), RoundedCornerShape(18.dp))
                        .verticalScroll(rememberScrollState())
                        .padding(vertical = 6.dp)
                ) {
                    OutlinedTextField(
                        value = messageSearchQuery,
                        onValueChange = { messageSearchQuery = it },
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 6.dp),
                        placeholder = { Text("Поиск по сообщениям", color = Color(0xFFBDAFC2)) },
                        singleLine = true,
                        shape = RoundedCornerShape(999.dp),
                        colors = androidx.compose.material3.OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = Color(0xFFFF8CDC),
                            unfocusedBorderColor = Color(0x29FF8CDC),
                            focusedTextColor = Color(0xFFF7EEF7),
                            unfocusedTextColor = Color(0xFFF7EEF7),
                            cursorColor = Color(0xFFFF8CDC)
                        )
                    )
                    androidx.compose.material3.TextButton(
                        onClick = {
                            searchVisible = false
                            messageSearchQuery = ""
                            selectedSearchDateMillis = null
                        },
                        modifier = Modifier.align(Alignment.End)
                    ) {
                        Text("Закрыть поиск", color = Color(0xFFFF8CDC))
                    }
                    if (messageSearchQuery.isNotBlank() || selectedSearchDateMillis != null) {
                        Text(
                            "Показано результатов: " + searchResultCount,
                            modifier = Modifier.padding(horizontal = 14.dp, vertical = 4.dp),
                            color = Color(0xFFBDAFC2),
                            style = MaterialTheme.typography.labelSmall
                        )
                    }
                    if (messageSearchQuery.isBlank() && selectedSearchDateMillis == null) {
                        Text("Введите текст для поиска или выберите дату через меню беседы.", modifier = Modifier.fillMaxWidth().padding(18.dp), color = Color(0xFFE6DCE8))
                    } else if (visibleSearchResults.isEmpty()) {
                        Text("Ничего не найдено", modifier = Modifier.fillMaxWidth().padding(18.dp), color = Color(0xFFF7EEF7))
                    } else {
                        visibleSearchResults.forEach { item ->
                            Row(
                                modifier = Modifier.fillMaxWidth().heightIn(min = 60.dp).clickable {
                                    val index = uiMessages.values.indexOfFirst { it.cmId == item.cmId }
                                    if (index >= 0) {
                                        searchVisible = false
                                        messageSearchQuery = ""
                                        selectedSearchDateMillis = null
                                        highlightedMessageCmId = item.cmId
                                        coroutineScope.launch { listState.animateScrollToItem(index + 1) }
                                    }
                                }.padding(horizontal = 12.dp, vertical = 7.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Box(modifier = Modifier.size(36.dp).clip(CircleShape).background(Color(0xFF6D286D)), contentAlignment = Alignment.Center) {
                                    val avatarUrl = (item.avatar as? UiImage.Url)?.extractUrl()
                                    if (avatarUrl != null) {
                                        AsyncImage(model = avatarUrl, contentDescription = null, modifier = Modifier.fillMaxSize().clip(CircleShape))
                                    } else {
                                        Text(item.name.take(1).ifBlank { "?" }, color = Color.White)
                                    }
                                }
                                Column(modifier = Modifier.weight(1f).padding(start = 10.dp)) {
                                    Text(item.name, color = Color(0xFFF7EEF7), style = MaterialTheme.typography.labelLarge)
                                    val rawText = item.text?.text.orEmpty()
                                    val query = messageSearchQuery.trim()
                                    val matchAt = if (query.isBlank()) -1 else rawText.indexOf(query, ignoreCase = true)
                                    val snippetStart = if (matchAt < 0) 0 else (matchAt - 34).coerceAtLeast(0)
                                    val snippetEnd = if (matchAt < 0) rawText.length.coerceAtMost(100) else (matchAt + query.length + 66).coerceAtMost(rawText.length)
                                    val highlighted = buildAnnotatedString {
                                        if (matchAt >= 0 && query.isNotBlank()) {
                                            append(rawText.substring(snippetStart, matchAt))
                                            withStyle(SpanStyle(color = Color(0xFFFF8CDC), background = Color(0x553F173E))) {
                                                append(rawText.substring(matchAt, (matchAt + query.length).coerceAtMost(rawText.length)))
                                            }
                                            append(rawText.substring((matchAt + query.length).coerceAtMost(rawText.length), snippetEnd))
                                        } else append(if (rawText.isBlank()) "Вложение или системное сообщение" else rawText.take(100))
                                    }
                                    Text(highlighted, color = Color(0xFFE6DCE8), maxLines = 2, style = MaterialTheme.typography.bodySmall)
                                    Text(item.date, color = Color(0xFFBDAFC2), style = MaterialTheme.typography.labelSmall)
                                }
                            }
                        }
                    }
                }
            }

            if (showDeleteConversationInfo) {
                androidx.compose.material3.AlertDialog(
                    onDismissRequest = { showDeleteConversationInfo = false },
                    title = { Text("Удалить переписку?", color = Color(0xFFF7EEF7)) },
                    text = { Text("Переписка будет удалена из списка диалогов.", color = Color(0xFFE6DCE8)) },
                    confirmButton = {
                        androidx.compose.material3.TextButton(
                            onClick = {
                                showDeleteConversationInfo = false
                                onDeleteConversationClicked()
                            }
                        ) {
                            Text("Удалить", color = Color(0xFFFF6B8A))
                        }
                    },
                    dismissButton = {
                        androidx.compose.material3.TextButton(onClick = { showDeleteConversationInfo = false }) {
                            Text("Отмена", color = Color(0xFFFF8CDC))
                        }
                    }
                )
            }

            if (showConversationMaterials) {
                val materialMessages = uiMessages.values
                    .filterIsInstance<MessageUiItem.Message>()
                    .filter { !it.attachments.isNullOrEmpty() }
                    .asReversed()
                Column(
                    modifier = Modifier
                        .align(Alignment.TopCenter)
                        .fillMaxWidth()
                        .padding(horizontal = 10.dp, vertical = 8.dp)
                        .heightIn(max = 440.dp)
                        .clip(RoundedCornerShape(18.dp))
                        .background(Color(0xF20E0810))
                        .border(1.dp, Color(0x29FF8CDC), RoundedCornerShape(18.dp))
                        .verticalScroll(rememberScrollState())
                        .padding(12.dp)
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text("Материалы из беседы", color = Color(0xFFF7EEF7), style = MaterialTheme.typography.titleMedium)
                            Text("Из сообщений, уже загруженных на устройство", color = Color(0xFFBDAFC2), style = MaterialTheme.typography.labelSmall)
                        }
                        androidx.compose.material3.TextButton(onClick = { showConversationMaterials = false }) {
                            Text("Закрыть", color = Color(0xFFFF8CDC))
                        }
                    }
                    if (materialMessages.isEmpty()) {
                        Text("Во вложениях загруженной истории пока ничего нет.", modifier = Modifier.padding(vertical = 18.dp), color = Color(0xFFE6DCE8))
                    } else {
                        materialMessages.forEach { item ->
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .heightIn(min = 58.dp)
                                    .clickable {
                                        val index = uiMessages.values.indexOfFirst { it.cmId == item.cmId }
                                        if (index >= 0) {
                                            showConversationMaterials = false
                                            coroutineScope.launch { listState.animateScrollToItem(index + 1) }
                                        }
                                    }
                                    .padding(vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(item.name, color = Color(0xFFF7EEF7), maxLines = 1)
                                    Text(item.date, color = Color(0xFFBDAFC2), style = MaterialTheme.typography.labelSmall)
                                }
                                Text(
                                    (item.attachments?.size ?: 0).toString() + " влож.",
                                    color = Color(0xFFFF8CDC),
                                    style = MaterialTheme.typography.labelMedium
                                )
                            }
                            androidx.compose.material3.HorizontalDivider(color = Color(0x1FFFFFFF))
                        }
                    }
                }
            }

            InputBar(
""")

listFile = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt"
add_imports(listFile, "import androidx.compose.ui.Modifier\n", ["import androidx.compose.ui.graphics.Color"])
edit(listFile, "    uiMessages: ImmutableList<MessageUiItem>,\n",
     "    uiMessages: ImmutableList<MessageUiItem>,\n    highlightedMessageCmId: Long? = null,\n")
# Highlighting is an optional visual enhancement. Upstream variants may use a different
# selection animation block; do not fail the whole chat-search installation for that.
highlight_anchor = """                        targetValue = if (item.isSelected) {
                            MaterialTheme.colorScheme.primary.copy(alpha = 0.35f)
                        } else {
                            Color.Transparent
                        }
"""
highlight_replacement = """                        targetValue = when {
                            item.isSelected -> MaterialTheme.colorScheme.primary.copy(alpha = 0.35f)
                            item.cmId == highlightedMessageCmId -> Color(0x66FF8CDC)
                            else -> Color.Transparent
                        }
"""
list_path = root / listFile
list_source = list_path.read_text(encoding="utf-8")
if list_source.count(highlight_anchor) == 1:
    list_path.write_text(list_source.replace(highlight_anchor, highlight_replacement, 1), encoding="utf-8")
elif list_source.count("targetValue = if (item.isSelected)") > 1:
    raise RuntimeError(f"{listFile}: ambiguous selection animation anchors")


# Delete the current conversation through the existing ConvoUseCase.
historyInterface = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
historyImpl = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
historyRoute = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
historyNavigation = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/model/MessageNavigation.kt"
ensure_param(screen, "    onDeleteConversationClicked: () -> Unit = {},")
edit(historyInterface,
     "    fun onRefresh()\n",
     "    fun onRefresh()\n    fun onDeleteConversationClicked()\n")
edit(historyImpl,
     "    override fun onRefresh() {\n",
     """    override fun onDeleteConversationClicked() {
        convoUseCase.delete(screenState.value.convoId).listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = {
                    navigation.setValue { MessageNavigation.Back }
                }
            )
        }
    }

    override fun onRefresh() {
""")
edit(historyNavigation,
     "sealed class MessageNavigation {\n",
     "sealed class MessageNavigation {\n\n    object Back : MessageNavigation()\n")
edit(historyRoute,
     """            is MessageNavigation.ChatMaterials -> {
                val (peerId, cmId) = navigation
                onNavigateToChatMaterials(peerId, cmId)
                true
            }
""",
     """            is MessageNavigation.ChatMaterials -> {
                val (peerId, cmId) = navigation
                onNavigateToChatMaterials(peerId, cmId)
                true
            }

            MessageNavigation.Back -> {
                onBack()
                true
            }
""")
edit(historyRoute,
     "        onRefresh = viewModel::onRefresh,\n",
     "        onRefresh = viewModel::onRefresh,\n        onDeleteConversationClicked = viewModel::onDeleteConversationClicked,\n")
edit(screen,
     """                    "delete_conversation" -> showDeleteConversationInfo = true
""",
     """                    "delete_conversation" -> showDeleteConversationInfo = true
""")
# Delete confirmation is created above with the real ConvoUseCase callback.\n
# Connect supported conversation read/archive operations to the existing domain use cases.
ensure_param(screen, "    onMarkConversationReadClicked: () -> Unit = {},")
ensure_param(screen, "    onArchiveConversationClicked: () -> Unit = {},")
edit(screen,
     """                        "delete_conversation" -> showDeleteConversationInfo = true
""",
     """                        "delete_conversation" -> showDeleteConversationInfo = true
                        "mark_read" -> onMarkConversationReadClicked()
                        "archive_conversation" -> onArchiveConversationClicked()
""")
edit(top,
     """                IconButton(onClick = { dropDownMenuExpanded = true }) {
""",
     """                IconButton(onClick = onSearchClicked) {
                    Icon(
                        painter = painterResource(R.drawable.ic_search_round_24),
                        contentDescription = "Поиск по сообщениям",
                        tint = Color(0xFFFF8CDC)
                    )
                }
                IconButton(onClick = { onChatMenuAction("archive_conversation") }) {
                    Icon(
                        painter = painterResource(R.drawable.ic_archive_round_24),
                        contentDescription = "Переместить беседу в архив или вернуть из архива",
                        tint = Color(0xFFFF8CDC)
                    )
                }
                IconButton(onClick = { dropDownMenuExpanded = true }) {
""")
edit(historyInterface,
     "    fun onRefresh()\n",
     "    fun onRefresh()\n    fun onMarkConversationReadClicked()\n    fun onArchiveConversationClicked()\n")
edit(historyImpl,
     """    override fun onRefresh() {
""",
     """    override fun onMarkConversationReadClicked() {
        val convo = screenState.value.convo
        val lastMessageId = convo.lastMessageId ?: convo.lastMessage?.id ?: return
        messagesUseCase.markAsRead(
            peerId = screenState.value.convoId,
            startMessageId = lastMessageId
        ).listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = {
                    screenState.setValue { old ->
                        old.copy(
                            convo = old.convo.copy(
                                inRead = maxOf(old.convo.inRead, lastMessageId),
                                inReadCmId = maxOf(old.convo.inReadCmId, convo.lastCmId)
                            )
                        )
                    }
                    syncUiMessages()
                }
            )
        }
    }

    override fun onArchiveConversationClicked() {
        convoUseCase.changeArchivedState(
            peerId = screenState.value.convoId,
            archive = !screenState.value.convo.isArchived
        ).listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = {
                    navigation.setValue { MessageNavigation.Back }
                }
            )
        }
    }

    override fun onRefresh() {
""")
edit(historyRoute,
     "        onDeleteConversationClicked = viewModel::onDeleteConversationClicked,\n",
     "        onDeleteConversationClicked = viewModel::onDeleteConversationClicked,\n        onMarkConversationReadClicked = viewModel::onMarkConversationReadClicked,\n        onArchiveConversationClicked = viewModel::onArchiveConversationClicked,\n")
# Normalize generated Kotlin imports into the legal file header.
import re
for relative in (top, container, screen):
    target = root / relative
    source = target.read_text(encoding="utf-8")
    package_match = re.search(r"^package [^\n]+\n", source, re.MULTILINE)
    if not package_match:
        raise RuntimeError(f"{relative}: package declaration missing after generation")
    import_lines = re.findall(r"^import [^\n]+\n?", source, re.MULTILINE)
    source_without_imports = re.sub(r"^import [^\n]+\n?", "", source, flags=re.MULTILINE)
    package_match = re.search(r"^package [^\n]+\n", source_without_imports, re.MULTILINE)
    header_end = package_match.end()
    normalized_imports = "".join(line.rstrip("\n") + "\n" for line in dict.fromkeys(import_lines))
    source = source_without_imports[:header_end] + "\n" + normalized_imports + source_without_imports[header_end:].lstrip("\n")
    target.write_text(source, encoding="utf-8")

# Pin or unpin the current conversation using the existing domain operation.
edit(historyImpl,
     "import dev.meloda.fast.domain.ConvoUseCase\n",
     "import dev.meloda.fast.domain.AccountUseCase\nimport dev.meloda.fast.domain.ConvoUseCase\n")
edit(historyImpl,
     "    private val convoUseCase: ConvoUseCase,\n",
     "    private val convoUseCase: ConvoUseCase,\n    private val accountUseCase: AccountUseCase,\n")
edit(historyImpl,
     """    override fun onArchiveConversationClicked() {
""",
     """    override fun onToggleConversationNotificationsClicked() {
        val peerId = screenState.value.convoId
        val notificationsDisabled = screenState.value.convo.isNotificationsDisabled()
        viewModelScope.launch {
            accountUseCase.setSilenceMode(
                peerId = peerId,
                timeSeconds = if (notificationsDisabled) 0 else -1
            ).listenValue(viewModelScope) { state ->
                state.processState(
                    error = ::handleError,
                    success = {
                        screenState.setValue { old ->
                            old.copy(
                                convo = old.convo.copy(
                                    notificationsDisabledForever = !notificationsDisabled,
                                    notificationsDisabledUntil = null
                                )
                            )
                        }
                        Toast.makeText(
                            applicationContext,
                            if (notificationsDisabled) "Уведомления беседы включены." else "Уведомления беседы отключены.",
                            Toast.LENGTH_SHORT
                        ).show()
                    }
                )
            }
        }
    }

    override fun onArchiveConversationClicked() {
""")
# Pin or unpin the current conversation using the existing domain operation.
ensure_param(screen, "    onToggleConversationPinClicked: () -> Unit = {},")
ensure_param(screen, "    onToggleConversationNotificationsClicked: () -> Unit = {},")
edit(screen,
     """                        "archive_conversation" -> onArchiveConversationClicked()
""",
     """                        "archive_conversation" -> onArchiveConversationClicked()
                        "toggle_pin" -> onToggleConversationPinClicked()
""")
edit(historyInterface,
     "    fun onArchiveConversationClicked()\n",
     "    fun onArchiveConversationClicked()\n    fun onToggleConversationPinClicked()\n    fun onToggleConversationNotificationsClicked()\n")
edit(historyImpl,
     """    override fun onArchiveConversationClicked() {
""",
     """    override fun onToggleConversationPinClicked() {
        val convo = screenState.value.convo
        convoUseCase.changePinState(
            peerId = screenState.value.convoId,
            pin = !convo.isPinned()
        ).listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = {
                    // Refresh the conversation from VK so the pin state and pinned message stay in sync.
                    loadConvo()
                }
            )
        }
    }

    override fun onArchiveConversationClicked() {
""")
edit(historyRoute,
     "        onArchiveConversationClicked = viewModel::onArchiveConversationClicked,\n",
     "        onArchiveConversationClicked = viewModel::onArchiveConversationClicked,\n        onToggleConversationPinClicked = viewModel::onToggleConversationPinClicked,\n        onToggleConversationNotificationsClicked = viewModel::onToggleConversationNotificationsClicked,\n")

# Label export accurately: it copies the currently loaded text history, not attachments or the full server archive.
edit(top,
     """                        "save" to "Сохранить",
""",
     """                        "save" to "Скопировать загруженную переписку",
""")

# Validate the final generated menu and the complete screen -> route -> ViewModel wiring.
top_output = (root / top).read_text(encoding="utf-8")
container_output = (root / container).read_text(encoding="utf-8")
screen_output = (root / screen).read_text(encoding="utf-8")
route_output = (root / historyRoute).read_text(encoding="utf-8")
interface_output = (root / historyInterface).read_text(encoding="utf-8")
impl_output = (root / historyImpl).read_text(encoding="utf-8")
for relative, source in ((historyInterface, interface_output), (historyImpl, impl_output), (historyRoute, route_output), (screen, screen_output)):
    if "onToggleConversationNotificationsClicked" not in source:
        raise RuntimeError(f"{relative}: conversation notification action is not fully wired")
if "accountUseCase.setSilenceMode(" not in impl_output:
    raise RuntimeError(f"{historyImpl}: conversation notification action must use the existing AccountUseCase")
if "timeSeconds = if (notificationsDisabled) 0 else -1" not in impl_output:
    raise RuntimeError(f"{historyImpl}: mute/unmute must use the supported silence-mode values")
navigation_output = (root / historyNavigation).read_text(encoding="utf-8")
menu_start = top_output.find("                    listOf(")
menu_end = top_output.find("                    ).forEach", menu_start)
if menu_start < 0 or menu_end < 0:
    raise RuntimeError(f"{top}: final conversation menu block is missing")
menu_block = top_output[menu_start:menu_end]
menu_keys = re.findall(r'"([a-z_]+)"\s+to\s+"', menu_block)
if len(menu_keys) != 11 or len(set(menu_keys)) != 11:
    raise RuntimeError(f"{top}: expected exactly 11 unique menu actions, got {menu_keys}")
expected_menu_keys = {
    "toggle_pin", "delete_conversation", "save", "search", "date_search",
    "materials", "screenshot", "wallpaper", "mute", "beginning", "mark_read"
}
if set(menu_keys) != expected_menu_keys:
    raise RuntimeError(f"{top}: unexpected 11-item menu actions: {menu_keys}")
if 'onChatMenuAction("archive_conversation")' not in top_output:
    raise RuntimeError(f"{top}: archive action is not available from the toolbar")
handler_keys = set(re.findall(r'^\s*"([a-z_]+)"\s*->', screen_output, re.MULTILINE))
missing_handlers = sorted(set(menu_keys) - handler_keys)
if missing_handlers:
    raise RuntimeError(f"{screen}: menu actions have no real handler: {missing_handlers}")
if "onChatMenuAction = onChatMenuAction," not in container_output:
    raise RuntimeError(f"{container}: menu callback is not forwarded to the top bar")
if "onSearchClicked = onSearchClicked," not in container_output or "onSearchClicked" not in top_output:
    raise RuntimeError(f"{container}: search callback is not forwarded to the top bar")
if "onSearchClicked = {" not in screen_output or "onClick = onSearchClicked" not in top_output:
    raise RuntimeError(f"{screen}: the toolbar search icon is not connected to search state")
if not search_icon_path.is_file():
    raise RuntimeError("The chat search toolbar vector resource was not generated")
if "onChatMenuAction = { action ->" not in screen_output:
    raise RuntimeError(f"{screen}: menu callback is not connected to screen actions")
menu_callback_start = screen_output.find("onChatMenuAction = { action ->")
menu_callback_end = screen_output.find("\\n                },", menu_callback_start)
if menu_callback_end < 0:
    raise RuntimeError(f"{screen}: cannot isolate the actual chat menu callback")
menu_callback_output = screen_output[menu_callback_start:menu_callback_end]
for action, handler in (
    ("toggle_pin", "onToggleConversationPinClicked()"),
    ("mark_read", "onMarkConversationReadClicked()"),
    ("archive_conversation", "onArchiveConversationClicked()"),
):
    if f'"{action}" -> {handler}' not in menu_callback_output:
        raise RuntimeError(f"{screen}: menu action {action} is not routed to {handler}")
for callback in (
    "onDeleteConversationClicked",
    "onMarkConversationReadClicked",
    "onArchiveConversationClicked",
    "onToggleConversationPinClicked"
):
    if callback not in screen_output or f"{callback} = viewModel::{callback}" not in route_output:
        raise RuntimeError(f"{callback}: screen/route callback wiring is incomplete")
    if f"fun {callback}()" not in interface_output or f"override fun {callback}()" not in impl_output:
        raise RuntimeError(f"{callback}: ViewModel contract or implementation is missing")
if "convoUseCase.delete(screenState.value.convoId)" not in impl_output:
    raise RuntimeError(f"{historyImpl}: delete confirmation is not connected to the existing conversation delete use case.")
if "convoUseCase.changePinState(" not in impl_output or "pin = !convo.isPinned()" not in impl_output:
    raise RuntimeError(f"{historyImpl}: pin/unpin is not connected to the existing conversation state.")
if "convoUseCase.changeArchivedState(" not in impl_output:
    raise RuntimeError(f"{historyImpl}: archive/unarchive is not connected to the existing conversation state.")
if "MessageNavigation.Back ->" not in route_output or "object Back : MessageNavigation()" not in navigation_output:
    raise RuntimeError("Conversation back navigation is not exhaustive")
if "onDeleteConversationClicked()" not in screen_output or "Text(\"Удалить\"" not in screen_output:
    raise RuntimeError(f"{screen}: delete confirmation must invoke the real conversation deletion action.")
if "В существующем MessagesUseCase нет операции удаления" in screen_output:
    raise RuntimeError(f"{screen}: stale informational-only delete dialog is still present.")
if "Закрыть поиск" not in screen_output or "Показано результатов:" not in screen_output:
    raise RuntimeError(f"{screen}: search overlay must expose close and result-count controls")
if "messagesUseCase.markAsRead(" not in impl_output or "inReadCmId = maxOf(old.convo.inReadCmId, convo.lastCmId)" not in impl_output:
    raise RuntimeError(f"{historyImpl}: mark-read action does not update the current user's read markers")
if "outRead = if (lastMessage?.isOut" in impl_output:
    raise RuntimeError(f"{historyImpl}: mark-read action must not advance the peer's read marker")
pin_start = impl_output.find("override fun onToggleConversationPinClicked()")
pin_end = impl_output.find("\n    override fun ", pin_start + 1)
pin_handler = impl_output[pin_start:pin_end if pin_end >= 0 else len(impl_output)]
if "MessageNavigation.Back" in pin_handler:
    raise RuntimeError(f"{historyImpl}: pin/unpin must not navigate away from the open chat.")
if "loadConvo()" not in pin_handler:
    raise RuntimeError(f"{historyImpl}: pin/unpin must refresh the conversation state after success.")
# ImmutableList intentionally exposes a .values List property; both it and Collection operations are valid.
print("YAGODKA chat menu verified: 11 actions, closeable search, read markers and complete screen/route/ViewModel wiring.")

