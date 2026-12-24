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
    "import androidx.compose.runtime.DisposableEffect\n",
    "import androidx.lifecycle.Lifecycle\n",
    "import androidx.lifecycle.LifecycleEventObserver\n",
    "import androidx.lifecycle.compose.LocalLifecycleOwner\n",
):
    add_import(line)

replace_once(
    "    LaunchedEffect(paginationConditionMet) {\n",
    "    LaunchedEffect(paginationConditionMet, screenState.isLoading, screenState.isPaginating, screenState.error) {\n",
    "pagination completion re-triggers near-end loading"
)

replace_once(
    "        if (paginationConditionMet && !screenState.isPaginating) {\n",
    "        if (paginationConditionMet && !screenState.isLoading && !screenState.isPaginating && screenState.error == null) {\n",
    "pagination errors must stop automatic retry loops"
)

replace_once(
    "            screenState.error != null -> {\n",
    "            screenState.error != null && screenState.convos.isEmpty() -> {\n",
    "keep loaded conversations visible when an operation or pagination fails"
)

# Keep action/pagination failures visible without replacing the loaded list.
replace_once(
    "                ) {\n                    ConvosList(\n",
    """                ) {
                    if (screenState.error != null && screenState.convos.isNotEmpty()) {
                        VkErrorView(
                            modifier = Modifier.fillMaxWidth().height(240.dp),
                            baseError = screenState.error,
                            onButtonClick = { handleIntent(ConvoIntent.ErrorActionButtonClick) }
                        )
                    }
                    ConvosList(
""",
    "inline error state for an already loaded conversation list"
)

replace_once(
    "                        }.fillMaxSize(),\n",
    "                        }.fillMaxSize().padding(top = if (screenState.error != null && screenState.convos.isNotEmpty()) 240.dp else 0.dp),\n",
    "reserve space for the inline conversation error state"
)

state_anchor = "    val maxLines = if (currentTheme.enableMultiline) 2 else 1\n"
if source.count(state_anchor) != 1:
    raise RuntimeError(f"{relative}: conversation search state anchor missing or ambiguous")
state_block = state_anchor
if "var conversationSearchVisible by remember" not in source:
    state_block += '    var conversationSearchVisible by remember { mutableStateOf(false) }\n'
if "var searchQuery by remember" not in source:
    state_block += '    var searchQuery by remember { mutableStateOf("") }\n'
source = source.replace(state_anchor, state_block, 1)

replace_once(
    "    val networkState = LocalNetworkState.current\n",
    """    val networkState = LocalNetworkState.current
    val lifecycleOwner = LocalLifecycleOwner.current
    var hasObservedFirstResume by remember { mutableStateOf(false) }

    // Refresh both active and archived lists after returning from MessagesHistory.
    DisposableEffect(lifecycleOwner, isArchive) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) {
                if (hasObservedFirstResume) {
                    handleIntent(ConvoIntent.Refresh)
                } else {
                    hasObservedFirstResume = true
                }
            }
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }


""",
    "refresh conversations when the chat destination returns to the foreground"
)
if "val filteredConvos = remember(" not in source:
    raise RuntimeError("Conversation organizer filter is missing while adding lifecycle refresh.")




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
                                    if (!conversationSearchVisible) searchQuery = ""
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
    """                AnimatedVisibility(conversationSearchVisible && !isArchive) {
                    OutlinedTextField(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                        value = searchQuery,
                        onValueChange = { searchQuery = it },
                        singleLine = true,
                        placeholder = { Text("Поиск по диалогам") },
                        trailingIcon = {
                            if (searchQuery.isNotEmpty()) {
                                TextButton(onClick = { searchQuery = "" }) { Text("Очистить") }
                            }
                        },
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedContainerColor = Color(0x08FFFFFF),
                            unfocusedContainerColor = Color(0x08FFFFFF),
                            focusedBorderColor = Color(0xFFFF8CDC),
                            unfocusedBorderColor = Color(0x29FF8CDC),
                            cursorColor = Color(0xFFFF8CDC)
                        )
                    )
                }

                val showHorizontalProgressBar by remember(screenState) {""",
    "visible local conversation search field"
)

replace_once(
    "                            text = stringResource(\n",
    "                            text = if (networkState != NetworkState.DISCONNECTED && !screenState.isLoading && !isArchive) \"Сообщения\" else stringResource(\n",
    "messages list title"
)

# The local organizer stage may already have rewritten the list source.
# Patch only the ConvosList argument and remain safe when it is already applied.
import re
convos_list_start = source.find("                    ConvosList(")
if convos_list_start < 0:
    raise RuntimeError(f"{relative}: ConvosList invocation not found")
convos_list_end = source.find("\n                    )", convos_list_start)
if convos_list_end < 0:
    raise RuntimeError(f"{relative}: ConvosList invocation end not found")
convos_list_block = source[convos_list_start:convos_list_end]
if "convos = filteredConvos," not in convos_list_block:
    updated_block, replacements = re.subn(
        r"(?m)^(\s*convos\s*=\s*)[^,\n]+,",
        r"\1filteredConvos,",
        convos_list_block
    )
    if replacements != 1:
        raise RuntimeError(
            f"{relative}: expected one ConvosList convos argument, found {replacements}"
        )
    source = source[:convos_list_start] + updated_block + source[convos_list_end:]

empty_state_old = """                    if (screenState.convos.isEmpty()) {
                        NoItemsView(
                            buttonText = stringResource(R.string.action_refresh),
                            onButtonClick = { handleIntent(ConvoIntent.Refresh) }
                        )
                    }"""
empty_state_new = """                    if (filteredConvos.isEmpty() && screenState.error == null) {
                        NoItemsView(
                            customText = if (searchQuery.isNotBlank()) "Ничего не найдено среди загруженных диалогов" else null,
                            buttonText = when {
                                searchQuery.isNotBlank() && screenState.canPaginate && screenState.isPaginating -> "Загружаем…"
                                searchQuery.isNotBlank() && screenState.canPaginate -> "Загрузить ещё"
                                searchQuery.isNotBlank() -> "Сбросить фильтры"
                                else -> stringResource(R.string.action_refresh)
                            },
                            onButtonClick = {
                                when {
                                    searchQuery.isNotBlank() && screenState.canPaginate && !screenState.isPaginating ->
                                        handleIntent(ConvoIntent.PaginationConditionsMet)
                                    searchQuery.isNotBlank() && !screenState.canPaginate -> searchQuery = ""
                                    searchQuery.isBlank() -> handleIntent(ConvoIntent.Refresh)
                                }
                            }
                        )
                    }"""
if source.count(empty_state_old) == 1:
    source = source.replace(empty_state_old, empty_state_new, 1)
elif "filteredConvos.isEmpty() && screenState.error == null" not in source:
    # Some earlier UI stages may have reshaped the original empty-state block.
    # Attach the filtered-empty state to the actual ConvosList invocation instead
    # of depending on the exact NoItemsView formatting.
    call_start = source.find("                    ConvosList(")
    if call_start < 0:
        raise RuntimeError(f"{relative}: ConvosList invocation missing for filtered-empty state")
    open_paren = source.find("(", call_start)
    depth = 0
    in_string = False
    escaped = False
    call_end = -1
    for index in range(open_paren, len(source)):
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
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                call_end = index
                break
    if call_end < 0:
        raise RuntimeError(f"{relative}: could not match ConvosList invocation")
    filtered_empty_ui = """
                    
                    if (filteredConvos.isEmpty() && screenState.error == null && screenState.convos.isNotEmpty()) {
                        NoItemsView(
                            customText = if (searchQuery.isNotBlank()) "Ничего не найдено среди загруженных диалогов" else null,
                            buttonText = when {
                                searchQuery.isNotBlank() && screenState.canPaginate && screenState.isPaginating -> "Загружаем…"
                                searchQuery.isNotBlank() && screenState.canPaginate -> "Загрузить ещё"
                                searchQuery.isNotBlank() -> "Сбросить фильтры"
                                else -> stringResource(R.string.action_refresh)
                            },
                            onButtonClick = {
                                when {
                                    searchQuery.isNotBlank() && screenState.canPaginate && !screenState.isPaginating ->
                                        handleIntent(ConvoIntent.PaginationConditionsMet)
                                    searchQuery.isNotBlank() && !screenState.canPaginate -> searchQuery = ""
                                    searchQuery.isBlank() -> handleIntent(ConvoIntent.Refresh)
                                }
                            }
                        )
                    }"""
    source = source[:call_end + 1] + filtered_empty_ui + source[call_end + 1:]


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
    "conversationSearchVisible", "searchQuery",
    "convo.title.contains(searchQuery, ignoreCase = true)",
    "convo.message.text.contains(searchQuery, ignoreCase = true)",
    "convos = filteredConvos", 'Text("⌕"', "ConvoIntent.CreateChatClick",
    "OutlinedTextField", "filteredConvos.isEmpty()"
):
    if required not in source:
        raise RuntimeError(f"Conversation header/search is missing: {required}")
if source.count("val filteredConvos") != 1:
    raise RuntimeError("Conversation list must reuse the existing organizer filter exactly once.")

lines = source.splitlines()
for line_number, line in enumerate(lines, 1):
    if "val filteredConvos" in line:
        start = max(1, line_number - 3)
        end = min(len(lines), line_number + 14)
        print(f"CONVOS_FILTER_BLOCK_{line_number}:")
        print("\n".join(f"{n}: {lines[n - 1]}" for n in range(start, end + 1)))

path.write_text(source, encoding="utf-8")

# Keep the existing Kate-style long-press action sheet, but surface failures from
# real VK operations instead of silently swallowing them.
viewmodel_relative = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt"
viewmodel_path = root / viewmodel_relative
viewmodel = viewmodel_path.read_text(encoding="utf-8")

# EventListener is explicitly Unit-returning. Keep that contract at the
# registration boundary and intentionally discard any Job returned by a
# handler implementation; listenValue jobs continue running in viewModelScope.
for event_method, handler_name in (
    ("onMessageNew", "handleNewMessage"),
    ("onMessageEdit", "handleEditedMessage"),
    ("onMessageIncomingRead", "handleReadIncomingMessage"),
    ("onMessageOutgoingRead", "handleReadOutgoingMessage"),
    ("onInteraction", "handleInteraction"),
    ("onChatMajorChange", "handleChatMajorChanged"),
    ("onChatMinorChange", "handleChatMinorChanged"),
    ("onChatClear", "handleChatClearing"),
    ("onChatArchive", "handleChatArchived"),
):
    old_listener = f"eventsHandler.{event_method}(::{handler_name})"
    new_listener = (
        f"eventsHandler.{event_method} {{ event -> "
        f"{handler_name}(event); Unit }}"
    )
    if old_listener in viewmodel:
        viewmodel = viewmodel.replace(old_listener, new_listener, 1)
    elif new_listener not in viewmodel:
        raise RuntimeError(
            f"{viewmodel_relative}: missing or duplicate {event_method} listener"
        )

# Long Poll callbacks are Unit-returning listeners. Several callbacks end in
# listenValue(...), whose return value is a Job; make the contract explicit.
for handler_name in (
    "handleNewMessage",
    "handleEditedMessage",
    "handleReadIncomingMessage",
    "handleReadOutgoingMessage",
    "handleInteraction",
    "handleChatMajorChanged",
    "handleChatMinorChanged",
    "handleChatClearing",
    "handleChatArchived",
):
    handler_pattern = re.compile(
        rf"(?m)^(    private fun {handler_name}\([^\n]*\)) \{{"
    )
    viewmodel, replacements = handler_pattern.subn(r"\1: Unit {", viewmodel, count=1)
    if replacements != 1:
        raise RuntimeError(f"{viewmodel_relative}: expected one {handler_name} declaration, found {replacements}")


def replace_function_error(function_name: str) -> None:
    global viewmodel
    start = viewmodel.find(f"    private fun {function_name}(")
    if start < 0:
        raise RuntimeError(f"{viewmodel_relative}: missing {function_name}")
    next_function = viewmodel.find("\n    private fun ", start + 1)
    end = next_function if next_function >= 0 else len(viewmodel)
    block = viewmodel[start:end]
    old = "error = {},"
    replacement = "error = { error -> screenState.updateValue { copy(error = VkUtils.parseError(error)) } },"
    if block.count(old) == 1:
        block = block.replace(old, replacement, 1)
    elif block.count(replacement) != 1:
        raise RuntimeError(
            f"{viewmodel_relative}: expected one swallowed or already surfaced error in {function_name}, "
            f"found swallowed={block.count(old)}, surfaced={block.count(replacement)}"
        )
    viewmodel = viewmodel[:start] + block + viewmodel[end:]


for operation in ("deleteConvo", "pinConvo", "archiveConvo", "readConvo", "handleNewMessage"):
    replace_function_error(operation)

read_start = viewmodel.find("    private fun readConvo(")
read_end = viewmodel.find("\n    private fun ", read_start + 1)
if read_start < 0 or read_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: readConvo boundaries not found")
read_handler = viewmodel[read_start:read_end]
read_success = "                success = {\n"
if read_handler.count(read_success) != 1:
    raise RuntimeError(f"{viewmodel_relative}: readConvo success callback mismatch")
read_handler = read_handler.replace(
    read_success,
    read_success + "                    screenState.updateValue { copy(error = null) }\n",
    1
)
viewmodel = viewmodel[:read_start] + read_handler + viewmodel[read_end:]

# Prevent rapid repeated actions from launching concurrent mutations for
# the same conversation. Release the lock on both success and failure.
convo_lock_anchor = "    private val convos: MutableList<VkConvo> = mutableListOf()\n"
convo_lock_property = "    private val pendingConvoOperations = mutableSetOf<Long>()\n"
convo_refresh_property = "    private var convosRefreshGeneration = 0L\n"
convo_pagination_property = "    private var paginationRequestInFlight = false\n"
convo_preview_property = "    private val convoPreviewEventGenerations = mutableMapOf<Long, Long>()\n"
if viewmodel.count(convo_lock_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: conversation list property anchor missing or ambiguous")
if convo_lock_property.strip() not in viewmodel:
    viewmodel = viewmodel.replace(convo_lock_anchor, convo_lock_anchor + convo_lock_property, 1)
if convo_refresh_property.strip() not in viewmodel:
    viewmodel = viewmodel.replace(convo_lock_anchor, convo_lock_anchor + convo_refresh_property, 1)
if convo_pagination_property.strip() not in viewmodel:
    viewmodel = viewmodel.replace(convo_lock_anchor, convo_lock_anchor + convo_pagination_property, 1)
if convo_preview_property.strip() not in viewmodel:
    viewmodel = viewmodel.replace(convo_lock_anchor, convo_lock_anchor + convo_preview_property, 1)


def guard_convo_operation(function_name: str, signature: str) -> None:
    global viewmodel
    start = viewmodel.find(f"    private fun {function_name}(")
    end = viewmodel.find("\n    private fun ", start + 1)
    if start < 0 or end < 0:
        raise RuntimeError(f"{viewmodel_relative}: {function_name} boundaries not found")
    block = viewmodel[start:end]
    guard = signature + "        if (!pendingConvoOperations.add(peerId)) return\n        "
    if block.count(signature) != 1:
        raise RuntimeError(f"{viewmodel_relative}: {function_name} signature mismatch")
    if "pendingConvoOperations.add(peerId)" not in block:
        block = block.replace(signature, guard, 1)
    error_line = "error = { error -> screenState.updateValue { copy(error = VkUtils.parseError(error)) } },"
    if block.count(error_line) != 1:
        raise RuntimeError(f"{viewmodel_relative}: {function_name} error callback mismatch")
    block = block.replace(
        error_line,
        "error = { error -> pendingConvoOperations.remove(peerId); screenState.updateValue { copy(error = VkUtils.parseError(error)) } },",
        1
    )
    success_anchor = "success = {\n"
    if block.count(success_anchor) != 1:
        raise RuntimeError(f"{viewmodel_relative}: {function_name} success callback mismatch")
    block = block.replace(
        success_anchor,
        success_anchor + "                    pendingConvoOperations.remove(peerId)\n                    screenState.updateValue { copy(error = null) }\n",
        1
    )
    viewmodel = viewmodel[:start] + block + viewmodel[end:]


guard_convo_operation("deleteConvo", "    private fun deleteConvo(peerId: Long) {\n")
guard_convo_operation("pinConvo", "    private fun pinConvo(peerId: Long, pin: Boolean) {\n")
guard_convo_operation("archiveConvo", "    private fun archiveConvo(peerId: Long, archive: Boolean) {\n")

# Long Poll may apply a pin/unpin before the corresponding request returns.
# Do not synthesize the same majorId transition twice.
pin_anchor = """                        handleChatMajorChanged(
                            LongPollParsedEvent.ChatMajorChanged(
                                peerId = peerId,
                                majorId = if (pin) {
                                    pinnedConvosCount.plus(1) * 16
                                } else {
                                    0
                                }
                            )
                        )"""
pin_replacement = """                        val currentConvo = convos.firstOrNull { it.id == peerId }
                        val alreadyAppliedByLongPoll = currentConvo?.let {
                            (it.majorId > 0) == pin
                        } ?: false
                        if (!alreadyAppliedByLongPoll) {
                            handleChatMajorChanged(
                                LongPollParsedEvent.ChatMajorChanged(
                                    peerId = peerId,
                                    majorId = if (pin) {
                                        pinnedConvosCount.plus(1) * 16
                                    } else {
                                        0
                                    }
                                )
                            )
                        }"""
if viewmodel.count(pin_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: pin response/Long Poll race anchor mismatch")
viewmodel = viewmodel.replace(pin_anchor, pin_replacement, 1)


# A first-page refresh may finish after Long Poll has changed or removed
# conversations. Merge only fields changed since the request began.
load_start = viewmodel.find("    private fun loadConvos(")
load_end = viewmodel.find("\n    private fun ", load_start + 1)
if load_start < 0 or load_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: loadConvos boundaries not found")
load_handler = viewmodel[load_start:load_end]
listener_anchor = ").listenValue(viewModelScope) { state ->\n"
if load_handler.count(listener_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: loadConvos listener anchor mismatch")
load_handler = load_handler.replace(
    listener_anchor,
    listener_anchor + "            if (requestGeneration != convosRefreshGeneration) return@listenValue\n",
    1
)
load_success_anchor = "                success = { response ->\n"
if load_handler.count(load_success_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: loadConvos success callback mismatch")
load_handler = load_handler.replace(
    load_success_anchor,
    load_success_anchor + "                    screenState.updateValue { copy(error = null) }\n                    refreshAfterPagination = offset > 0 && convosAtRequest.keys.toSet() != convos.map { it.id }.toSet()\n",
    1
)
load_call = "        convoUseCase.getConvos(\n"
load_generation = """        val requestGeneration = if (offset == 0) {
            convosRefreshGeneration += 1
            paginationRequestInFlight = false
            convosRefreshGeneration
        } else {
            if (paginationRequestInFlight) return
            paginationRequestInFlight = true
            convosRefreshGeneration
        }
"""
if "val requestGeneration = if (offset == 0)" not in load_handler:
    load_handler = load_handler.replace(
        load_call,
        load_generation + load_call,
        1
    )
if load_handler.count(load_call) != 1:
    raise RuntimeError(f"{viewmodel_relative}: loadConvos request anchor mismatch")
if "val convosAtRequest = convos.associateBy { it.id }" not in load_handler:
    load_handler = load_handler.replace(
        load_call,
        "        var refreshAfterPagination = false\n        val convosAtRequest = convos.associateBy { it.id }\n" + load_call,
        1
    )
old_store_convos = "convoUseCase.storeConvos(response)"
new_store_convos = "convoUseCase.storeConvos(newConvos)"
if load_handler.count(old_store_convos) != 1:
    raise RuntimeError(f"{viewmodel_relative}: conversation cache write anchor mismatch")
load_handler = load_handler.replace(old_store_convos, new_store_convos, 1)
old_load_merge = """                    val newConvos = if (offset == 0) {
                        response
                    } else {
                        convos.plus(response)
                    }"""
new_load_merge = """                    val newConvos = if (offset == 0) {
                        val currentConvos = convos.associateBy { it.id }
                        val responseIds = response.map { it.id }.toSet()
                        val mergedResponse = response.mapNotNull { serverConvo ->
                            val previous = convosAtRequest[serverConvo.id]
                            val current = currentConvos[serverConvo.id]
                            when {
                                // A conversation removed while loading must not reappear.
                                previous != null && current == null -> null
                                // A Long Poll lookup may have inserted this peer after refresh began.
                                previous == null && current != null -> current
                                previous == null || current == null || current == previous -> serverConvo
                                else -> serverConvo.copy(
                                    lastMessage = if (current.lastCmId != previous.lastCmId || current.lastMessage != previous.lastMessage || current.lastMessageId != previous.lastMessageId) current.lastMessage else serverConvo.lastMessage,
                                    lastMessageId = if (current.lastCmId != previous.lastCmId || current.lastMessage != previous.lastMessage || current.lastMessageId != previous.lastMessageId) current.lastMessageId else serverConvo.lastMessageId,
                                    lastCmId = if (current.lastCmId != previous.lastCmId) current.lastCmId else serverConvo.lastCmId,
                                    inReadCmId = if (current.inReadCmId != previous.inReadCmId) maxOf(serverConvo.inReadCmId, current.inReadCmId) else serverConvo.inReadCmId,
                                    outReadCmId = if (current.outReadCmId != previous.outReadCmId) maxOf(serverConvo.outReadCmId, current.outReadCmId) else serverConvo.outReadCmId,
                                    inRead = if (current.inRead != previous.inRead) current.inRead else serverConvo.inRead,
                                    unreadCount = if (current.lastCmId > previous.lastCmId || current.inReadCmId != previous.inReadCmId || current.outReadCmId != previous.outReadCmId || current.unreadCount != previous.unreadCount) current.unreadCount else serverConvo.unreadCount,
                                    majorId = if (current.majorId != previous.majorId) current.majorId else serverConvo.majorId,
                                    isArchived = if (current.isArchived != previous.isArchived) current.isArchived else serverConvo.isArchived,
                                    interactionType = if (current.interactionType != previous.interactionType) current.interactionType else serverConvo.interactionType,
                                    interactionIds = if (current.interactionIds != previous.interactionIds) current.interactionIds else serverConvo.interactionIds
                                )
                            }
                        }
                        val arrivedDuringLoad = currentConvos.values.filter {
                            it.id !in convosAtRequest && it.id !in responseIds
                        }
                        mergedResponse + arrivedDuringLoad
                    } else {
                        // Long Poll can shift offset-based pages while pagination is in flight.
                        // Keep live rows, do not resurrect peers removed since the request began,
                        // and reapply majorId ordering after appending the new page.
                        val existingIds = convos.map { it.id }.toSet()
                        val currentIds = existingIds
                        val pageConvos = response.filterNot { pageConvo ->
                            pageConvo.id in existingIds ||
                                (pageConvo.id in convosAtRequest && pageConvo.id !in currentIds)
                        }
                        (convos + pageConvos).sorted()
                    }"""
if load_handler.count(old_load_merge) != 1:
    raise RuntimeError(f"{viewmodel_relative}: loadConvos merge block mismatch")
load_handler = load_handler.replace(old_load_merge, new_load_merge, 1)
pagination_release_anchor = "            screenState.setValue { old ->\n"
if load_handler.count(pagination_release_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: pagination completion anchor mismatch")
load_handler = load_handler.replace(
    pagination_release_anchor,
    """            val restartFromFirstPage = offset > 0 && !state.isLoading() && refreshAfterPagination && requestGeneration == convosRefreshGeneration\n            if (offset > 0 && !state.isLoading()) paginationRequestInFlight = false\n""" + pagination_release_anchor + """            if (restartFromFirstPage) {\n                refreshAfterPagination = false\n                loadConvos(offset = 0)\n            }\n""",
    1
)
viewmodel = viewmodel[:load_start] + load_handler + viewmodel[load_end:]

# Long Poll can deliver events out of order. Guard both the existing-dialog
# update and the async lookup path so an older event cannot roll the preview
# backwards or overwrite changes received while the lookup was running.
preview_generation_helper = """    private fun nextConvoPreviewGeneration(peerId: Long): Long {
        val nextGeneration = (convoPreviewEventGenerations[peerId] ?: 0L) + 1L
        convoPreviewEventGenerations[peerId] = nextGeneration
        return nextGeneration
    }

"""
if viewmodel.count("    private fun handleNewMessage(") != 1:
    raise RuntimeError(f"{viewmodel_relative}: preview generation helper anchor mismatch")
viewmodel = viewmodel.replace(
    "    private fun handleNewMessage(",
    preview_generation_helper + "    private fun handleNewMessage(",
    1
)

new_message_start = viewmodel.find("    private fun handleNewMessage(")
new_message_end = viewmodel.find("\n    private fun handleEditedMessage(", new_message_start + 1)
if new_message_start < 0 or new_message_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: new-message handler boundaries not found")
new_message_handler = viewmodel[new_message_start:new_message_end]
old_existing_message = """        } else {
            val convo = newConvos[convoIndex]
            var newConvo = convo.copy(
                lastMessage = message,
                lastMessageId = message.id,
                lastCmId = message.cmId,
                unreadCount = if (message.isOut) convo.unreadCount
                else convo.unreadCount + 1
            )"""
new_existing_message = """        } else {
            val convo = newConvos[convoIndex]
            // Out-of-order Long Poll delivery must not roll the preview backwards.
            if (message.cmId <= convo.lastCmId) return
            var newConvo = convo.copy(
                lastMessage = message,
                lastMessageId = message.id,
                lastCmId = message.cmId,
                unreadCount = if (message.isOut) convo.unreadCount
                else convo.unreadCount + 1
            )"""
if new_message_handler.count(old_existing_message) != 1:
    raise RuntimeError(f"{viewmodel_relative}: existing conversation message update anchor mismatch")
new_message_handler = new_message_handler.replace(old_existing_message, new_existing_message, 1)
new_message_handler = new_message_handler.replace(
    "error = { error -> screenState.updateValue { copy(error = VkUtils.parseError(error)) } },",
    """error = { error ->
                        if (convoPreviewEventGenerations[message.peerId] == previewGeneration) {
                            screenState.updateValue { copy(error = VkUtils.parseError(error)) }
                        }
                    },""",
    1
)
new_message_handler = new_message_handler.replace(
    "            if (message.cmId <= convo.lastCmId) return\n",
    "            if (message.cmId <= convo.lastCmId) return\n            nextConvoPreviewGeneration(message.peerId)\n",
    1
)
new_message_handler = new_message_handler.replace(
    "            if (event.inArchive != (filter == ConvosFilter.ARCHIVE)) return\n",
    "            if (event.inArchive != (filter == ConvosFilter.ARCHIVE)) return\n            val previewGeneration = nextConvoPreviewGeneration(message.peerId)\n",
    1
)
new_async_success = """                    success = { response ->
                        if (convoPreviewEventGenerations[message.peerId] != previewGeneration) return@processState
                        // Re-read the live list: another Long Poll event may have arrived
                        // while this network request was in flight.
                        val currentConvo = convos.firstOrNull { it.id == message.peerId }
                        if (currentConvo != null) {
                            if (currentConvo.lastCmId >= message.cmId) return@processState
                            val current = convos.toMutableList()
                            val index = current.indexOfFirstOrNull { it.id == message.peerId }
                                ?: return@processState
                            current[index] = current[index].copy(
                                lastMessage = message,
                                lastMessageId = message.id,
                                lastCmId = message.cmId
                            )
                            replaceConvos(current.sorted())
                            syncUiConvos()
                        } else {
                            val loadedConvo = response.firstOrNull() ?: return@processState
                            val convo = loadedConvo.copy(
                                lastMessage = message,
                                lastMessageId = message.id,
                                lastCmId = message.cmId
                            )
                            val current = convos.toMutableList()
                            current.add(pinnedConvosCount, convo)
                            replaceConvos(current.sorted())
                            syncUiConvos()
                        }
                    }"""
async_success_pattern = re.compile(
    r"(?m)^                    success = \{ response ->\n.*?^                    \}",
    re.DOTALL
)
async_success_matches = list(async_success_pattern.finditer(new_message_handler))
if len(async_success_matches) != 1:
    raise RuntimeError(
        f"{viewmodel_relative}: expected one async new-conversation success callback, found {len(async_success_matches)}"
    )
new_message_handler = async_success_pattern.sub(
    lambda _: new_async_success,
    new_message_handler,
    count=1
)
viewmodel = viewmodel[:new_message_start] + new_message_handler + viewmodel[new_message_end:]

# Keep the preview bound to the actual last message and refresh it when that
# message is deleted. Both events are already delivered by the existing Long Poll.
edited_listener = "        eventsHandler.onMessageEdit { event -> handleEditedMessage(event); Unit }\n"
if viewmodel.count(edited_listener) != 1:
    raise RuntimeError(f"{viewmodel_relative}: message edit listener anchor missing or ambiguous")
viewmodel = viewmodel.replace(
    edited_listener,
    edited_listener + "        eventsHandler.onMessageDelete(::handleDeletedMessage)\n",
    1
)

edited_start = viewmodel.find("    private fun handleEditedMessage(")
edited_end = viewmodel.find("\n    private fun handleReadIncomingMessage(", edited_start + 1)
if edited_start < 0 or edited_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: edited-message handler boundaries not found")
edited_handler = viewmodel[edited_start:edited_end]
old_edited_body = """        val convoIndex = newConvos.indexOfFirstOrNull { it.id == message.peerId }
        if (convoIndex == null) { // диалога нет в списке
            //  pizdets
        } else {
            val convo = newConvos[convoIndex]
            newConvos[convoIndex] = convo.copy(
                lastMessage = message,
                lastMessageId = message.id,
                lastCmId = message.cmId
            )

            replaceConvos(newConvos)
            syncUiConvos()
        }"""
new_edited_body = """        val convoIndex = newConvos.indexOfFirstOrNull { it.id == message.peerId }
        if (convoIndex != null) {
            val convo = newConvos[convoIndex]
            // Editing an older message must never replace the conversation preview.
            if (convo.lastMessageId == message.id || convo.lastCmId == message.cmId) {
                nextConvoPreviewGeneration(message.peerId)
                newConvos[convoIndex] = convo.copy(
                    lastMessage = message,
                    lastMessageId = message.id,
                    lastCmId = message.cmId
                )

                replaceConvos(newConvos)
                syncUiConvos()
            }
        }"""
if edited_handler.count(old_edited_body) != 1:
    raise RuntimeError(f"{viewmodel_relative}: edited-message body anchor mismatch")
edited_handler = edited_handler.replace(old_edited_body, new_edited_body, 1)
viewmodel = viewmodel[:edited_start] + edited_handler + viewmodel[edited_end:]

delete_anchor = "\n    private fun handleReadIncomingMessage("
delete_handler = """
    private fun handleDeletedMessage(event: LongPollParsedEvent.MessageDeleted) {
        val convo = convos.firstOrNull { it.id == event.peerId } ?: return
        // A deletion of an older message does not affect the list preview.
        if (convo.lastCmId != event.cmId) return
        val refreshGeneration = nextConvoPreviewGeneration(event.peerId)

        loadConvosByIdUseCase(
            peerIds = listOf(event.peerId),
            extended = true,
            fields = VkConstants.ALL_FIELDS
        ).listenValue(viewModelScope) { state ->
            state.processState(
                error = { error ->
                    if (convoPreviewEventGenerations[event.peerId] == refreshGeneration) {
                        screenState.updateValue { copy(error = VkUtils.parseError(error)) }
                    }
                },
                success = { response ->
                    if (convoPreviewEventGenerations[event.peerId] != refreshGeneration) return@processState
                    val currentConvo = convos.firstOrNull { it.id == event.peerId } ?: return@processState
                    // A newer Long Poll message may arrive while the refresh is in flight.
                    if (currentConvo.lastCmId > event.cmId) return@processState

                    val refreshedConvo = response.firstOrNull()?.takeUnless { it.lastCmId == event.cmId }
                    val updatedConvo = refreshedConvo?.copy(
                        inRead = currentConvo.inRead,
                        outRead = currentConvo.outRead,
                        inReadCmId = currentConvo.inReadCmId,
                        outReadCmId = currentConvo.outReadCmId,
                        unreadCount = currentConvo.unreadCount,
                        majorId = currentConvo.majorId,
                        minorId = currentConvo.minorId,
                        pinnedMessageId = currentConvo.pinnedMessageId,
                        isCallInProgress = currentConvo.isCallInProgress,
                        isPhantom = currentConvo.isPhantom,
                        isArchived = currentConvo.isArchived,
                        interactionType = currentConvo.interactionType,
                        interactionIds = currentConvo.interactionIds
                    ) ?: currentConvo.copy(
                        lastMessage = null,
                        lastMessageId = null,
                        lastCmId = 0
                    )
                    val newConvos = convos.toMutableList()
                    val index = newConvos.indexOfFirstOrNull { it.id == event.peerId }
                    if (index != null) {
                        newConvos[index] = updatedConvo
                        replaceConvos(newConvos.sorted())
                        syncUiConvos()
                    }
                }
            )
        }
    }
"""
if viewmodel.count(delete_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: deletion handler insertion anchor mismatch")
viewmodel = viewmodel.replace(delete_anchor, delete_handler + delete_anchor, 1)

# ChatCleared carries the highest cleared cmId. Refresh the conversation
# instead of removing the entire dialog from the list.
clear_start = viewmodel.find("    private fun handleChatClearing(")
clear_end = viewmodel.find("\n    private fun handleChatArchived(", clear_start + 1)
if clear_start < 0 or clear_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: chat-clearing handler boundaries not found")
clear_handler = """    private fun handleChatClearing(event: LongPollParsedEvent.ChatCleared) {
        val convo = convos.firstOrNull { it.id == event.peerId } ?: return
        // Clearing an older range must not erase a newer message preview.
        if (event.toCmId < convo.lastCmId) return
        val refreshGeneration = nextConvoPreviewGeneration(event.peerId)

        loadConvosByIdUseCase(
            peerIds = listOf(event.peerId),
            extended = true,
            fields = VkConstants.ALL_FIELDS
        ).listenValue(viewModelScope) { state ->
            state.processState(
                error = { error ->
                    if (convoPreviewEventGenerations[event.peerId] == refreshGeneration) {
                        screenState.updateValue { copy(error = VkUtils.parseError(error)) }
                    }
                },
                success = { response ->
                    if (convoPreviewEventGenerations[event.peerId] != refreshGeneration) return@processState
                    val currentConvo = convos.firstOrNull { it.id == event.peerId } ?: return@processState
                    if (currentConvo.lastCmId > event.toCmId) return@processState

                    val refreshedConvo = response.firstOrNull()?.takeIf { it.lastCmId > event.toCmId }
                    val updatedConvo = refreshedConvo?.copy(
                        inRead = currentConvo.inRead,
                        inReadCmId = currentConvo.inReadCmId,
                        outReadCmId = currentConvo.outReadCmId,
                        unreadCount = currentConvo.unreadCount,
                        majorId = currentConvo.majorId,
                        isArchived = currentConvo.isArchived,
                        interactionType = currentConvo.interactionType,
                        interactionIds = currentConvo.interactionIds
                    ) ?: currentConvo.copy(
                        lastMessage = null,
                        lastMessageId = null,
                        lastCmId = event.toCmId
                    )
                    val newConvos = convos.toMutableList()
                    val index = newConvos.indexOfFirstOrNull { it.id == event.peerId }
                    if (index != null) {
                        newConvos[index] = updatedConvo
                        replaceConvos(newConvos.sorted())
                        syncUiConvos()
                    }
                }
            )
        }
    }
"""
viewmodel=viewmodel[:clear_start]+clear_handler+viewmodel[clear_end:]
# Long Poll archive events can be repeated or arrive after a local action.
# Make list membership idempotent so a conversation is never duplicated.
archive_start = viewmodel.find("    private fun handleChatArchived(")
archive_end = viewmodel.find("\n    private fun readConvo(", archive_start + 1)
if archive_start < 0 or archive_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: archive handler boundaries not found")
old_archive_handler = viewmodel[archive_start:archive_end]
new_archive_handler = """    private fun handleChatArchived(event: LongPollParsedEvent.ChatArchived) {
        val convo = event.convo
        val newConvos = convos.toMutableList()
        val existingIndex = newConvos.indexOfFirstOrNull { it.id == convo.id }

        when (filter) {
            ConvosFilter.BUSINESS_NOTIFY -> return

            ConvosFilter.ARCHIVE -> {
                if (event.archived) {
                    if (existingIndex == null) newConvos.add(0, convo)
                    else {
                        // Preserve the live preview, read counters and interactions.
                        newConvos[existingIndex] = newConvos[existingIndex].copy(isArchived = true)
                    }
                } else {
                    if (existingIndex == null) return
                    newConvos.removeAt(existingIndex)
                }
            }

            else -> {
                if (event.archived) {
                    if (existingIndex == null) return
                    newConvos.removeAt(existingIndex)
                } else {
                    if (existingIndex == null) newConvos.add(convo)
                    else {
                        newConvos[existingIndex] = newConvos[existingIndex].copy(isArchived = false)
                    }
                }
            }
        }

        replaceConvos(newConvos.sorted())
        syncUiConvos()
    }
"""
if old_archive_handler.count("private fun handleChatArchived(") != 1:
    raise RuntimeError(f"{viewmodel_relative}: archive handler replacement target invalid")
viewmodel = viewmodel[:archive_start] + new_archive_handler.rstrip() + viewmodel[archive_end:]

# Duplicate pin-order events should not trigger redundant list emissions.
major_start = viewmodel.find("    private fun handleChatMajorChanged(")
major_end = viewmodel.find("\n    private fun ", major_start + 1)
if major_start < 0 or major_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: major-change handler boundaries not found")
major_handler = viewmodel[major_start:major_end]
old_major = """        } else {
            newConvos[convoIndex] =
                newConvos[convoIndex].copy(majorId = event.majorId)

            replaceConvos(newConvos.sorted())
            syncUiConvos()
        }"""
new_major = """        } else {
            val convo = newConvos[convoIndex]
            if (convo.majorId == event.majorId) return

            newConvos[convoIndex] = convo.copy(majorId = event.majorId)
            replaceConvos(newConvos.sorted())
            syncUiConvos()
        }"""
if major_handler.count(old_major) != 1:
    raise RuntimeError(f"{viewmodel_relative}: major-change body anchor mismatch")
major_handler = major_handler.replace(old_major, new_major, 1)
viewmodel = viewmodel[:major_start] + major_handler + viewmodel[major_end:]

# Restored messages can become the newest visible item. Subscribe to the
# existing Long Poll event and update the preview only when its cmId is newest.
restore_listener_anchor = "        eventsHandler.onMessageDelete(::handleDeletedMessage)\n"
if viewmodel.count(restore_listener_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: message deletion listener anchor missing or ambiguous")
viewmodel = viewmodel.replace(
    restore_listener_anchor,
    restore_listener_anchor + "        eventsHandler.onMessageRestore(::handleRestoredMessage)\n",
    1
)

edited_handler_start = viewmodel.find("    private fun handleEditedMessage(")
edited_handler_end = viewmodel.find("\n    private fun handleDeletedMessage(", edited_handler_start + 1)
if edited_handler_start < 0 or edited_handler_end < 0:
    raise RuntimeError(f"{viewmodel_relative}: edited-message handler boundaries not found")
edited_handler = viewmodel[edited_handler_start:edited_handler_end]
edited_handler = edited_handler.replace(
    "replaceConvos(newConvos)\n                syncUiConvos()",
    "replaceConvos(newConvos.sorted())\n                syncUiConvos()",
    1
)
if "replaceConvos(newConvos.sorted())" not in edited_handler:
    raise RuntimeError(f"{viewmodel_relative}: edited-message sort patch failed")
viewmodel = viewmodel[:edited_handler_start] + edited_handler + viewmodel[edited_handler_end:]

restore_anchor = "\n    private fun handleReadIncomingMessage("
restore_handler = """
    private fun handleRestoredMessage(event: LongPollParsedEvent.MessageRestored) {
        val message = event.message
        val newConvos = convos.toMutableList()
        val convoIndex = newConvos.indexOfFirstOrNull { it.id == message.peerId } ?: return
        val convo = newConvos[convoIndex]

        // Restoring an older item must not replace a newer conversation preview.
        if (message.cmId < convo.lastCmId) return
        nextConvoPreviewGeneration(message.peerId)

        newConvos[convoIndex] = convo.copy(
            lastMessage = message,
            lastMessageId = message.id,
            lastCmId = message.cmId
        )
        replaceConvos(newConvos.sorted())
        syncUiConvos()
    }
"""
if viewmodel.count(restore_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: restore handler insertion anchor mismatch")
viewmodel = viewmodel.replace(restore_anchor, restore_handler + restore_anchor, 1)


# Ignore stale read receipts. A receipt behind the latest known message may
# advance its directional cursor, but must not overwrite a newer unread count.
def guard_read_receipt(function_name: str, event_type: str, cursor_field: str) -> None:
    global viewmodel
    start = viewmodel.find(f"    private fun {function_name}(")
    end = viewmodel.find("\n    private fun ", start + 1)
    if start < 0 or end < 0:
        raise RuntimeError(f"{viewmodel_relative}: {function_name} boundaries not found")
    block = viewmodel[start:end]
    old = """        } else {
            newConvos[convoIndex] =
                newConvos[convoIndex].copy(
                    CURSOR = event.cmId,
                    unreadCount = event.unreadCount
                )

            replaceConvos(newConvos)
            syncUiConvos()
        }"""
    expected = old.replace("CURSOR", cursor_field)
    new = f"""        }} else {{
            val convo = newConvos[convoIndex]
            // Duplicate or out-of-order receipts cannot roll the read cursor back.
            if (event.cmId <= convo.{cursor_field}) return

            newConvos[convoIndex] = convo.copy(
                {cursor_field} = event.cmId,
                // If a newer message is already known, this receipt's unread
                // snapshot predates it and must not overwrite the current count.
                unreadCount = if (
                    event.cmId >= maxOf(convo.lastCmId, convo.inReadCmId, convo.outReadCmId)
                ) event.unreadCount else convo.unreadCount
            )

            replaceConvos(newConvos)
            syncUiConvos()
        }}"""
    if block.count(expected) != 1:
        raise RuntimeError(f"{viewmodel_relative}: {function_name} receipt body anchor mismatch")
    block = block.replace(expected, new, 1)
    viewmodel = viewmodel[:start] + block + viewmodel[end:]


guard_read_receipt("handleReadIncomingMessage", "IncomingMessageRead", "inReadCmId")
guard_read_receipt("handleReadOutgoingMessage", "OutgoingMessageRead", "outReadCmId")

# A timer created for an older typing/presence event must not clear a newer
# interaction after its own timeout fires.
stop_interaction_pattern = re.compile(
    r"(?m)(^    private fun stopInteraction\(peerId: Long, interactionJob: InteractionJob\) \{\n)([ \t]*)interactionsTimers\[peerId\] \?: return[ \t]*$"
)
stop_interaction_matches = list(stop_interaction_pattern.finditer(viewmodel))
if len(stop_interaction_matches) != 1:
    raise RuntimeError(
        f"{viewmodel_relative}: expected one interaction timeout guard, found {len(stop_interaction_matches)}"
    )
if "activeInteraction !== interactionJob" not in viewmodel:
    viewmodel = stop_interaction_pattern.sub(
        lambda match: (
            match.group(1)
            + match.group(2)
            + "val activeInteraction = interactionsTimers[peerId] ?: return\n"
            + match.group(2)
            + "if (activeInteraction !== interactionJob) return"
        ),
        viewmodel,
        count=1
    )

# A delayed mark-as-read response must not roll the local read position backwards.
read_position_anchor = """                    newConvos[convoIndex] =
                        newConvos[convoIndex].copy(inRead = startMessageId)"""
read_position_replacement = """                    val currentConvo = newConvos[convoIndex]
                    val nextReadPosition = maxOf(currentConvo.inRead, startMessageId)
                    if (nextReadPosition == currentConvo.inRead) return@listenValue

                    newConvos[convoIndex] = currentConvo.copy(inRead = nextReadPosition)"""
if viewmodel.count(read_position_anchor) != 1:
    raise RuntimeError(f"{viewmodel_relative}: mark-as-read response anchor mismatch")
viewmodel = viewmodel.replace(read_position_anchor, read_position_replacement, 1)

viewmodel_path.write_text(viewmodel, encoding="utf-8")
print("YAGODKA conversations installed: Long Poll edit/delete/restore, ordering and stale interaction timeout guards.")
