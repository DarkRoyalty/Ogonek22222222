#!/usr/bin/env python3
"""Verify compact VK-style YAGODKA conversation rows and header search."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing generated source: {relative}")
    return path.read_text(encoding="utf-8")


app_gradle = root.parent.parent / "app/build.gradle.kts"
if not app_gradle.is_file():
    raise SystemExit(f"App Gradle file not found at repository root: {app_gradle}")
gradle = app_gradle.read_text(encoding="utf-8")
if 'implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")' not in gradle:
    raise SystemExit("LocalLifecycleOwner requires lifecycle-runtime-compose in app dependencies.")

screen = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt")
module = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/di/ConvosModule.kt")
navigation = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/navigation/ConvosNavigation.kt")
for token in (
    "viewModel(named(ConvosFilter.ALL))",
    "viewModel(named(ConvosFilter.ARCHIVE))",
    "createConvosViewModel(ConvosFilter.ALL)",
    "createConvosViewModel(ConvosFilter.ARCHIVE)"
):
    if token not in module:
        raise SystemExit(f"Conversation list and archive must have isolated ViewModels: {token}")
for token in (
    "getViewModel(named(ConvosFilter.ALL))",
    "getViewModel<ConvosViewModel>(named(ConvosFilter.ARCHIVE))",
    "ConvosFilter.ARCHIVE"
):
    if token not in navigation:
        raise SystemExit(f"Navigation does not select the correct isolated conversation state: {token}")

if "LaunchedEffect(paginationConditionMet, screenState.isLoading, screenState.isPaginating, screenState.error)" not in screen:
    raise SystemExit("Near-end pagination must wait for refresh, pagination, and error state transitions.")
if "LaunchedEffect(paginationConditionMet)" in screen:
    raise SystemExit("Pagination effect still ignores the isPaginating completion transition.")
for token in (
    "val lifecycleOwner = LocalLifecycleOwner.current",
    "LifecycleEventObserver",
    "Lifecycle.Event.ON_RESUME",
    "hasObservedFirstResume",
    "handleIntent(ConvoIntent.Refresh)",
    "lifecycleOwner.lifecycle.addObserver(observer)",
    "lifecycleOwner.lifecycle.removeObserver(observer)",
    "val filteredConvos = remember(screenState.convos, searchQuery, selectedFilter, localContext)"
):
    if token not in screen:
        raise SystemExit(f"Returning from chat must refresh the visible conversation list: {token}")
if "hasObservedFirstResume && !isArchive" in screen:
    raise SystemExit("Archived conversations must also refresh after returning from a chat.")
if screen.find("var searchQuery by remember") < 0 or screen.find("val filteredConvos = remember") < 0:
    raise SystemExit("Conversation search state and filtered rows must both be generated.")
if screen.find("var searchQuery by remember") > screen.find("val filteredConvos = remember"):
    raise SystemExit("Conversation search query must be declared before its filtered-list calculation.")
if "var conversationSearchVisible by remember { mutableStateOf(false) }" not in screen:
    raise SystemExit("Conversation search must start collapsed to preserve the compact dialog list.")
if "conversationSearchVisible = !conversationSearchVisible" not in screen:
    raise SystemExit("Conversation search icon must toggle the search field.")

for token in (
    "conversationSearchVisible", "searchQuery", "OutlinedTextField",
    "val filteredConvos = remember(screenState.convos, searchQuery, selectedFilter, localContext)",
    "searchQuery.isBlank()", "searchQuery.isNotBlank()",
    "convos = filteredConvos", "customText = if (searchQuery.isNotBlank())",
    "buttonText = when {",
    "screenState.canPaginate && screenState.isPaginating",
    "handleIntent(ConvoIntent.PaginationConditionsMet)",
    "Ничего не найдено среди загруженных диалогов",
    "Загрузить ещё",
    "if (!conversationSearchVisible) searchQuery = \"\"",
    "TextButton(onClick = { searchQuery = \"\" })",
    "convo.title.contains(searchQuery, ignoreCase = true)",
    "convo.message.text.contains(searchQuery, ignoreCase = true)",
    "convos = filteredConvos", "filteredConvos.isEmpty() && screenState.error == null", "Сбросить фильтры",
    'Text("⌕"', "ConvoIntent.CreateChatClick",
    "focusedContainerColor = Color(0x08FFFFFF)",
    "unfocusedBorderColor = Color(0x29FF8CDC)",
    "Сообщения"
):
    if token not in screen:
        raise SystemExit(f"Conversation header/search is missing: {token}")

item = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt")
for token in (
    "Modifier.size(48.dp)", "Color(0xFF3DDC84)", "fontSize = 15.sp",
    "fontSize = 13.sp", "fontSize = 11.sp", "Color(0xFFFF4DB8)",
    "Color(0xFFB03AE0)", "convo.isOnline", 
):
    if token not in item:
        raise SystemExit(f"Compact conversation row styling/data is missing: {token}")

rows = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt")
for token in ("key = UiConvo::id", "HorizontalDivider"):
    if token not in rows:
        raise SystemExit(f"Conversation LazyColumn structure is missing: {token}")

item = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt")
for token in (
    "onLongClick = {", "onItemLongClick(convo.id)", "AnimatedVisibility(convo.isExpanded)",
    "convo.options.toList()", "onOptionClicked(option)", "ElevatedAssistChip"
):
    if token not in item:
        raise SystemExit(f"Conversation long-press action sheet is missing: {token}")

viewmodel = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt")
for token in (
    "ConvoOption.Delete -> setDialog(ConvoDialog.Delete)",
    "ConvoOption.MarkAsRead", "ConvoOption.Pin -> setDialog(ConvoDialog.Pin)",
    "ConvoOption.Unpin -> setDialog(ConvoDialog.Unpin)",
    "ConvoOption.Archive -> setDialog(ConvoDialog.Archive)",
    "ConvoOption.Unarchive -> setDialog(ConvoDialog.Unarchive)",
    "convoUseCase.delete(peerId)", "convoUseCase.changePinState(peerId, pin)",
    "convoUseCase.changeArchivedState(peerId, archive)",
    "messagesUseCase.markAsRead("
):
    if token not in viewmodel:
        raise SystemExit(f"Conversation list action is not connected: {token}")

if "private val convoPreviewEventGenerations = mutableMapOf<Long, Long>()" not in viewmodel:
    raise SystemExit("Per-conversation Long Poll preview generation map is missing.")
if "private fun nextConvoPreviewGeneration(peerId: Long): Long" not in viewmodel:
    raise SystemExit("Per-conversation Long Poll preview generation helper is missing.")

edited_handler = viewmodel[viewmodel.find("private fun handleEditedMessage("):viewmodel.find("\n    private fun handleDeletedMessage(")]
if "convo.lastMessageId == message.id || convo.lastCmId == message.cmId" not in edited_handler:
    raise SystemExit("Editing an older message can still replace the latest conversation preview.")
if "nextConvoPreviewGeneration(message.peerId)" not in edited_handler:
    raise SystemExit("Accepted latest-message edits must invalidate pending stale preview lookups.")

if "eventsHandler.onMessageDelete(::handleDeletedMessage)" not in viewmodel:
    raise SystemExit("Conversation list is not subscribed to Long Poll message deletion.")
delete_start = viewmodel.find("private fun handleDeletedMessage(")
delete_end = viewmodel.find("\n    private fun ", delete_start + 1)
delete_handler = viewmodel[delete_start:delete_end if delete_end >= 0 else len(viewmodel)]
for token in (
    "convo.lastCmId != event.cmId",
    "val refreshGeneration = nextConvoPreviewGeneration(event.peerId)",
    "convoPreviewEventGenerations[event.peerId] != refreshGeneration",
    "convoPreviewEventGenerations[event.peerId] == refreshGeneration",
    "loadConvosByIdUseCase(",
    "peerIds = listOf(event.peerId)",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()",
    "VkUtils.parseError(error)"
):
    if token not in delete_handler:
        raise SystemExit(f"Last-message deletion refresh is incomplete: {token}")

if "eventsHandler.onMessageRestore(::handleRestoredMessage)" not in viewmodel:
    raise SystemExit("Conversation list is not subscribed to Long Poll message restoration.")

if "replaceConvos(newConvos.sorted())" not in edited_handler:
    raise SystemExit("Edited latest message does not trigger conversation reordering.")

restore_start = viewmodel.find("private fun handleRestoredMessage(")
restore_end = viewmodel.find("\n    private fun ", restore_start + 1)
restore_handler = viewmodel[restore_start:restore_end if restore_end >= 0 else len(viewmodel)]
for token in (
    "LongPollParsedEvent.MessageRestored",
    "message.cmId < convo.lastCmId",
    "lastMessage = message",
    "lastMessageId = message.id",
    "lastCmId = message.cmId",
    "nextConvoPreviewGeneration(message.peerId)",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()"
):
    if token not in restore_handler:
        raise SystemExit(f"Restored-message preview synchronization is incomplete: {token}")

for token in (
    "val currentConvo = convos.firstOrNull { it.id == event.peerId }",
    "if (currentConvo.lastCmId > event.cmId) return@processState",
    "val refreshedConvo = response.firstOrNull()?.takeUnless { it.lastCmId == event.cmId }",
    "refreshedConvo?.copy(",
    "inRead = currentConvo.inRead",
    "outRead = currentConvo.outRead",
    "inReadCmId = currentConvo.inReadCmId",
    "outReadCmId = currentConvo.outReadCmId",
    "unreadCount = currentConvo.unreadCount",
    "majorId = currentConvo.majorId",
    "minorId = currentConvo.minorId",
    "pinnedMessageId = currentConvo.pinnedMessageId",
    "isCallInProgress = currentConvo.isCallInProgress",
    "isPhantom = currentConvo.isPhantom",
    "isArchived = currentConvo.isArchived",
    "interactionType = currentConvo.interactionType",
    "interactionIds = currentConvo.interactionIds",
    "lastMessage = null",
    "lastMessageId = null",
    "lastCmId = 0",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()"
):
    if token not in delete_handler:
        raise SystemExit(f"Deleted-last-message fallback or stale-response protection is missing: {token}")

incoming_read_start = viewmodel.find("private fun handleReadIncomingMessage(")
incoming_read_end = viewmodel.find("\n    private fun ", incoming_read_start + 1)
incoming_read_handler = viewmodel[incoming_read_start:incoming_read_end if incoming_read_end >= 0 else len(viewmodel)]
outgoing_read_start = viewmodel.find("private fun handleReadOutgoingMessage(")
outgoing_read_end = viewmodel.find("\n    private fun ", outgoing_read_start + 1)
outgoing_read_handler = viewmodel[outgoing_read_start:outgoing_read_end if outgoing_read_end >= 0 else len(viewmodel)]
for name, handler in (("incoming", incoming_read_handler), ("outgoing", outgoing_read_handler)):
    for token in ("event.cmId", "event.unreadCount", "replaceConvos(newConvos)", "syncUiConvos()"):
        if token not in handler:
            raise SystemExit(f"{name.title()} read event does not synchronize conversation state: {token}")

for function_name, cursor_field in (
    ("handleReadIncomingMessage", "inReadCmId"),
    ("handleReadOutgoingMessage", "outReadCmId")
):
    start = viewmodel.find(f"private fun {function_name}(")
    end = viewmodel.find("\n    private fun ", start + 1)
    handler = viewmodel[start:end if end >= 0 else len(viewmodel)]
    for token in (
        f"event.cmId <= convo.{cursor_field}",
        f"{cursor_field} = event.cmId",
        "maxOf(convo.lastCmId, convo.inReadCmId, convo.outReadCmId)",
        "unreadCount = if (",
        "else convo.unreadCount",
        "replaceConvos(newConvos)",
        "syncUiConvos()"
    ):
        if token not in handler:
            raise SystemExit(f"{function_name} stale-receipt protection is incomplete: {token}")

clear_start = viewmodel.find("private fun handleChatClearing(")
clear_end = viewmodel.find("\n    private fun handleChatArchived(", clear_start + 1)
clear_handler = viewmodel[clear_start:clear_end if clear_end >= 0 else len(viewmodel)]
for token in (
    "LongPollParsedEvent.ChatCleared",
    "event.toCmId < convo.lastCmId",
    "val refreshGeneration = nextConvoPreviewGeneration(event.peerId)",
    "convoPreviewEventGenerations[event.peerId] != refreshGeneration",
    "convoPreviewEventGenerations[event.peerId] == refreshGeneration",
    "loadConvosByIdUseCase(",
    "peerIds = listOf(event.peerId)",
    "currentConvo.lastCmId > event.toCmId",
    "val refreshedConvo = response.firstOrNull()?.takeIf { it.lastCmId > event.toCmId }",
    "refreshedConvo?.copy(",
    "inRead = currentConvo.inRead",
    "inReadCmId = currentConvo.inReadCmId",
    "outReadCmId = currentConvo.outReadCmId",
    "unreadCount = currentConvo.unreadCount",
    "majorId = currentConvo.majorId",
    "isArchived = currentConvo.isArchived",
    "interactionType = currentConvo.interactionType",
    "interactionIds = currentConvo.interactionIds",
    "lastMessage = null",
    "lastMessageId = null",
    "lastCmId = event.toCmId",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()",
    "VkUtils.parseError(error)"
):
    if token not in clear_handler:
        raise SystemExit(f"Chat-clearing list synchronization is incomplete: {token}")

if "eventsHandler.onChatClear { event -> handleChatClearing(event); Unit }" not in viewmodel:
    raise SystemExit("Conversation list is not subscribed to ChatCleared Long Poll events.")

archive_start = viewmodel.find("private fun handleChatArchived(")
archive_end = viewmodel.find("\n    private fun readConvo(", archive_start + 1)
archive_handler = viewmodel[archive_start:archive_end if archive_end >= 0 else len(viewmodel)]
for token in (
    "ConvosFilter.ARCHIVE", "ConvosFilter.BUSINESS_NOTIFY",
    "existingIndex == null", "if (existingIndex == null) newConvos.add(0, convo)",
    "if (existingIndex == null) newConvos.add(convo)",
    "newConvos.removeAt(existingIndex)",
    "replaceConvos(newConvos.sorted())", "syncUiConvos()"
):
    if token not in archive_handler:
        raise SystemExit(f"Archive Long Poll synchronization is incomplete: {token}")

for token in (
    "newConvos[existingIndex].copy(isArchived = true)",
    "newConvos[existingIndex].copy(isArchived = false)",
    "if (existingIndex == null) newConvos.add(0, convo)",
    "if (existingIndex == null) newConvos.add(convo)",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()"
):
    if token not in archive_handler:
        raise SystemExit(f"Archive event synchronization is incomplete: {token}")

# copy(isArchived = ...) must preserve unread counters and preview fields by default.
if ".copy(unreadCount =" in archive_handler or ".copy(lastMessage =" in archive_handler:
    raise SystemExit("Archive event must not overwrite live unread counters or message preview.")

major_start = viewmodel.find("private fun handleChatMajorChanged(")
major_end = viewmodel.find("\n    private fun ", major_start + 1)
major_handler = viewmodel[major_start:major_end if major_end >= 0 else len(viewmodel)]
if "if (convo.majorId == event.majorId) return" not in major_handler:
    raise SystemExit("Duplicate pin-order Long Poll events are not idempotent.")
if "newConvos[convoIndex] = convo.copy(majorId = event.majorId)" not in major_handler:
    raise SystemExit("Pin-order update must preserve the rest of the live conversation state.")
if "replaceConvos(newConvos.sorted())" not in major_handler or "syncUiConvos()" not in major_handler:
    raise SystemExit("Pin-order changes must reorder and synchronize the conversation list.")

load_start = viewmodel.find("private fun loadConvos(")
load_end = viewmodel.find("\n    private fun ", load_start + 1)
load_handler = viewmodel[load_start:load_end if load_end >= 0 else len(viewmodel)]
listener_guard = "if (requestGeneration != convosRefreshGeneration) return@listenValue"
process_state_anchor = "state.processState("
if listener_guard not in load_handler or process_state_anchor not in load_handler:
    raise SystemExit("Stale refresh guard must be present before State processing.")
if load_handler.index(listener_guard) > load_handler.index(process_state_anchor):
    raise SystemExit("Stale refresh guard must run before errors, success, and loading-state updates.")

load_error_anchor = "error = { error ->"
load_error_update = "copy(error = VkUtils.parseError(error))"
if load_handler.count(load_error_anchor) != 1 or load_error_update not in load_handler:
    raise SystemExit("Conversation and archive load failures must be surfaced to the screen.")
if "success = { response ->\n                    screenState.updateValue { copy(error = null) }" not in load_handler:
    raise SystemExit("Successful conversation loads must clear stale errors.")
if "isLoading = offset == 0 && state.isLoading()" not in load_handler:
    raise SystemExit("First-page loading state must settle on both success and failure.")
if "isPaginating = offset > 0 && state.isLoading()" not in load_handler:
    raise SystemExit("Pagination loading state must settle on both success and failure.")
if "if (offset > 0 && !state.isLoading()) paginationRequestInFlight = false" not in load_handler:
    raise SystemExit("Failed pagination must release its in-flight lock.")

refresh_start = viewmodel.find("private fun onRefresh()")
refresh_end = viewmodel.find("\n    private fun ", refresh_start + 1)
refresh_handler = viewmodel[refresh_start:refresh_end if refresh_end >= 0 else len(viewmodel)]
if "clearError()" not in refresh_handler or "loadConvos(offset = 0)" not in refresh_handler:
    raise SystemExit("Retry must clear the previous load error and restart from the first page.")
read_start = viewmodel.find("private fun readConvo(")
read_end = viewmodel.find("\n    private fun ", read_start + 1)
read_handler = viewmodel[read_start:read_end if read_end >= 0 else len(viewmodel)]
if "screenState.updateValue { copy(error = null) }" not in read_handler:
    raise SystemExit("A successful mark-as-read action must clear the stale error.")
for operation in ("deleteConvo", "pinConvo", "archiveConvo"):
    start = viewmodel.find(f"private fun {operation}(")
    end = viewmodel.find("\n    private fun ", start + 1)
    handler = viewmodel[start:end if end >= 0 else len(viewmodel)]
    if "screenState.updateValue { copy(error = null) }" not in handler:
        raise SystemExit(f"A successful {operation} action must clear the stale error.")
intent_start = viewmodel.find("fun handleIntent(intent: ConvoIntent)")
intent_end = viewmodel.find("\n    fun onNavigationConsumed()", intent_start + 1)
intent_handler = viewmodel[intent_start:intent_end if intent_end >= 0 else len(viewmodel)]
if "ConvoIntent.ErrorActionButtonClick ->" not in intent_handler or "onRefresh()" not in intent_handler:
    raise SystemExit("The error screen retry action must reach the conversation refresh.")

screen_error = "screenState.error != null && screenState.convos.isEmpty() ->"
if screen_error not in screen:
    raise SystemExit("Only an empty conversation list should be replaced by the full-screen load error.")
if "LaunchedEffect(paginationConditionMet, screenState.isLoading, screenState.isPaginating, screenState.error)" not in screen:
    raise SystemExit("Pagination retry effect must observe errors and stop automatic retries.")
if "paginationConditionMet && !screenState.isLoading && !screenState.isPaginating && screenState.error == null" not in screen:
    raise SystemExit("A failed pagination request must not immediately launch another request.")
if "onButtonClick = { handleIntent(ConvoIntent.ErrorActionButtonClick) }" not in screen:
    raise SystemExit("Conversation and archive load error UI must expose its retry action.")
if "if (screenState.error != null && screenState.convos.isNotEmpty())" not in screen:
    raise SystemExit("Errors from conversation actions must remain visible while loaded rows are preserved.")
if "Modifier.fillMaxWidth().height(240.dp)" not in screen:
    raise SystemExit("Inline conversation error banner must be tall enough for its icon, text, and retry action.")
if "padding(top = if (screenState.error != null && screenState.convos.isNotEmpty()) 240.dp else 0.dp)" not in screen:
    raise SystemExit("Loaded conversation rows must not overlap the inline error banner.")

for token in (
    "val convosAtRequest = convos.associateBy { it.id }",
    "convoUseCase.storeConvos(newConvos)",
    "val requestGeneration = if (offset == 0)",
    "if (requestGeneration != convosRefreshGeneration) return@listenValue",
    "val currentConvos = convos.associateBy { it.id }",
    "previous != null && current == null",
    "previous == null && current != null -> current",
    "val mergedResponse = response.mapNotNull",
    "lastMessage = if (current.lastCmId != previous.lastCmId || current.lastMessage != previous.lastMessage || current.lastMessageId != previous.lastMessageId) current.lastMessage else serverConvo.lastMessage",
    "lastMessageId = if (current.lastCmId != previous.lastCmId || current.lastMessage != previous.lastMessage || current.lastMessageId != previous.lastMessageId) current.lastMessageId else serverConvo.lastMessageId",
    "unreadCount = if (current.lastCmId > previous.lastCmId || current.inReadCmId != previous.inReadCmId || current.outReadCmId != previous.outReadCmId || current.unreadCount != previous.unreadCount) current.unreadCount else serverConvo.unreadCount",
    "lastCmId = if (current.lastCmId != previous.lastCmId) current.lastCmId else serverConvo.lastCmId",
    "inReadCmId = if (current.inReadCmId != previous.inReadCmId)",
    "inRead = if (current.inRead != previous.inRead) current.inRead else serverConvo.inRead",
    "outReadCmId = if (current.outReadCmId != previous.outReadCmId)",
    "majorId = if (current.majorId != previous.majorId)",
    "isArchived = if (current.isArchived != previous.isArchived)",
    "val arrivedDuringLoad = currentConvos.values.filter",
    "mergedResponse + arrivedDuringLoad",
    "val existingIds = convos.map { it.id }.toSet()",
    "val currentIds = existingIds",
    "pageConvo.id in convosAtRequest && pageConvo.id !in currentIds",
    "(convos + pageConvos).sorted()",
    "var refreshAfterPagination = false",
    "refreshAfterPagination = offset > 0 && convosAtRequest.keys.toSet() != convos.map { it.id }.toSet()",
    "val restartFromFirstPage = offset > 0 && !state.isLoading() && refreshAfterPagination && requestGeneration == convosRefreshGeneration",
    "loadConvos(offset = 0)"
):
    if token not in load_handler:
        raise SystemExit(f"Conversation refresh can overwrite concurrent Long Poll state: {token}")

if "private var convosRefreshGeneration = 0L" not in viewmodel:
    raise SystemExit("Conversation list refresh generation guard is missing.")

if "private var paginationRequestInFlight = false" not in viewmodel:
    raise SystemExit("Conversation pagination in-flight guard is missing.")

pagination_guard = "if (paginationRequestInFlight) return"
pagination_start = load_handler.find("val requestGeneration = if (offset == 0)")
pagination_lock = load_handler.find(pagination_guard)
pagination_release = load_handler.find("if (offset > 0 && !state.isLoading()) paginationRequestInFlight = false")
if pagination_start < 0 or pagination_lock < pagination_start:
    raise SystemExit("Pagination must reject a duplicate request before starting another network call.")
if "paginationRequestInFlight = true" not in load_handler:
    raise SystemExit("Pagination request must acquire its in-flight guard.")
if "paginationRequestInFlight = false" not in load_handler or pagination_release < 0:
    raise SystemExit("Pagination in-flight guard must be released when loading finishes.")
refresh_reset = load_handler.find("paginationRequestInFlight = false")
if refresh_reset < pagination_start or pagination_release < pagination_lock:
    raise SystemExit("Refresh reset and pagination completion release are misplaced.")
drift_check = load_handler.find("refreshAfterPagination = offset > 0 && convosAtRequest.keys.toSet() != convos.map { it.id }.toSet()")
recovery = load_handler.find("if (restartFromFirstPage)")
loading_update = load_handler.find("screenState.setValue { old ->")
if drift_check < 0 or recovery < loading_update or recovery < pagination_release:
    raise SystemExit("Offset pagination must publish its terminal loading state before refreshing after concurrent list membership changes.")

operation_lock_anchor = "private val pendingConvoOperations = mutableSetOf<Long>()"
if operation_lock_anchor not in viewmodel:
    raise SystemExit("Conversation mutations are missing the per-peer in-flight guard.")

for function_name, signature in (
    ("deleteConvo", "private fun deleteConvo(peerId: Long)"),
    ("pinConvo", "private fun pinConvo(peerId: Long, pin: Boolean)"),
    ("archiveConvo", "private fun archiveConvo(peerId: Long, archive: Boolean)")
):
    start = viewmodel.find(signature)
    end = viewmodel.find("\n    private fun ", start + 1)
    block = viewmodel[start:end if end >= 0 else len(viewmodel)]
    if "if (!pendingConvoOperations.add(peerId)) return" not in block:
        raise SystemExit(f"{function_name} does not reject a duplicate in-flight action.")
    if "pendingConvoOperations.remove(peerId)" not in block:
        raise SystemExit(f"{function_name} does not release its in-flight lock.")
    if "VkUtils.parseError(error)" not in block:
        raise SystemExit(f"{function_name} does not report operation failures.")
    success_at = block.find("success = {")
    release_at = block.find("pendingConvoOperations.remove(peerId)", success_at)
    if success_at < 0 or release_at < success_at:
        raise SystemExit(f"{function_name} must release its peer lock on success.")
    first_side_effects = [
        position for marker in ("handleChatMajorChanged(", "handleChatArchived(", "newConvos.removeAt(")
        if (position := block.find(marker, success_at)) >= 0
    ]
    if first_side_effects and release_at > min(first_side_effects):
        raise SystemExit(f"{function_name} must release its peer lock before applying the server result.")
    error_at = block.find("error = {")
    error_release_at = block.find("pendingConvoOperations.remove(peerId)", error_at)
    if error_at < 0 or error_release_at < error_at:
        raise SystemExit(f"{function_name} must release its peer lock on failure.")

delete_start = viewmodel.find("private fun deleteConvo(")
delete_end = viewmodel.find("\n    private fun ", delete_start + 1)
delete_handler = viewmodel[delete_start:delete_end if delete_end >= 0 else len(viewmodel)]
for token in (
    "newConvos.removeAt(convoIndex)",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()"
):
    if token not in delete_handler:
        raise SystemExit(f"Successful conversation deletion must remove the row and publish the updated list: {token}")

pin_start = viewmodel.find("private fun pinConvo(")
pin_end = viewmodel.find("\n    private fun ", pin_start + 1)
pin_handler = viewmodel[pin_start:pin_end if pin_end >= 0 else len(viewmodel)]
for token in (
    "val currentConvo = convos.firstOrNull { it.id == peerId }",
    "val alreadyAppliedByLongPoll = currentConvo?.let",
    "(it.majorId > 0) == pin",
    "if (!alreadyAppliedByLongPoll)",
    "pinnedConvosCount.plus(1) * 16",
    "handleChatMajorChanged("
):
    if token not in pin_handler:
        raise SystemExit(f"Pin response can duplicate a Long Poll state transition: {token}")
if pin_handler.index("alreadyAppliedByLongPoll") > pin_handler.index("handleChatMajorChanged("):
    raise SystemExit("Pin state must be checked before synthesizing the majorId event.")

for function_name in ("deleteConvo", "pinConvo", "archiveConvo", "readConvo", "handleNewMessage"):
    start = viewmodel.find(f"private fun {function_name}(")
    end = viewmodel.find("\n    private fun ", start + 1)
    block = viewmodel[start:end if end >= 0 else len(viewmodel)]
    if "error = {}" in block or "VkUtils.parseError(error)" not in block:
        raise SystemExit(f"Conversation action does not report failures: {function_name}")

archive_start = viewmodel.find("private fun archiveConvo(")
archive_end = viewmodel.find("\n    private fun ", archive_start + 1)
archive_handler = viewmodel[archive_start:archive_end if archive_end >= 0 else len(viewmodel)]
if "handleChatArchived(" not in archive_handler:
    raise SystemExit("Successful archive/unarchive must update the visible conversation list.")
archive_event_start = viewmodel.find("private fun handleChatArchived(")
archive_event_end = viewmodel.find("\n    private fun ", archive_event_start + 1)
archive_event = viewmodel[archive_event_start:archive_event_end if archive_event_end >= 0 else len(viewmodel)]
for token in (
    "if (existingIndex == null) newConvos.add(0, convo)",
    "newConvos[existingIndex] = newConvos[existingIndex].copy(isArchived = true)",
    "newConvos.removeAt(existingIndex)",
    "newConvos[existingIndex] = newConvos[existingIndex].copy(isArchived = false)",
    "replaceConvos(newConvos.sorted())",
    "syncUiConvos()"
):
    if token not in archive_event:
        raise SystemExit(f"Archive Long Poll handling is not idempotent or does not publish list state: {token}")

new_message_start = viewmodel.find("private fun handleNewMessage(")
new_message_end = viewmodel.find("\n    private fun handleEditedMessage(", new_message_start + 1)
new_message_handler = viewmodel[new_message_start:new_message_end if new_message_end >= 0 else len(viewmodel)]
for token in (
    "message.cmId <= convo.lastCmId",
    "nextConvoPreviewGeneration(message.peerId)",
    "val previewGeneration = nextConvoPreviewGeneration(message.peerId)",
    "convoPreviewEventGenerations[message.peerId] != previewGeneration",
    "convoPreviewEventGenerations[message.peerId] == previewGeneration",
    "lastMessageId = message.id",
    "lastCmId = message.cmId",
    "val currentConvo = convos.firstOrNull { it.id == message.peerId }",
    "currentConvo.lastCmId >= message.cmId",
    "val current = convos.toMutableList()",
    "replaceConvos(current.sorted())",
    "syncUiConvos()"
):
    if token not in new_message_handler:
        raise SystemExit(f"Out-of-order Long Poll message protection is incomplete: {token}")
if new_message_handler.count("message.cmId <= convo.lastCmId") != 1:
    raise SystemExit("Existing conversation preview must reject stale or duplicate messages.")
if "currentConvo.lastCmId >= message.cmId" not in new_message_handler:
    raise SystemExit("Async conversation lookup can overwrite a newer preview.")

read_start = viewmodel.find("private fun readConvo(")
read_end = viewmodel.find("\n    private fun ", read_start + 1)
read_handler = viewmodel[read_start:read_end if read_end >= 0 else len(viewmodel)]
if "maxOf(currentConvo.inRead, startMessageId)" not in read_handler:
    raise SystemExit("A delayed mark-as-read response can roll the local read position backwards.")
if "VkUtils.parseError(error)" not in read_handler:
    raise SystemExit("markAsRead failures are still silently discarded.")

for function_name, cursor_field in (
    ("handleReadIncomingMessage", "inReadCmId"),
    ("handleReadOutgoingMessage", "outReadCmId")
):
    start = viewmodel.find(f"private fun {function_name}(")
    end = viewmodel.find("\n    private fun ", start + 1)
    block = viewmodel[start:end if end >= 0 else len(viewmodel)]
    if f"event.cmId <= convo.{cursor_field}" not in block:
        raise SystemExit(f"{function_name} can move its read cursor backwards.")
    if "maxOf(convo.lastCmId, convo.inReadCmId, convo.outReadCmId)" not in block:
        raise SystemExit(f"{function_name} can overwrite unreadCount with an older cross-direction receipt.")

dialogs = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoDialogs.kt")
for token in (
    "ConvoDialog.Delete", "ConvoDialog.Pin", "ConvoDialog.Unpin",
    "ConvoDialog.Archive", "ConvoDialog.Unarchive",
    "ConvoIntent.Dialog.Confirm()", "ConvoIntent.Dialog.Dismiss"
):
    if token not in dialogs:
        raise SystemExit(f"Conversation action confirmation is missing: {token}")

stop_start = viewmodel.find("private fun stopInteraction(")
stop_end = viewmodel.find("\n    private fun ", stop_start + 1)
stop_handler = viewmodel[stop_start:stop_end if stop_end >= 0 else len(viewmodel)]
if "val activeInteraction = interactionsTimers[peerId] ?: return" not in stop_handler:
    raise SystemExit("Interaction timeout must confirm that its timer is still active.")
if "if (activeInteraction !== interactionJob) return" not in stop_handler:
    raise SystemExit("A stale interaction timer can still clear a newer Long Poll state.")

mapper = read("core/domain/src/main/kotlin/dev/meloda/fast/domain/util/ConvoUiMapper.kt")
if "unreadCount = extractUnreadCount" not in mapper or "isOnline = !isAccount" not in mapper:
    raise SystemExit("Unread badge is no longer derived from the existing VK conversation mapper.")
account_urls = read("core/network/src/main/kotlin/dev/meloda/fast/network/service/account/AccountUrls.kt")
account_service = read("core/network/src/main/kotlin/dev/meloda/fast/network/service/account/AccountService.kt")
account_repository = read("core/data/src/main/kotlin/dev/meloda/fast/data/api/account/AccountRepository.kt")
account_repository_impl = read("core/data/src/main/kotlin/dev/meloda/fast/data/api/account/AccountRepositoryImpl.kt")
account_use_case = read("core/domain/src/main/kotlin/dev/meloda/fast/domain/AccountUseCase.kt")
account_use_case_impl = read("core/domain/src/main/kotlin/dev/meloda/fast/domain/AccountUseCaseImpl.kt")
convo_data = read("core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkConvoData.kt")
convo_domain = read("core/model/src/main/kotlin/dev/meloda/fast/model/api/domain/VkConvo.kt")
convo_option = read("core/ui/src/main/kotlin/dev/meloda/fast/ui/model/vk/ConvoOption.kt")
for source, token in (
    (account_urls, "account.setSilenceMode"),
    (account_service, "setSilenceMode"),
    (account_repository, "setSilenceMode"),
    (account_repository_impl, '"peer_id" to peerId.toString()'),
    (account_repository_impl, '"time" to timeSeconds.toString()'),
    (account_use_case, "setSilenceMode"),
    (account_use_case_impl, "repository.setSilenceMode"),
    (convo_data, '@Json(name = "disabled_until")'),
    (convo_data, "notificationsDisabledForever = pushSettings?.disabledForever == true"),
    (convo_domain, "fun isNotificationsDisabled("),
    (convo_option, "MuteNotifications"),
    (convo_option, "UnmuteNotifications"),
    (viewmodel, "accountUseCase.setSilenceMode("),
    (viewmodel, "ConvoOption.MuteNotifications ->"),
    (viewmodel, "ConvoOption.UnmuteNotifications ->"),
):
    if token not in source:
        raise SystemExit(f"Per-conversation notification settings integration is incomplete: {token}")

print("YAGODKA conversations verified: list actions, Long Poll conversation sync errors, compact rows, stable keys and search.")
