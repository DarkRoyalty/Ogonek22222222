package com.vknofeelings.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.ChatBubbleOutline
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Send
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.NativeAccountSessionManager
import com.vknofeelings.app.diagnostics.YagodkaDiagnostics
import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.processState
import org.koin.compose.koinInject
import dev.meloda.fast.domain.ConvoUseCase
import dev.meloda.fast.domain.MessagesUseCase
import dev.meloda.fast.model.ConvosFilter
import kotlinx.coroutines.launch
import kotlin.random.Random

private val NativePink = Color(0xFFE84AAE)
private val NativeWhite = Color(0xFFFFF4FB)
private val NativeMuted = Color(0xFFB49AAF)
private val NativeCard = Color(0xFF1B101D)
private val NativeBackground = Color(0xFF0E0810)

@Composable
fun YagodkaNativeProfileScreen(
    authRevision: Int,
    onSignIn: () -> Unit,
    onOpen: (YagodkaPage) -> Unit,
    onSessionChanged: () -> Unit
) {
    val hasLegacySession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val sessionManager = koinInject<NativeAccountSessionManager>()
    val scope = rememberCoroutineScope()
    var savedAccountIds by remember { mutableStateOf<List<Long>>(emptyList()) }
    var accountActionError by remember { mutableStateOf<String?>(null) }
    var accountActionInProgress by remember { mutableStateOf(false) }

    LaunchedEffect(authRevision) {
        savedAccountIds = sessionManager.getAvailableAccountIds()
    }

    Column(
        Modifier.fillMaxSize().background(NativeBackground).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text("Профиль", color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        if (!hasLegacySession) {
            NativeAuthRequired(onSignIn)
        } else {
            Box(
                Modifier.size(92.dp).clip(CircleShape).background(NativeCard),
                contentAlignment = Alignment.Center
            ) { Icon(Icons.Default.Person, null, tint = NativePink, modifier = Modifier.size(48.dp)) }
            Text("Профиль VK", color = NativeWhite, fontSize = 22.sp, fontWeight = FontWeight.Bold)
            Text("ID: " + (UserConfig.userId.takeIf { it > 0L }?.toString() ?: "—"), color = NativeMuted, fontSize = 13.sp)
            Text("Данные профиля открываются на официальном сайте VK.", color = NativeMuted, fontSize = 12.sp)
            Button(onClick = { onOpen(YagodkaPage.FULL_PROFILE) }, colors = ButtonDefaults.buttonColors(containerColor = NativePink)) {
                Text("Открыть профиль VK")
            }
            OutlinedButton(onClick = { onOpen(YagodkaPage.FRIENDS) }) { Text("Друзья") }
            OutlinedButton(onClick = { onOpen(YagodkaPage.SUBSCRIPTIONS) }) { Text("Подписки и сообщества") }
        }

        if (savedAccountIds.isNotEmpty()) {
            Divider(color = Color(0x33FF8CDC))
            Text("Нативные аккаунты", color = NativeWhite, fontWeight = FontWeight.SemiBold)
            savedAccountIds.forEach { accountId ->
                val isActive = accountId == UserConfig.currentUserId && hasLegacySession
                OutlinedButton(
                    onClick = {
                        if (!accountActionInProgress && !isActive) {
                            scope.launch {
                                accountActionInProgress = true
                                accountActionError = null
                                try {
                                    if (sessionManager.switchTo(accountId)) onSessionChanged()
                                    else accountActionError = "Не удалось восстановить аккаунт $accountId."
                                } catch (failure: Exception) {
                                    accountActionError = "Ошибка переключения аккаунта: ${failure.message ?: "неизвестная ошибка"}"
                                } finally {
                                    accountActionInProgress = false
                                }
                            }
                        }
                    },
                    enabled = !accountActionInProgress && !isActive,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(if (isActive) "Активен · VK ID $accountId" else "Переключиться · VK ID $accountId")
                }
            }
        }

        accountActionError?.let {
            Text(it, color = Color(0xFFFF8A9B), fontSize = 12.sp)
        }

        if (hasLegacySession) {
            OutlinedButton(
                enabled = !accountActionInProgress,
                onClick = {
                    scope.launch {
                        accountActionInProgress = true
                        accountActionError = null
                        try {
                            sessionManager.logout(removeSavedCredentials = false)
                            onSessionChanged()
                        } catch (failure: Exception) {
                            accountActionError = "Не удалось завершить native-сессию: ${failure.message ?: "ошибка"}"
                        } finally {
                            accountActionInProgress = false
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Выйти из native-сессии")
            }
        }
    }
}

private data class NativeConversation(
    val peerId: Long,
    val title: String,
    val preview: String,
    val unread: Int
)

@Composable
fun YagodkaNativeMessagesScreen(
    authRevision: Int,
    onSignIn: () -> Unit,
    onOpenWebMessages: () -> Unit,
    onOpenConversation: (Long, String) -> Unit
) {
    val legacyToken = remember(authRevision) { UserConfig.accessToken.takeIf(String::isNotBlank) }
    val convoUseCase = org.koin.compose.koinInject<dev.meloda.fast.domain.ConvoUseCase>()
    var conversations by remember { mutableStateOf<List<NativeConversation>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(legacyToken, authRevision, reload) {
        conversations = emptyList()
        error = null
        if (legacyToken == null) {
            YagodkaDiagnostics.record("MESSAGES_NATIVE", "Conversation request skipped: no native API session")
            return@LaunchedEffect
        }
        YagodkaDiagnostics.record("MESSAGES_NATIVE", "Conversation request started count=50 filter=ALL")
        loading = true
        convoUseCase.getConvos(
            count = 50,
            offset = 0,
            filter = dev.meloda.fast.model.ConvosFilter.ALL
        ).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    YagodkaDiagnostics.record("MESSAGES_NATIVE_ERROR", "Conversation request failed: $failure")
                    error = "Не удалось загрузить диалоги: $failure"
                    loading = false
                },
                success = { items ->
                    YagodkaDiagnostics.record("MESSAGES_NATIVE", "Conversation request succeeded itemCount=" + items.size)
                    conversations = items.map { convo ->
                        val title = convo.title?.takeIf(String::isNotBlank)
                            ?: convo.user?.fullName?.takeIf(String::isNotBlank)
                            ?: convo.group?.name?.takeIf(String::isNotBlank)
                            ?: "VK · ${convo.id}"
                        NativeConversation(
                            peerId = convo.id,
                            title = title,
                            preview = convo.lastMessage?.text.orEmpty().ifBlank { " " },
                            unread = convo.unreadCount
                        )
                    }
                    if (conversations.isEmpty()) error = "VK вернул пустой список диалогов."
                    loading = false
                }
            )
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text("Сообщения", color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
                Text("Нативная история сообщений", color = NativeMuted, fontSize = 12.sp)
            }
            TextButton(onClick = onOpenWebMessages) {
                Text("Открыть VK", color = NativePink)
            }
            IconButton(onClick = { reload++ }) {
                Icon(Icons.Default.Refresh, null, tint = NativePink)
            }
        }
        when {
            legacyToken == null -> Column(
                Modifier.fillMaxWidth().padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                NativeAuthRequired(onSignIn)
                OutlinedButton(onClick = onOpenWebMessages) { Text("Открыть сообщения VK") }
            }
            loading && conversations.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = NativePink)
            }
            error != null -> Column(
                Modifier.fillMaxWidth().padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                NativeError(error!!) { reload++ }
                Button(
                    onClick = onOpenWebMessages,
                    colors = ButtonDefaults.buttonColors(containerColor = NativePink)
                ) { Text("Открыть сообщения VK") }
            }
            else -> LazyColumn(
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(conversations, key = { it.peerId }) { item ->
                    Surface(
                        modifier = Modifier.fillMaxWidth().clickable { onOpenConversation(item.peerId, item.title) },
                        color = NativeCard,
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                            Box(
                                Modifier.size(44.dp).clip(CircleShape).background(Color(0xFF35152E)),
                                contentAlignment = Alignment.Center
                            ) { Icon(Icons.Default.ChatBubbleOutline, null, tint = NativePink) }
                            Column(Modifier.weight(1f).padding(start = 12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Text(item.title, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                Text(item.preview, color = NativeMuted, fontSize = 12.sp, maxLines = 1)
                            }
                            if (item.unread > 0) {
                                Surface(color = NativePink, shape = CircleShape) {
                                    Text(item.unread.toString(), Modifier.padding(horizontal = 8.dp, vertical = 4.dp), color = Color.White, fontSize = 11.sp)
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

private data class NativeMessage(val id: Long, val text: String, val fromMe: Boolean, val timestamp: Long)

@Composable
fun YagodkaNativeChatScreen(
    peerId: Long,
    title: String,
    authRevision: Int,
    onBack: () -> Unit,
    onOpenWebMessages: () -> Unit
) {
    val legacyToken = remember(authRevision) { UserConfig.accessToken.takeIf(String::isNotBlank) }
    val ownUserId = remember(authRevision) { UserConfig.userId.takeIf { it > 0L } }
    val messagesUseCase = org.koin.compose.koinInject<dev.meloda.fast.domain.MessagesUseCase>()
    var messages by remember { mutableStateOf<List<NativeMessage>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }
    var draft by remember(peerId) { mutableStateOf("") }
    var sending by remember { mutableStateOf(false) }
    var sendError by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    fun sendDraft() {
        val text = draft.trim()
        if (legacyToken == null || text.isEmpty() || sending) return
        scope.launch {
            messagesUseCase.sendMessage(
                peerId = peerId,
                randomId = Random.nextLong(1L, Long.MAX_VALUE),
                message = text,
                forward = null,
                attachments = null,
                formatData = null
            ).collect { state ->
                state.processState(
                    loading = { sending = true },
                    error = { failure ->
                        sendError = "Не удалось отправить сообщение: $failure"
                        sending = false
                    },
                    success = {
                        draft = ""
                        sendError = null
                        sending = false
                        reload++
                    }
                )
            }
        }
    }

    LaunchedEffect(legacyToken, peerId, authRevision, reload) {
        messages = emptyList()
        error = null
        if (legacyToken == null) {
            YagodkaDiagnostics.record("MESSAGES_NATIVE", "History request skipped: no native API session")
            return@LaunchedEffect
        }
        YagodkaDiagnostics.record("MESSAGES_NATIVE", "History request started count=50")
        loading = true
        messagesUseCase.getMessagesHistory(
            convoId = peerId,
            count = 50,
            offset = 0
        ).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    YagodkaDiagnostics.record("MESSAGES_NATIVE_ERROR", "History request failed: $failure")
                    error = "Не удалось загрузить историю: $failure"
                    loading = false
                },
                success = { history ->
                    YagodkaDiagnostics.record("MESSAGES_NATIVE", "History request succeeded itemCount=" + history.messages.size)
                    messages = history.messages.asReversed().map { message ->
                        NativeMessage(
                            id = message.id,
                            text = message.text.orEmpty(),
                            fromMe = message.isOut || (ownUserId != null && message.fromId == ownUserId),
                            timestamp = message.date.toLong()
                        )
                    }
                    val latestMessageId = history.messages.maxOfOrNull { it.id } ?: 0L
                    if (latestMessageId > 0L) {
                        messagesUseCase.markAsRead(peerId, latestMessageId).collect { readState ->
                            readState.processState(
                                loading = {},
                                error = {},
                                success = {}
                            )
                        }
                    }
                    loading = false
                }
            )
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, "Назад", tint = NativeWhite) }
            Text(title, color = NativeWhite, fontSize = 18.sp, fontWeight = FontWeight.Bold)
        }
        when {
            legacyToken == null -> NativeAuthRequired(onOpenWebMessages)
            loading -> Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = NativePink)
            }
            error != null -> Column(
                Modifier.weight(1f).fillMaxWidth().padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                NativeError(error!!) { reload++ }
                Button(
                    onClick = onOpenWebMessages,
                    colors = ButtonDefaults.buttonColors(containerColor = NativePink)
                ) { Text("Открыть этот чат в VK") }
            }
            messages.isEmpty() -> Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.Center) {
                Text("Сообщений пока нет", color = NativeMuted)
            }
            else -> LazyColumn(
                Modifier.weight(1f).fillMaxWidth(),
                contentPadding = PaddingValues(14.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(messages, key = { it.id }) { message ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = if (message.fromMe) Arrangement.End else Arrangement.Start) {
                        Surface(
                            color = if (message.fromMe) Color(0xFF55204C) else NativeCard,
                            shape = RoundedCornerShape(16.dp)
                        ) {
                            Text(message.text.ifBlank { " " }, Modifier.widthIn(max = 300.dp).padding(12.dp), color = NativeWhite, fontSize = 13.sp)
                        }
                    }
                }
            }
        }
        sendError?.let { errorText ->
            Text(errorText, Modifier.fillMaxWidth().padding(horizontal = 14.dp), color = Color(0xFFFF8A9B), fontSize = 11.sp)
        }
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            OutlinedTextField(
                value = draft,
                onValueChange = { draft = it },
                modifier = Modifier.weight(1f),
                enabled = legacyToken != null && !sending,
                placeholder = { Text("Сообщение") },
                shape = RoundedCornerShape(22.dp),
                singleLine = true
            )
            Spacer(Modifier.width(8.dp))
            FilledIconButton(
                onClick = ::sendDraft,
                enabled = legacyToken != null && draft.isNotBlank() && !sending,
                colors = IconButtonDefaults.filledIconButtonColors(containerColor = NativePink)
            ) {
                if (sending) CircularProgressIndicator(Modifier.size(18.dp), color = NativeWhite, strokeWidth = 2.dp)
                else Icon(Icons.Default.Send, "Отправить", tint = NativeWhite)
            }
        }
        Text(
            "Отправка использует текущую native-сессию VK.",
            Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
            color = NativeMuted,
            fontSize = 10.sp
        )
    }
}

@Composable
private fun NativeAuthRequired(onSignIn: () -> Unit) {
    Surface(Modifier.fillMaxWidth(), color = NativeCard, shape = RoundedCornerShape(18.dp)) {
        Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(9.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text("Нужна авторизация VK", color = NativeWhite, fontWeight = FontWeight.Bold)
            Text("Официальный вход открывает страницы VK. Для нативных сообщений нужна ранее сохранённая сессия Fast Messenger.", color = NativeMuted, fontSize = 12.sp)
            Button(onClick = onSignIn, colors = ButtonDefaults.buttonColors(containerColor = NativePink)) { Text("Открыть VK") }
        }
    }
}

@Composable
private fun NativeError(message: String, onRetry: () -> Unit) {
    Column(
        Modifier.fillMaxWidth().padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(message, color = NativeMuted, fontSize = 13.sp)
        OutlinedButton(onClick = onRetry) { Text("Повторить") }
    }
}

@Composable
private fun NativeInfoRow(label: String, value: String) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(label, color = NativeMuted, fontSize = 12.sp)
        Text(value, color = NativeWhite, fontSize = 12.sp)
    }
}


@Composable
fun YagodkaNativeFriendsScreen(
    authRevision: Int,
    onSignIn: () -> Unit,
    onOpenUser: (Long) -> Unit
) {
    val hasNativeSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val friendsUseCase = org.koin.compose.koinInject<dev.meloda.fast.domain.FriendsUseCase>()
    var friends by remember { mutableStateOf<List<dev.meloda.fast.model.api.domain.VkUser>>(emptyList()) }
    var directoryMode by remember { mutableStateOf("friends") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var reload by remember { mutableIntStateOf(0) }
    var page by remember { mutableIntStateOf(0) }
    var hasMore by remember { mutableStateOf(false) }
    val pageSize = 100
    val scope = rememberCoroutineScope()
    val friendActionLoading = remember { mutableStateMapOf<Long, Boolean>() }
    val friendActionErrors = remember { mutableStateMapOf<Long, String>() }

    LaunchedEffect(hasNativeSession, authRevision, reload, directoryMode, page) {
        if (page == 0) friends = emptyList()
        error = null
        if (!hasNativeSession) {
            YagodkaDiagnostics.record("FRIENDS_NATIVE", "Directory request skipped: no native API session")
            return@LaunchedEffect
        }
        val modeTitle = when (directoryMode) {
            "incoming" -> "friends.getRequests incoming"
            "outgoing" -> "friends.getRequests outgoing"
            "suggestions" -> "friends.getSuggestions"
            "followers" -> "users.getFollowers"
            "online" -> "friends.get order=online"
            else -> "friends.get"
        }
        YagodkaDiagnostics.record("FRIENDS_NATIVE", "$modeTitle started")
        val requestFlow = when (directoryMode) {
            "incoming" -> friendsUseCase.getRequests(count = pageSize, offset = page * pageSize, outgoing = false)
            "outgoing" -> friendsUseCase.getRequests(count = pageSize, offset = page * pageSize, outgoing = true)
            "suggestions" -> friendsUseCase.getSuggestions(count = 50, offset = page * 50, filter = "mutual")
            "followers" -> friendsUseCase.getFollowers(userId = UserConfig.userId.takeIf { it > 0L }, count = pageSize, offset = page * pageSize)
            "online" -> friendsUseCase.getFriends(order = "online", count = pageSize, offset = page * pageSize)
            else -> friendsUseCase.getFriends(order = "hints", count = pageSize, offset = page * pageSize)
        }
        requestFlow.collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    YagodkaDiagnostics.record("FRIENDS_NATIVE_ERROR", "$modeTitle failed: $failure")
                    error = "Не удалось загрузить список: $failure"
                    loading = false
                },
                success = { result ->
                    YagodkaDiagnostics.record("FRIENDS_NATIVE", "$modeTitle succeeded count=" + result.size)
                    friends = if (page == 0) result else (friends + result).distinctBy { it.id }
                    hasMore = result.size == if (directoryMode == "suggestions") 50 else pageSize
                    loading = false
                }
            )
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    when (directoryMode) {
                        "incoming" -> "Входящие заявки"
                        "outgoing" -> "Исходящие заявки"
                        "suggestions" -> "Рекомендации"
                        "followers" -> "Подписчики"
                        "online" -> "Друзья онлайн"
                        else -> "Друзья"
                    },
                    color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold
                )
                Text("Нативный VK API · друзья и рекомендации", color = NativeMuted, fontSize = 12.sp)
            }
            IconButton(onClick = { page = 0; hasMore = false; reload++ }, enabled = hasNativeSession && !loading) {
                Icon(Icons.Default.Refresh, null, tint = NativePink)
            }
        }
        if (hasNativeSession) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 10.dp),
                horizontalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                listOf(
                    "friends" to "Друзья",
                    "incoming" to "Входящие",
                    "outgoing" to "Исходящие",
                    "suggestions" to "Советы",
                    "followers" to "Подписчики",
                    "online" to "В сети"
                ).forEach { (mode, label) ->
                    TextButton(
                        onClick = { if (directoryMode != mode) { directoryMode = mode; page = 0; hasMore = false } },
                        enabled = directoryMode != mode,
                        modifier = Modifier.weight(1f)
                    ) { Text(label, color = NativePink, fontSize = 11.sp, maxLines = 1) }
                }
            }
        }
        when {
            !hasNativeSession -> NativeAuthRequired(onSignIn)
            loading && friends.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = NativePink)
            }
            error != null && friends.isEmpty() -> Column(
                Modifier.fillMaxSize().padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                NativeError(error!!) { reload++ }
            }
            friends.isEmpty() && !loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text("Список друзей пуст.", color = NativeMuted)
            }
            else -> LazyColumn(
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(7.dp)
            ) {
                items(friends, key = { it.id }) { friend ->
                    Surface(
                        modifier = Modifier.fillMaxWidth(),
                        color = NativeCard,
                        shape = RoundedCornerShape(14.dp)
                    ) {
                        Column(
                            Modifier.fillMaxWidth().padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Row(modifier = Modifier.fillMaxWidth().clickable { onOpenUser(friend.id) }, verticalAlignment = Alignment.CenterVertically) {
                                Box(
                                    Modifier.size(44.dp).clip(CircleShape).background(Color(0xFF35152E)),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Text(
                                        (friend.firstName.firstOrNull()?.toString() ?: "") +
                                            (friend.lastName.firstOrNull()?.toString() ?: ""),
                                        color = NativePink,
                                        fontWeight = FontWeight.Bold
                                    )
                                }
                                Column(Modifier.weight(1f).padding(start = 12.dp)) {
                                    Text(friend.fullName.ifBlank { "Пользователь VK" }, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                    Text("ID: ${friend.id}", color = NativeMuted, fontSize = 11.sp)
                                }
                                Text(
                                    if (friend.onlineStatus.isOnline()) "В сети" else "Не в сети",
                                    color = if (friend.onlineStatus.isOnline()) Color(0xFF7ED9A4) else NativeMuted,
                                    fontSize = 11.sp
                                )
                            }
                            if (directoryMode != "friends") {
                                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    if (directoryMode == "incoming") {
                                        Button(
                                            enabled = friendActionLoading[friend.id] != true,
                                            onClick = {
                                                scope.launch {
                                                    friendActionLoading[friend.id] = true
                                                    friendActionErrors.remove(friend.id)
                                                    friendsUseCase.addFriend(friend.id).collect { actionState ->
                                                        actionState.processState(
                                                            error = { failure -> friendActionErrors[friend.id] = "Не удалось принять заявку: $failure" },
                                                            success = { friends = friends.filterNot { it.id == friend.id } }
                                                        )
                                                    }
                                                    friendActionLoading.remove(friend.id)
                                                }
                                            },
                                            colors = ButtonDefaults.buttonColors(containerColor = NativePink)
                                        ) { Text("Принять") }
                                    }
                                    if (directoryMode == "suggestions") {
                                        Button(
                                            enabled = friendActionLoading[friend.id] != true,
                                            onClick = {
                                                scope.launch {
                                                    friendActionLoading[friend.id] = true
                                                    friendActionErrors.remove(friend.id)
                                                    friendsUseCase.addFriend(friend.id).collect { actionState ->
                                                        actionState.processState(
                                                            error = { failure -> friendActionErrors[friend.id] = "Не удалось добавить: $failure" },
                                                            success = { friends = friends.filterNot { it.id == friend.id } }
                                                        )
                                                    }
                                                    friendActionLoading.remove(friend.id)
                                                }
                                            },
                                            colors = ButtonDefaults.buttonColors(containerColor = NativePink)
                                        ) { Text("Добавить") }
                                    }
                                    if (directoryMode == "incoming" || directoryMode == "outgoing") {
                                        OutlinedButton(
                                            enabled = friendActionLoading[friend.id] != true,
                                            onClick = {
                                                scope.launch {
                                                    friendActionLoading[friend.id] = true
                                                    friendActionErrors.remove(friend.id)
                                                    friendsUseCase.deleteFriend(friend.id).collect { actionState ->
                                                        actionState.processState(
                                                            error = { failure -> friendActionErrors[friend.id] = if (directoryMode == "incoming") "Не удалось отклонить: $failure" else "Не удалось отменить: $failure" },
                                                            success = { friends = friends.filterNot { it.id == friend.id } }
                                                        )
                                                    }
                                                    friendActionLoading.remove(friend.id)
                                                }
                                            }
                                        ) { Text(if (directoryMode == "incoming") "Отклонить" else "Отменить") }
                                    }
                                }
                                friendActionErrors[friend.id]?.let { Text(it, color = Color(0xFFFF8A9B), fontSize = 11.sp) }
                            }
                        }
                    }
                }
                item {
                    when {
                        loading -> Box(Modifier.fillMaxWidth().padding(12.dp), contentAlignment = Alignment.Center) {
                            CircularProgressIndicator(modifier = Modifier.size(20.dp), color = NativePink)
                        }
                        error != null -> TextButton(onClick = { reload++ }, modifier = Modifier.fillMaxWidth()) {
                            Text("Ошибка загрузки. Повторить", color = NativePink)
                        }
                        hasMore -> OutlinedButton(onClick = { page++ }, modifier = Modifier.fillMaxWidth()) {
                            Text("Загрузить ещё", color = NativePink)
                        }
                        page > 0 -> Text("Это весь доступный список.", color = NativeMuted, fontSize = 11.sp)
                    }
                }
            }
        }
    }
}


@Composable
fun YagodkaNativeCommunitiesScreen(
    authRevision: Int,
    onSignIn: () -> Unit,
    onOpenWeb: () -> Unit
) {
    val hasNativeSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val groupsUseCase = org.koin.compose.koinInject<dev.meloda.fast.domain.GroupsUseCase>()
    val scope = rememberCoroutineScope()
    var query by remember { mutableStateOf("") }
    var selectedGroupType by remember { mutableStateOf<String?>(null) }
    var cityIdInput by remember { mutableStateOf("") }
    var countryIdInput by remember { mutableStateOf("") }
    var filterError by remember { mutableStateOf<String?>(null) }
    var groups by remember { mutableStateOf<List<dev.meloda.fast.model.api.domain.VkGroupDomain>>(emptyList()) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var searchRevision by remember { mutableIntStateOf(0) }
    var searchPage by remember { mutableIntStateOf(0) }
    var searchRetry by remember { mutableIntStateOf(0) }
    var searchHasMore by remember { mutableStateOf(false) }
    val groupActionLoading = remember { mutableStateMapOf<Long, Boolean>() }
    val groupActionErrors = remember { mutableStateMapOf<Long, String>() }
    val expandedGroups = remember { mutableStateMapOf<Long, Boolean>() }
    val groupMembers = remember { mutableStateMapOf<Long, List<dev.meloda.fast.model.api.domain.VkUser>>() }
    val groupMembersLoading = remember { mutableStateMapOf<Long, Boolean>() }
    val groupMembersErrors = remember { mutableStateMapOf<Long, String>() }

    fun loadGroupMembers(groupId: Long) {
        if (groupMembersLoading[groupId] == true) return
        scope.launch {
            groupMembersLoading[groupId] = true
            groupMembersErrors.remove(groupId)
            try {
                groupsUseCase.getMembers(groupId, count = 10, offset = 0).collect { membersState ->
                    membersState.processState(
                        error = { failure ->
                            groupMembersErrors[groupId] = "Не удалось загрузить участников: $failure"
                        },
                        success = { members -> groupMembers[groupId] = members }
                    )
                }
            } catch (failure: Exception) {
                groupMembersErrors[groupId] =
                    "Не удалось загрузить участников: ${failure.message ?: "ошибка сети"}"
            } finally {
                groupMembersLoading.remove(groupId)
            }
        }
    }

    LaunchedEffect(hasNativeSession, authRevision, searchRevision, searchPage, searchRetry) {
        if (!hasNativeSession || searchRevision == 0 || query.isBlank()) return@LaunchedEffect
        if (searchPage == 0) {
            groups = emptyList()
            searchHasMore = false
        }
        error = null
        loading = true
        YagodkaDiagnostics.record(
            "GROUPS_NATIVE",
            "groups.search started page=$searchPage queryLength=${query.trim().length}"
        )
        try {
            groupsUseCase.search(\n                query = query.trim(), count = 40, offset = searchPage * 40,\n                type = selectedGroupType, cityId = cityIdInput.toLongOrNull(), countryId = countryIdInput.toLongOrNull()\n            ).collect { state ->
                state.processState(
                    loading = { loading = true },
                    error = { failure ->
                        YagodkaDiagnostics.record("GROUPS_NATIVE_ERROR", "groups.search failed: $failure")
                        error = "Не удалось выполнить поиск сообществ: $failure"
                        loading = false
                    },
                    success = { result ->
                        YagodkaDiagnostics.record(
                            "GROUPS_NATIVE",
                            "groups.search succeeded page=$searchPage count=${result.size}"
                        )
                        groups = if (searchPage == 0) result else
                            (groups + result).distinctBy { it.id }
                        searchHasMore = result.size >= 40
                        loading = false
                    }
                )
            }
        } catch (failure: Exception) {
            error = "Не удалось выполнить поиск сообществ: ${failure.message ?: "ошибка сети"}"
            loading = false
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text("Сообщества", color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
                Text("Нативный поиск VK · groups.search", color = NativeMuted, fontSize = 12.sp)
            }
            TextButton(onClick = onOpenWeb) { Text("VK", color = NativePink) }
        }
        if (!hasNativeSession) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                NativeAuthRequired(onSignIn)
                OutlinedButton(onClick = onOpenWeb, modifier = Modifier.fillMaxWidth()) { Text("Открыть сообщества VK") }
            }
        } else {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 14.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                OutlinedTextField(
                    value = query,
                    onValueChange = { query = it },
                    modifier = Modifier.weight(1f),
                    singleLine = true,
                    placeholder = { Text("Название сообщества") },
                    shape = RoundedCornerShape(16.dp)
                )
                IconButton(
                    onClick = {
                        val city = cityIdInput.trim().takeIf(String::isNotEmpty)?.toLongOrNull()
                        val country = countryIdInput.trim().takeIf(String::isNotEmpty)?.toLongOrNull()
                        val invalid = (cityIdInput.isNotBlank() && (city == null || city <= 0L)) ||
                            (countryIdInput.isNotBlank() && (country == null || country <= 0L))
                        if (invalid) {
                            filterError = "ID города и страны должны быть положительными числами."
                        } else {
                            filterError = null
                            searchPage = 0
                            searchRevision++
                        }
                    },
                    enabled = query.isNotBlank() && !loading
                ) { Icon(Icons.Default.Search, "Найти", tint = NativePink) }
            }
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 12.dp),
                horizontalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                listOf("Все" to null, "Группы" to "group", "Публичные" to "page", "События" to "event").forEach { (label, value) ->
                    TextButton(onClick = { selectedGroupType = value }) {
                        Text(label, color = if (selectedGroupType == value) NativePink else NativeMuted, fontSize = 11.sp)
                    }
                }
            }
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 14.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                OutlinedTextField(
                    value = cityIdInput,
                    onValueChange = { cityIdInput = it.filter(Char::isDigit) },
                    modifier = Modifier.weight(1f),
                    singleLine = true,
                    label = { Text("ID города") },
                    shape = RoundedCornerShape(14.dp)
                )
                OutlinedTextField(
                    value = countryIdInput,
                    onValueChange = { countryIdInput = it.filter(Char::isDigit) },
                    modifier = Modifier.weight(1f),
                    singleLine = true,
                    label = { Text("ID страны") },
                    shape = RoundedCornerShape(14.dp)
                )
            }
            filterError?.let { Text(it, Modifier.padding(horizontal = 16.dp), color = Color(0xFFFF8A9B), fontSize = 11.sp) }
            when {
                loading && groups.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = NativePink)
                }
                error != null && groups.isEmpty() -> NativeError(error!!) { searchPage = 0; searchRevision++ }
                groups.isEmpty() && !loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text(
                        if (searchRevision == 0) "Введите название сообщества для поиска." else "Сообщества не найдены.",
                        color = NativeMuted
                    )
                }
                else -> LazyColumn(
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(groups, key = { it.id }) { group ->
                        Surface(
                            modifier = Modifier.fillMaxWidth(),
                            color = NativeCard,
                            shape = RoundedCornerShape(15.dp)
                        ) {
                            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                Text(group.name, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                Text("vk.com/${group.screenName}", color = NativePink, fontSize = 12.sp)
                                group.membersCount?.let {
                                    Text("${it} участников", color = NativeMuted, fontSize = 11.sp)
                                }
                                TextButton(
                                    onClick = {
                                        val expand = expandedGroups[group.id] != true
                                        expandedGroups[group.id] = expand
                                        if (expand && group.id !in groupMembers) {
                                            loadGroupMembers(group.id)
                                        }
                                    }
                                ) {
                                    Text(if (expandedGroups[group.id] == true) "Скрыть участников" else "Показать участников", color = NativePink)
                                }
                                if (expandedGroups[group.id] == true) {
                                    when {
                                        groupMembersLoading[group.id] == true -> CircularProgressIndicator(
                                            modifier = Modifier.size(18.dp),
                                            strokeWidth = 2.dp,
                                            color = NativePink
                                        )
                                        groupMembersErrors[group.id] != null -> Column(
                                            verticalArrangement = Arrangement.spacedBy(4.dp)
                                        ) {
                                            Text(
                                                groupMembersErrors[group.id] ?: "",
                                                color = Color(0xFFFF8A9B),
                                                fontSize = 11.sp
                                            )
                                            TextButton(
                                                enabled = groupMembersLoading[group.id] != true,
                                                onClick = { loadGroupMembers(group.id) }
                                            ) { Text("Повторить", color = NativePink) }
                                        }
                                        groupMembers[group.id].orEmpty().isEmpty() -> Text(
                                            "Список участников пока пуст или недоступен.",
                                            color = NativeMuted,
                                            fontSize = 11.sp
                                        )
                                        else -> Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                                            Text("Участники", color = NativeWhite, fontWeight = FontWeight.SemiBold, fontSize = 12.sp)
                                            groupMembers[group.id].orEmpty().take(10).forEach { member ->
                                                Row(
                                                    Modifier.fillMaxWidth(),
                                                    verticalAlignment = Alignment.CenterVertically
                                                ) {
                                                    Text(member.fullName, color = NativeWhite, fontSize = 12.sp, modifier = Modifier.weight(1f))
                                                    Text(if (member.onlineStatus.isOnline()) "В сети" else "Не в сети", color = NativeMuted, fontSize = 10.sp)
                                                }
                                            }
                                            Text("Показаны первые 10 участников. Данные ограничены настройками приватности VK.", color = NativeMuted, fontSize = 10.sp)
                                        }
                                    }
                                }
                                OutlinedButton(
                                    enabled = groupActionLoading[group.id] != true,
                                    onClick = {
                                        if (groupActionLoading[group.id] == true) return@OutlinedButton
                                        scope.launch {
                                            groupActionLoading[group.id] = true
                                            groupActionErrors.remove(group.id)
                                            try {
                                                var isMember = group.isMember
                                                if (isMember == null && UserConfig.userId > 0L) {
                                                    groupsUseCase.isMember(group.id, UserConfig.userId).collect { membershipState ->
                                                        membershipState.processState(
                                                            error = { failure ->
                                                                groupActionErrors[group.id] = "Не удалось проверить подписку: $failure"
                                                            },
                                                            success = { value -> isMember = value }
                                                        )
                                                    }
                                                }
                                                if (isMember == null) {
                                                    groupActionErrors[group.id] =
                                                        "Не удалось определить статус участия. Повторите попытку."
                                                    return@launch
                                                }
                                                val joining = !isMember!!
                                                val operation = if (joining) groupsUseCase.join(group.id) else groupsUseCase.leave(group.id)
                                                operation.collect { actionState ->
                                                    actionState.processState(
                                                        error = { failure ->
                                                            groupActionErrors[group.id] = if (joining)
                                                                "Не удалось вступить: $failure" else "Не удалось выйти: $failure"
                                                        },
                                                        success = {
                                                            groups = groups.map { current ->
                                                                if (current.id == group.id) current.copy(
                                                                    isMember = joining,
                                                                    membersCount = current.membersCount?.let { count ->
                                                                        if (joining) count + 1 else (count - 1).coerceAtLeast(0)
                                                                    }
                                                                ) else current
                                                            }
                                                            groupActionErrors.remove(group.id)
                                                            YagodkaDiagnostics.record(
                                                                "GROUPS_NATIVE",
                                                                "membership changed groupId=${group.id} joined=$joining"
                                                            )
                                                        }
                                                    )
                                                }
                                            } catch (failure: Exception) {
                                                groupActionErrors[group.id] =
                                                    "Не удалось выполнить действие: ${failure.message ?: "ошибка сети"}"
                                            } finally {
                                                groupActionLoading.remove(group.id)
                                            }
                                        }
                                    }
                                ) {
                                    if (groupActionLoading[group.id] == true) {
                                        CircularProgressIndicator(modifier = Modifier.size(16.dp), strokeWidth = 2.dp)
                                    } else {
                                        Text(if (group.isMember == true) "Выйти из сообщества" else "Вступить в сообщество")
                                    }
                                }
                                groupActionErrors[group.id]?.let {
                                    Text(it, color = Color(0xFFFF8A9B), fontSize = 11.sp)
                                }
                            }
                        }
                    }
                    item {
                        when {
                            loading -> Box(
                                Modifier.fillMaxWidth().padding(14.dp),
                                contentAlignment = Alignment.Center
                            ) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(20.dp),
                                    color = NativePink
                                )
                            }
                            error != null -> TextButton(
                                onClick = { searchRetry++ },
                                modifier = Modifier.fillMaxWidth()
                            ) { Text("Не удалось загрузить. Повторить", color = NativePink) }
                            searchHasMore -> OutlinedButton(
                                onClick = { searchPage++ },
                                modifier = Modifier.fillMaxWidth()
                            ) { Text("Загрузить ещё", color = NativePink) }
                            searchPage > 0 -> Text(
                                "Показаны все найденные сообщества.",
                                color = NativeMuted,
                                fontSize = 11.sp
                            )
                        }
                    }
                }
            }
        }
    }
}


@Composable
fun YagodkaNativeUserSearchScreen(authRevision: Int, onSignIn: () -> Unit, onOpenUser: (Long) -> Unit) {
    val hasNativeSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val usersUseCase = koinInject<dev.meloda.fast.domain.UsersDirectoryUseCase>()
    var query by remember { mutableStateOf("") }
    var cityIdText by remember { mutableStateOf("") }
    var countryIdText by remember { mutableStateOf("") }
    var onlineOnly by remember { mutableStateOf(false) }
    var photoOnly by remember { mutableStateOf(false) }
    var sortByRegistration by remember { mutableStateOf(false) }
    var users by remember { mutableStateOf<List<dev.meloda.fast.model.api.domain.VkUser>>(emptyList()) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var filterError by remember { mutableStateOf<String?>(null) }
    var revision by remember { mutableIntStateOf(0) }
    var page by remember { mutableIntStateOf(0) }
    var hasMore by remember { mutableStateOf(false) }
    val pageSize = 30
    val cityId = cityIdText.toLongOrNull()?.takeIf { it > 0L }
    val countryId = countryIdText.toLongOrNull()?.takeIf { it > 0L }

    fun submitSearch() {
        val normalizedQuery = query.trim()
        val invalidCity = cityIdText.isNotBlank() && cityId == null
        val invalidCountry = countryIdText.isNotBlank() && countryId == null
        if (invalidCity || invalidCountry) {
            filterError = "ID города и страны должны быть положительными числами."
            return
        }
        filterError = null
        users = emptyList()
        error = null
        page = 0
        hasMore = false
        revision++
    }

    LaunchedEffect(authRevision, revision, page) {
        val normalizedQuery = query.trim()
        if (!hasNativeSession || normalizedQuery.isBlank()) {
            users = emptyList()
            loading = false
            return@LaunchedEffect
        }
        error = null
        loading = true
        usersUseCase.search(
            query = normalizedQuery,
            count = pageSize,
            offset = page * pageSize,
            online = true.takeIf { onlineOnly },
            hasPhoto = true.takeIf { photoOnly },
            sort = if (sortByRegistration) 1 else 0,
            cityId = cityId,
            countryId = countryId
        ).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure -> error = "Не удалось выполнить поиск пользователей: $failure"; loading = false },
                success = { result ->
                    users = if (page == 0) result else (users + result).distinctBy { it.id }
                    hasMore = result.size == pageSize
                    loading = false
                }
            )
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Text("Поиск пользователей", Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 14.dp), color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        if (!hasNativeSession) NativeAuthRequired(onSignIn) else {
            Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(value = query, onValueChange = { query = it }, modifier = Modifier.weight(1f), singleLine = true, placeholder = { Text("Имя или фамилия") }, leadingIcon = { Icon(Icons.Default.Search, null) }, shape = RoundedCornerShape(16.dp))
                Spacer(Modifier.width(8.dp))
                Button(onClick = ::submitSearch, enabled = query.isNotBlank() && !loading, colors = ButtonDefaults.buttonColors(containerColor = NativePink)) { Text("Найти") }
            }
            Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                    FilterChip(selected = onlineOnly, onClick = { onlineOnly = !onlineOnly }, label = { Text("Только онлайн") })
                    FilterChip(selected = photoOnly, onClick = { photoOnly = !photoOnly }, label = { Text("С фотографией") })
                    FilterChip(selected = sortByRegistration, onClick = { sortByRegistration = !sortByRegistration }, label = { Text(if (sortByRegistration) "По регистрации" else "По рейтингу") })
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(value = cityIdText, onValueChange = { cityIdText = it.filter(Char::isDigit).take(12) }, modifier = Modifier.weight(1f), singleLine = true, label = { Text("ID города") }, placeholder = { Text("Не задан") })
                    OutlinedTextField(value = countryIdText, onValueChange = { countryIdText = it.filter(Char::isDigit).take(12) }, modifier = Modifier.weight(1f), singleLine = true, label = { Text("ID страны") }, placeholder = { Text("Не задана") })
                }
                Text("Фильтры применяются при нажатии «Найти». ID города и страны можно узнать из публичных данных VK.", color = NativeMuted, fontSize = 10.sp)
                filterError?.let { Text(it, color = Color(0xFFFF8A9B), fontSize = 11.sp) }
            }
            when {
                loading && users.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = NativePink) }
                error != null && users.isEmpty() -> NativeError(error!!) { revision++ }
                users.isEmpty() && query.isNotBlank() && !loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { Text("Пользователи не найдены или скрыты настройками приватности.", color = NativeMuted) }
                users.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { Text("Введите имя или фамилию для поиска.", color = NativeMuted) }
                else -> LazyColumn(contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(users, key = { it.id }) { user ->
                        Surface(Modifier.fillMaxWidth().clickable { onOpenUser(user.id) }, color = NativeCard, shape = RoundedCornerShape(14.dp)) {
                            Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(44.dp).clip(CircleShape).background(Color(0xFF35152E)), contentAlignment = Alignment.Center) {
                                    Text((user.firstName.firstOrNull()?.toString() ?: "") + (user.lastName.firstOrNull()?.toString() ?: ""), color = NativePink, fontWeight = FontWeight.Bold)
                                }
                                Column(Modifier.weight(1f).padding(start = 12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                    Text(user.fullName.ifBlank { "Пользователь VK" }, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                    Text("ID: ${user.id}", color = NativeMuted, fontSize = 11.sp)
                                }
                                Text(if (user.onlineStatus.isOnline()) "В сети" else " ", color = Color(0xFF7ED9A4), fontSize = 11.sp)
                            }
                        }
                    }
                    item {
                        when {
                            loading -> Box(Modifier.fillMaxWidth().padding(12.dp), contentAlignment = Alignment.Center) { CircularProgressIndicator(Modifier.size(20.dp), color = NativePink) }
                            error != null -> TextButton(onClick = { revision++ }, modifier = Modifier.fillMaxWidth()) { Text("Ошибка загрузки. Повторить", color = NativePink) }
                            hasMore -> OutlinedButton(onClick = { page++ }, modifier = Modifier.fillMaxWidth()) { Text("Загрузить ещё", color = NativePink) }
                        }
                    }
                }
            }
        }
    }
}

@Composable
@Composable
fun YagodkaNativeUserProfileScreen(userId: Long, authRevision: Int, onBack: () -> Unit) {
    val hasNativeSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val loadUser = koinInject<dev.meloda.fast.domain.LoadUserByIdUseCase>()
    val friendsUseCase = koinInject<dev.meloda.fast.domain.FriendsUseCase>()
    val scope = rememberCoroutineScope()
    var user by remember(userId, authRevision) { mutableStateOf<dev.meloda.fast.model.api.domain.VkUser?>(null) }
    var loading by remember(userId, authRevision) { mutableStateOf(false) }
    var error by remember(userId, authRevision) { mutableStateOf<String?>(null) }
    var reload by remember(userId) { mutableIntStateOf(0) }
    var friendStatus by remember(userId, authRevision) { mutableStateOf<Int?>(null) }
    var friendStatusLoading by remember(userId, authRevision) { mutableStateOf(false) }
    var friendActionLoading by remember(userId, authRevision) { mutableStateOf(false) }
    var friendActionError by remember(userId, authRevision) { mutableStateOf<String?>(null) }
    var friendActionMessage by remember(userId, authRevision) { mutableStateOf<String?>(null) }
    var friendStatusRevision by remember(userId) { mutableIntStateOf(0) }

    LaunchedEffect(userId, authRevision, friendStatusRevision, user?.id) {
        if (!hasNativeSession || user == null || userId <= 0L) return@LaunchedEffect
        friendStatusLoading = true
        friendsUseCase.areFriends(listOf(userId)).collect { state ->
            state.processState(
                loading = { friendStatusLoading = true },
                error = { failure ->
                    friendActionError = "Не удалось проверить связь с пользователем: $failure"
                    friendStatusLoading = false
                },
                success = { statuses ->
                    friendStatus = statuses.firstOrNull { it.userId == userId }?.status
                    friendStatusLoading = false
                }
            )
        }
    }

    fun performFriendAction() {
        val currentStatus = friendStatus ?: return
        if (friendActionLoading) return
        scope.launch {
            friendActionLoading = true
            friendActionError = null
            friendActionMessage = null
            val operation = if (currentStatus == 0 || currentStatus == 2) friendsUseCase.addFriend(userId) else friendsUseCase.deleteFriend(userId)
            operation.collect { state ->
                state.processState(
                    loading = { friendActionLoading = true },
                    error = { failure -> friendActionError = "VK не выполнил действие: $failure"; friendActionLoading = false },
                    success = {
                        friendActionMessage = when (currentStatus) {
                            0 -> "Заявка отправлена или добавление подтверждено VK."
                            1 -> "Исходящая заявка отменена."
                            2 -> "Заявка принята."
                            else -> "Пользователь удалён из друзей."
                        }
                        friendActionLoading = false
                        friendStatusRevision++
                    }
                )
            }
        }
    }

    LaunchedEffect(userId, authRevision, reload) {
        user = null; error = null
        if (!hasNativeSession || userId <= 0L) return@LaunchedEffect
        loadUser(userId).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure -> error = "Не удалось загрузить профиль: $failure"; loading = false },
                success = { result -> user = result; loading = false }
            )
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground).padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, "Назад", tint = NativeWhite) }
            Text("Профиль пользователя", color = NativeWhite, fontSize = 21.sp, fontWeight = FontWeight.Bold)
        }
        when {
            !hasNativeSession -> NativeAuthRequired(onBack)
            loading && user == null -> Box(Modifier.fillMaxWidth().weight(1f), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = NativePink) }
            error != null && user == null -> NativeError(error!!) { reload++ }
            user != null -> {
                val profile = requireNotNull(user)
                Box(Modifier.size(88.dp).clip(CircleShape).background(Color(0xFF35152E)), contentAlignment = Alignment.Center) {
                    Text((profile.firstName.firstOrNull()?.toString() ?: "") + (profile.lastName.firstOrNull()?.toString() ?: ""), color = NativePink, fontSize = 25.sp, fontWeight = FontWeight.Bold)
                }
                Text(profile.fullName.ifBlank { "Пользователь VK" }, color = NativeWhite, fontSize = 23.sp, fontWeight = FontWeight.Bold)
                Text("VK ID: ${profile.id}", color = NativeMuted, fontSize = 12.sp)
                Surface(Modifier.fillMaxWidth(), color = NativeCard, shape = RoundedCornerShape(16.dp)) {
                    Column(Modifier.padding(15.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        NativeInfoRow("Статус", if (profile.onlineStatus.isOnline()) "В сети" else "Не в сети")
                        profile.birthday?.takeIf(String::isNotBlank)?.let { NativeInfoRow("Дата рождения", it) }
                        profile.lastSeenStatus?.takeIf(String::isNotBlank)?.let { NativeInfoRow("Последняя активность", it) }
                        NativeInfoRow("Связь", when (friendStatus) {
                            0 -> "Не в друзьях"
                            1 -> "Заявка отправлена"
                            2 -> "Входящая заявка"
                            3 -> "В друзьях"
                            else -> if (friendStatusLoading) "Проверяем…" else "Статус недоступен"
                        })
                        Text("Отображаются только поля, которые VK разрешил вернуть для этого профиля.", color = NativeMuted, fontSize = 11.sp)
                    }
                }
                Button(
                    onClick = ::performFriendAction,
                    enabled = friendStatus != null && !friendStatusLoading && !friendActionLoading,
                    colors = ButtonDefaults.buttonColors(containerColor = NativePink),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    if (friendActionLoading || friendStatusLoading) CircularProgressIndicator(Modifier.size(16.dp), color = NativeWhite, strokeWidth = 2.dp)
                    else Text(when (friendStatus) {
                        0 -> "Добавить в друзья"
                        1 -> "Отменить заявку"
                        2 -> "Принять заявку"
                        3 -> "Удалить из друзей"
                        else -> "Проверить статус"
                    })
                }
                friendActionMessage?.let { Text(it, color = Color(0xFF8FE0B1), fontSize = 12.sp) }
                friendActionError?.let { Text(it, color = Color(0xFFFF8A9B), fontSize = 12.sp) }
                OutlinedButton(onClick = { reload++; friendStatusRevision++ }, enabled = !loading && !friendActionLoading) { Icon(Icons.Default.Refresh, null); Spacer(Modifier.width(7.dp)); Text("Обновить профиль") }
            }
            else -> Text("Профиль недоступен.", color = NativeMuted)
        }
    }
}


@Composable
fun YagodkaNativeSubscriptionsScreen(authRevision: Int, onSignIn: () -> Unit, onBack: () -> Unit, onOpenUser: (Long) -> Unit) {
    val hasNativeSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() && UserConfig.userId > 0L }
    val usersUseCase = koinInject<dev.meloda.fast.domain.UsersDirectoryUseCase>()
    val loadUsers = koinInject<dev.meloda.fast.domain.LoadUsersByIdsUseCase>()
    val groupsUseCase = koinInject<dev.meloda.fast.domain.GroupsUseCase>()
    val scope = rememberCoroutineScope()
    var people by remember { mutableStateOf<List<dev.meloda.fast.model.api.domain.VkUser>>(emptyList()) }
    var groups by remember { mutableStateOf<List<dev.meloda.fast.model.api.domain.VkGroupDomain>>(emptyList()) }
    var userCount by remember { mutableIntStateOf(0) }
    var groupCount by remember { mutableIntStateOf(0) }
    var selectedTab by remember { mutableStateOf("people") }
    var loading by remember { mutableStateOf(false) }
    var detailsLoading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var detailsError by remember { mutableStateOf<String?>(null) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(authRevision, reload) {
        people = emptyList(); groups = emptyList(); error = null; detailsError = null
        if (!hasNativeSession) return@LaunchedEffect
        loading = true
        usersUseCase.getSubscriptions(userId = UserConfig.userId, count = 100, offset = 0).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure -> error = "Не удалось загрузить подписки: $failure"; loading = false },
                success = { result ->
                    userCount = result.usersCount
                    groupCount = result.groupsCount
                    loading = false
                    detailsLoading = result.userIds.isNotEmpty() || result.groupIds.isNotEmpty()
                    scope.launch {
                        try {
                            if (result.userIds.isNotEmpty()) loadUsers(result.userIds).collect { item ->
                                item.processState(loading = {}, error = { failure -> detailsError = "Не удалось загрузить профили подписок: $failure" }, success = { people = it })
                            }
                            if (result.groupIds.isNotEmpty()) groupsUseCase.getByIds(result.groupIds.map { it.toString() }).collect { item ->
                                item.processState(loading = {}, error = { failure -> detailsError = "Не удалось загрузить сообщества подписок: $failure" }, success = { groups = it })
                            }
                        } catch (failure: Exception) {
                            detailsError = "Ошибка загрузки подписок: ${failure.message ?: "сеть недоступна"}"
                        } finally { detailsLoading = false }
                    }
                }
            )
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, "Назад", tint = NativeWhite) }
            Column(Modifier.weight(1f)) {
                Text("Подписки", color = NativeWhite, fontSize = 22.sp, fontWeight = FontWeight.Bold)
                Text("Люди и сообщества из VK", color = NativeMuted, fontSize = 11.sp)
            }
            IconButton(onClick = { reload++ }, enabled = hasNativeSession && !loading && !detailsLoading) { Icon(Icons.Default.Refresh, null, tint = NativePink) }
        }
        if (!hasNativeSession) NativeAuthRequired(onSignIn) else {
            Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                TextButton(onClick = { selectedTab = "people" }, modifier = Modifier.weight(1f)) { Text("Люди · $userCount", color = if (selectedTab == "people") NativePink else NativeMuted) }
                TextButton(onClick = { selectedTab = "groups" }, modifier = Modifier.weight(1f)) { Text("Сообщества · $groupCount", color = if (selectedTab == "groups") NativePink else NativeMuted) }
            }
            when {
                loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = NativePink) }
                error != null -> NativeError(error!!) { reload++ }
                selectedTab == "people" && people.isEmpty() && detailsLoading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = NativePink) }
                selectedTab == "groups" && groups.isEmpty() && detailsLoading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = NativePink) }
                selectedTab == "people" && people.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { Text("Подписок на пользователей нет или они скрыты настройками приватности.", color = NativeMuted) }
                selectedTab == "groups" && groups.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { Text("Подписок на сообщества нет или они скрыты настройками приватности.", color = NativeMuted) }
                selectedTab == "people" -> LazyColumn(contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(people, key = { it.id }) { person ->
                        Surface(Modifier.fillMaxWidth().clickable { onOpenUser(person.id) }, color = NativeCard, shape = RoundedCornerShape(14.dp)) {
                            Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(42.dp).clip(CircleShape).background(Color(0xFF35152E)), contentAlignment = Alignment.Center) {
                                    Text((person.firstName.firstOrNull()?.toString() ?: "") + (person.lastName.firstOrNull()?.toString() ?: ""), color = NativePink, fontWeight = FontWeight.Bold)
                                }
                                Column(Modifier.weight(1f).padding(start = 12.dp)) {
                                    Text(person.fullName.ifBlank { "Пользователь VK" }, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                    Text("ID: ${person.id}", color = NativeMuted, fontSize = 11.sp)
                                }
                                Text(if (person.onlineStatus.isOnline()) "В сети" else "", color = Color(0xFF7ED9A4), fontSize = 11.sp)
                            }
                        }
                    }
                }
                else -> LazyColumn(contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(groups, key = { it.id }) { group ->
                        Surface(color = NativeCard, shape = RoundedCornerShape(14.dp), modifier = Modifier.fillMaxWidth()) {
                            Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(42.dp).clip(CircleShape).background(Color(0xFF35152E)), contentAlignment = Alignment.Center) { Icon(Icons.Default.Person, null, tint = NativePink) }
                                Column(Modifier.weight(1f).padding(start = 12.dp)) {
                                    Text(group.name, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                    Text("@${group.screenName} · ${group.membersCount ?: 0} участников", color = NativeMuted, fontSize = 11.sp)
                                }
                            }
                        }
                    }
                }
            }
            detailsError?.let { Text(it, Modifier.fillMaxWidth().padding(12.dp), color = Color(0xFFFF8A9B), fontSize = 11.sp) }
        }
    }
}
