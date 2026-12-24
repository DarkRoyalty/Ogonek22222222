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
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.LocalContext
import com.vknofeelings.app.data.VkApiClient
import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.processState
import org.koin.androidx.compose.koinInject
import dev.meloda.fast.domain.ConvoUseCase
import dev.meloda.fast.domain.MessagesUseCase
import dev.meloda.fast.model.ConvosFilter
import com.vknofeelings.app.data.vk.VkSessionStore
import com.vknofeelings.app.data.vk.VkAuthManager
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject

private val NativePink = Color(0xFFE84AAE)
private val NativeWhite = Color(0xFFFFF4FB)
private val NativeMuted = Color(0xFFB49AAF)
private val NativeCard = Color(0xFF1B101D)
private val NativeBackground = Color(0xFF0E0810)

@Composable
fun YagodkaNativeProfileScreen(
    authRevision: Int,
    onSignIn: () -> Unit,
    onOpen: (YagodkaPage) -> Unit
) {
    val context = LocalContext.current
    val authManager = remember(context) { VkAuthManager(context) }
    val token = remember(authRevision) { authManager.getAccessToken() }
    var profile by remember { mutableStateOf<JSONObject?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(token, authRevision, reload) {
        profile = null
        error = null
        if (token == null) return@LaunchedEffect
        loading = true
        val validToken = runCatching { authManager.getValidAccessToken() }.getOrElse {
            error = it.message ?: "Не удалось обновить сессию VK ID."
            loading = false
            return@LaunchedEffect
        } ?: run { loading = false; return@LaunchedEffect }
        val result = VkApiClient(accessTokenProvider = { validToken }).callWithDiagnostics(
            "users.get",
            mapOf("fields" to "photo_200,online,verified,screen_name,status,counters")
        )
        val users = result.response as? JSONArray
        profile = if (result.errorCategory == null) users?.optJSONObject(0) else null
        error = result.errorMessage ?: if (profile == null) "VK API не вернул данные профиля." else null
        loading = false
    }

    Column(
        Modifier.fillMaxSize().background(NativeBackground).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text("Профиль", color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        if (token == null) {
            NativeAuthRequired(onSignIn)
        } else if (loading) {
            CircularProgressIndicator(color = NativePink)
        } else if (profile != null) {
            val user = requireNotNull(profile)
            Box(
                Modifier.size(92.dp).clip(CircleShape).background(NativeCard),
                contentAlignment = Alignment.Center
            ) { Icon(Icons.Default.Person, null, tint = NativePink, modifier = Modifier.size(48.dp)) }
            Text(
                listOf(user.optString("first_name"), user.optString("last_name")).filter { it.isNotBlank() }.joinToString(" "),
                color = NativeWhite, fontSize = 22.sp, fontWeight = FontWeight.Bold
            )
            user.optString("status").takeIf(String::isNotBlank)?.let {
                Text(it, color = NativeMuted, fontSize = 13.sp)
            }
            val counters = user.optJSONObject("counters")
            Surface(Modifier.fillMaxWidth(), color = NativeCard, shape = RoundedCornerShape(18.dp)) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Данные VK", color = NativePink, fontWeight = FontWeight.Bold)
                    NativeInfoRow("ID", user.optString("id"))
                    NativeInfoRow("Друзья", counters?.optInt("friends")?.takeIf { it > 0 }?.toString() ?: "—")
                    NativeInfoRow("Фотографии", counters?.optInt("photos")?.takeIf { it > 0 }?.toString() ?: "—")
                    NativeInfoRow("Подписчики", counters?.optInt("followers")?.takeIf { it > 0 }?.toString() ?: "—")
                    NativeInfoRow("Онлайн", if (user.optInt("online") == 1) "Да" else "Нет")
                }
            }
            OutlinedButton(onClick = { onOpen(YagodkaPage.FRIENDS) }) { Text("Друзья") }
        } else {
            NativeError(error ?: "Не удалось загрузить профиль.") { reload++ }
        }
        if (token != null) {
            OutlinedButton(onClick = { onOpen(YagodkaPage.API_STATUS) }) { Text("Проверка VK API") }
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
    val context = LocalContext.current
    val authManager = remember(context) { VkAuthManager(context) }
    val legacyToken = remember(authRevision) { UserConfig.accessToken.takeIf(String::isNotBlank) }
    val hasVkIdSession = remember(authRevision) { !authManager.getAccessToken().isNullOrBlank() }
    val convoUseCase = org.koin.androidx.compose.koinInject<dev.meloda.fast.domain.ConvoUseCase>()
    var conversations by remember { mutableStateOf<List<NativeConversation>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(legacyToken, authRevision, reload) {
        conversations = emptyList()
        error = null
        if (legacyToken == null) {
            if (hasVkIdSession) {
                error = "Текущая сессия VK ID не предоставляет доступ к нативным сообщениям. Нужна сохранённая сессия Fast Messenger с правом messages."
            }
            return@LaunchedEffect
        }

        loading = true
        convoUseCase.getConvos(
            count = 50,
            offset = 0,
            filter = dev.meloda.fast.model.ConvosFilter.ALL
        ).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    error = "Не удалось загрузить диалоги: $failure"
                    loading = false
                },
                success = { items ->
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
                Text("Нативная история Fast Messenger", color = NativeMuted, fontSize = 12.sp)
            }
            TextButton(onClick = onOpenWebMessages) {
                Text("Открыть VK", color = NativePink)
            }
            IconButton(onClick = { reload++ }) {
                Icon(Icons.Default.Refresh, null, tint = NativePink)
            }
        }
        when {
            legacyToken == null && !hasVkIdSession -> Column(
                Modifier.fillMaxWidth().padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                NativeAuthRequired(onSignIn)
                OutlinedButton(onClick = onOpenWebMessages) { Text("Открыть сообщения VK") }
            }
            loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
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
    val context = LocalContext.current
    val authManager = remember(context) { VkAuthManager(context) }
    val legacyToken = remember(authRevision) { UserConfig.accessToken.takeIf(String::isNotBlank) }
    val token = remember(authRevision) { legacyToken ?: authManager.getAccessToken() }
    val ownUserId = remember(authRevision) {
        UserConfig.userId.takeIf { it > 0L } ?: authManager.sessionStore.getUserId()?.toLongOrNull()
    }
    var messages by remember { mutableStateOf<List<NativeMessage>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var permissionDenied by remember { mutableStateOf(false) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(token, legacyToken, peerId, authRevision, reload) {
        messages = emptyList()
        error = null
        permissionDenied = false
        if (token == null) return@LaunchedEffect
        loading = true
        val validToken = legacyToken ?: runCatching { authManager.getValidAccessToken() }.getOrElse {
            error = it.message ?: "Не удалось обновить сессию VK ID."
            loading = false
            return@LaunchedEffect
        } ?: run { loading = false; return@LaunchedEffect }
        val result = VkApiClient(accessTokenProvider = { validToken }).callWithDiagnostics(
            "messages.getHistory",
            mapOf("peer_id" to peerId.toString(), "count" to "50", "rev" to "0")
        )
        if (result.errorCategory != null) {
            permissionDenied = result.errorCategory == "vk_api" && result.vkErrorCode == 15
            error = if (permissionDenied) {
                "VK не разрешил нативный доступ к истории этого чата (ошибка 15). Откройте переписку на официальном сайте VK."
            } else {
                result.errorMessage ?: "Не удалось загрузить историю."
            }
        } else {
            val items = (result.response as? JSONObject)?.optJSONArray("items") ?: JSONArray()
            messages = (0 until items.length()).mapNotNull { index ->
                val item = items.optJSONObject(index) ?: return@mapNotNull null
                NativeMessage(item.optLong("id"), item.optString("text"), item.optLong("from_id") == ownUserId, item.optLong("date"))
            }.reversed()
        }
        loading = false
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
            token == null -> NativeAuthRequired {}
            loading -> Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = NativePink)
            }
            error != null -> Column(
                Modifier.weight(1f).fillMaxWidth().padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                NativeError(error!!) { reload++ }
                if (permissionDenied) {
                    Button(
                        onClick = onOpenWebMessages,
                        colors = ButtonDefaults.buttonColors(containerColor = NativePink)
                    ) { Text("Открыть этот чат в VK") }
                    Text(
                        "Веб-сессия остаётся внутри WebView и не используется как API-токен.",
                        color = NativeMuted,
                        fontSize = 11.sp
                    )
                }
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
        Text(
            "Просмотр истории. Отправка сообщений пока не подключена.",
            Modifier.fillMaxWidth().padding(12.dp),
            color = NativeMuted,
            fontSize = 11.sp
        )
    }
}

@Composable
fun YagodkaNativeChatScreen(
    peerId: Long,
    title: String,
    authRevision: Int,
    onBack: () -> Unit,
    onOpenWebMessages: () -> Unit
) {
    val context = LocalContext.current
    val authManager = remember(context) { VkAuthManager(context) }
    val legacyToken = remember(authRevision) { UserConfig.accessToken.takeIf(String::isNotBlank) }
    val hasVkIdSession = remember(authRevision) { !authManager.getAccessToken().isNullOrBlank() }
    val ownUserId = remember(authRevision) { UserConfig.userId.takeIf { it > 0L } }
    val messagesUseCase = org.koin.androidx.compose.koinInject<dev.meloda.fast.domain.MessagesUseCase>()
    var messages by remember { mutableStateOf<List<NativeMessage>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(legacyToken, peerId, authRevision, reload) {
        messages = emptyList()
        error = null
        if (legacyToken == null) {
            if (hasVkIdSession) {
                error = "VK ID авторизован, но этот токен не имеет доступа к messages.getHistory."
            }
            return@LaunchedEffect
        }

        loading = true
        messagesUseCase.getMessagesHistory(
            convoId = peerId,
            count = 50,
            offset = 0
        ).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    error = "Не удалось загрузить историю: $failure"
                    loading = false
                },
                success = { history ->
                    messages = history.messages.asReversed().map { message ->
                        NativeMessage(
                            id = message.id,
                            text = message.text.orEmpty(),
                            fromMe = message.isOut || (ownUserId != null && message.fromId == ownUserId),
                            timestamp = message.date.toLong()
                        )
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
            legacyToken == null && !hasVkIdSession -> NativeAuthRequired {}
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
        Text(
            "История загружается через сохранённую сессию Fast Messenger. Отправка сообщений пока не подключена.",
            Modifier.fillMaxWidth().padding(12.dp),
            color = NativeMuted,
            fontSize = 11.sp
        )
    }
}

@Composable
private fun NativeAuthRequired(onSignIn: () -> Unit) {
    Surface(Modifier.fillMaxWidth(), color = NativeCard, shape = RoundedCornerShape(18.dp)) {
        Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(9.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text("Нужна авторизация VK ID", color = NativeWhite, fontWeight = FontWeight.Bold)
            Text("Веб-вход не заменяет OAuth для нативных запросов.", color = NativeMuted, fontSize = 12.sp)
            Button(onClick = onSignIn, colors = ButtonDefaults.buttonColors(containerColor = NativePink)) { Text("Подключить VK ID") }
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
