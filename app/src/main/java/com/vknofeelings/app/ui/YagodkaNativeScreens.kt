package com.vknofeelings.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.ChatBubbleOutline
import androidx.compose.material.icons.filled.Groups
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.domain.LoadUserByIdUseCase
import dev.meloda.fast.domain.LoadMyGroupsUseCase
import dev.meloda.fast.domain.SearchGroupsUseCase
import dev.meloda.fast.domain.UpdateGroupMembershipUseCase
import dev.meloda.fast.model.api.domain.VkGroupDomain
import coil.compose.AsyncImage
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.processState
import dev.meloda.fast.data.mapToState
import dev.meloda.fast.network.service.account.AccountService
import dev.meloda.fast.network.mapApiDefault
import dev.meloda.fast.data.State
import org.koin.androidx.compose.koinInject
import dev.meloda.fast.domain.ConvoUseCase
import dev.meloda.fast.domain.MessagesUseCase
import dev.meloda.fast.model.ConvosFilter
import kotlinx.coroutines.launch

private val NativePink = YagodkaVisual.Pink
private val NativeWhite = YagodkaVisual.Text
private val NativeMuted = YagodkaVisual.Muted
private val NativeCard = Color(0xB31A101D)
private val NativeBackground = Color.Transparent

@Composable
fun YagodkaNativeProfileScreen(
    authRevision: Int,
    onSignIn: () -> Unit,
    onOpen: (YagodkaPage) -> Unit
) {
    val hasLegacySession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val userId = remember(authRevision) { UserConfig.userId.takeIf { it > 0L } }
    val loadUserById = koinInject<LoadUserByIdUseCase>()
    var profile by remember(authRevision) { mutableStateOf<VkUser?>(null) }
    var loading by remember(authRevision) { mutableStateOf(false) }
    var error by remember(authRevision) { mutableStateOf<String?>(null) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(userId, authRevision, reload) {
        profile = null
        error = null
        if (!hasLegacySession) return@LaunchedEffect
        if (userId == null) {
            error = "Сессия найдена, но VK не вернул ID пользователя. Переподключите аккаунт."
            return@LaunchedEffect
        }
        loadUserById(userId).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    error = "Не удалось получить профиль через users.get: $failure"
                    loading = false
                },
                success = { user ->
                    profile = user
                    if (user == null) error = "VK не вернул профиль для текущего пользователя."
                    loading = false
                },
                idle = {}
            )
        }
    }

    Column(
        Modifier.fillMaxSize().background(NativeBackground).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text("Профиль", color = NativeWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
            IconButton(onClick = { reload++ }, enabled = hasLegacySession && !loading) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить профиль", tint = NativePink)
            }
        }
        if (!hasLegacySession) {
            NativeAuthRequired(onSignIn)
        } else {
            Box(
                Modifier.fillMaxWidth().height(132.dp).clip(RoundedCornerShape(22.dp))
                    .background(Brush.linearGradient(listOf(Color(0x66FF4DB8), Color(0x447A2BD9), Color(0x331A101D))))
                    .border(1.dp, YagodkaVisual.GlassBorder, RoundedCornerShape(22.dp)),
                contentAlignment = Alignment.CenterStart
            ) {
                Text("YAGODKA NEXT", Modifier.padding(start = 18.dp), color = Color(0xCCFFFFFF), fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
            }
            Box(
                Modifier.size(112.dp).border(2.dp, YagodkaVisual.Accent, CircleShape).padding(4.dp).clip(CircleShape).background(NativeCard),
                contentAlignment = Alignment.Center
            ) {
                val photoUrl = profile?.photo400Orig ?: profile?.photo200 ?: profile?.photo100 ?: profile?.photo50
                if (photoUrl != null) {
                    AsyncImage(
                        model = photoUrl,
                        contentDescription = "Фото профиля VK",
                        modifier = Modifier.fillMaxSize().clip(CircleShape),
                        contentScale = ContentScale.Crop
                    )
                } else {
                    Icon(Icons.Default.Person, null, tint = NativePink, modifier = Modifier.size(54.dp))
                }
            }
            Text(
                profile?.fullName?.takeIf(String::isNotBlank) ?: "Профиль VK",
                color = NativeWhite,
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold
            )
            Text("ID: ${userId?.toString() ?: "—"}", color = NativeMuted, fontSize = 13.sp)
            when {
                loading -> Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    CircularProgressIndicator(color = NativePink, modifier = Modifier.size(18.dp), strokeWidth = 2.dp)
                    Text("Загружаем профиль через VK API…", color = NativeMuted, fontSize = 12.sp)
                }
                error != null -> Text(error.orEmpty(), color = Color(0xFFFFB8D5), fontSize = 12.sp, lineHeight = 17.sp)
                profile != null -> Text(
                    if (profile!!.onlineStatus.isOnline()) "Сейчас в сети" else "Не в сети",
                    color = if (profile!!.onlineStatus.isOnline()) Color(0xFF69D99A) else NativeMuted,
                    fontSize = 12.sp
                )
            }
            Text(
                "Имя, фотография и онлайн-статус загружаются официальным методом users.get. Остальные сведения доступны только если VK вернёт их для этой сессии.",
                color = NativeMuted,
                fontSize = 12.sp,
                lineHeight = 18.sp
            )
            Button(onClick = { onOpen(YagodkaPage.FULL_PROFILE) }, colors = ButtonDefaults.buttonColors(containerColor = NativePink)) {
                Text("Открыть профиль VK")
            }
            OutlinedButton(onClick = { onOpen(YagodkaPage.FRIENDS) }) { Text("Друзья") }
            OutlinedButton(onClick = { onOpen(YagodkaPage.AUTH_DIAGNOSTICS) }) { Text("Доступ и разрешения VK") }
        }
    }
}


@Composable
fun YagodkaNativeFriendsScreen(
    authRevision: Int,
    onBack: () -> Unit,
    onSignIn: () -> Unit,
    onOpenWebFriends: () -> Unit
) {
    val hasSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val friendsUseCase = koinInject<dev.meloda.fast.domain.FriendsUseCase>()
    var friends by remember(authRevision) { mutableStateOf<List<VkUser>>(emptyList()) }
    var loading by remember(authRevision) { mutableStateOf(false) }
    var error by remember(authRevision) { mutableStateOf<String?>(null) }
    var reload by remember { mutableIntStateOf(0) }
    var query by remember { mutableStateOf("") }
    var onlineOnly by remember { mutableStateOf(false) }

    LaunchedEffect(authRevision, hasSession, reload) {
        friends = emptyList()
        error = null
        if (!hasSession) return@LaunchedEffect
        friendsUseCase.getFriends(order = "hints", count = 100, offset = 0).collect { state ->
            state.processState(
                loading = { loading = true },
                error = { failure ->
                    error = "Не удалось загрузить друзей через friends.get: $failure"
                    loading = false
                },
                success = { result ->
                    friends = result
                    loading = false
                },
                idle = {}
            )
        }
    }

    val visibleFriends = remember(friends, query, onlineOnly) {
        friends.filter { user ->
            val matchesQuery = query.isBlank() || user.fullName.contains(query, ignoreCase = true) ||
                user.id.toString().contains(query)
            matchesQuery && (!onlineOnly || user.onlineStatus.isOnline())
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = onBack) {
                Icon(Icons.Default.ArrowBack, contentDescription = "Назад", tint = NativePink)
            }
            Column(Modifier.weight(1f)) {
                Text("Друзья", color = NativeWhite, fontSize = 23.sp, fontWeight = FontWeight.Bold)
                Text(if (hasSession) "${friends.size} загружено" else "Подключите аккаунт VK", color = NativeMuted, fontSize = 12.sp)
            }
            IconButton(onClick = { reload++ }, enabled = hasSession && !loading) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить", tint = NativePink)
            }
        }
        if (!hasSession) {
            Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                NativeAuthRequired(onSignIn)
                OutlinedButton(onClick = onOpenWebFriends) { Text("Открыть друзей VK") }
            }
        } else {
            OutlinedTextField(
                value = query,
                onValueChange = { query = it },
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                singleLine = true,
                label = { Text("Поиск по имени или ID") },
                colors = OutlinedTextFieldDefaults.colors(
                    focusedTextColor = NativeWhite,
                    unfocusedTextColor = NativeWhite,
                    focusedBorderColor = NativePink,
                    unfocusedBorderColor = Color(0xFF60445B),
                    focusedLabelColor = NativePink,
                    unfocusedLabelColor = NativeMuted,
                    cursorColor = NativePink
                )
            )
            Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(selected = !onlineOnly, onClick = { onlineOnly = false }, label = { Text("Все") })
                FilterChip(selected = onlineOnly, onClick = { onlineOnly = true }, label = { Text("В сети") })
            }
            when {
                loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = NativePink)
                }
                error != null -> Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    NativeError(error!!) { reload++ }
                    OutlinedButton(onClick = onOpenWebFriends) { Text("Открыть список на VK") }
                }
                visibleFriends.isEmpty() -> Box(Modifier.fillMaxSize().padding(24.dp), contentAlignment = Alignment.Center) {
                    Text(
                        if (friends.isEmpty()) "VK не вернул друзей для этой сессии." else "Ничего не найдено.",
                        color = NativeMuted
                    )
                }
                else -> LazyColumn(
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                    verticalArrangement = Arrangement.spacedBy(7.dp)
                ) {
                    items(visibleFriends, key = { it.id }) { user ->
                        Surface(
                            color = NativeCard,
                            shape = RoundedCornerShape(18.dp),
                            border = androidx.compose.foundation.BorderStroke(1.dp, YagodkaVisual.GlassBorder),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(48.dp).clip(CircleShape).background(Color(0xFF35152E)), contentAlignment = Alignment.Center) {
                                    val photo = user.photo200 ?: user.photo100 ?: user.photo50
                                    if (photo != null) {
                                        AsyncImage(model = photo, contentDescription = "Фото ${user.fullName}", modifier = Modifier.fillMaxSize().clip(CircleShape), contentScale = ContentScale.Crop)
                                    } else {
                                        Icon(Icons.Default.Person, null, tint = NativePink)
                                    }
                                }
                                Column(Modifier.weight(1f).padding(start = 12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                    Text(user.fullName.ifBlank { "Пользователь VK" }, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                    Text("ID: ${user.id}", color = NativeMuted, fontSize = 11.sp)
                                }
                                Text(
                                    if (user.onlineStatus.isOnline()) "В сети" else "Не в сети",
                                    color = if (user.onlineStatus.isOnline()) Color(0xFF69D99A) else NativeMuted,
                                    fontSize = 11.sp
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}


@Composable
fun YagodkaNativeCommunitiesScreen(
    authRevision: Int,
    onBack: () -> Unit,
    onSignIn: () -> Unit,
    onOpenWebGroups: () -> Unit
) {
    val hasSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    val loadMyGroups = koinInject<LoadMyGroupsUseCase>()
    val searchGroups = koinInject<SearchGroupsUseCase>()
    val updateMembership = koinInject<UpdateGroupMembershipUseCase>()
    val scope = rememberCoroutineScope()
    var groups by remember(authRevision) { mutableStateOf<List<VkGroupDomain>>(emptyList()) }
    var loading by remember(authRevision) { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var membershipError by remember { mutableStateOf<String?>(null) }
    var membershipLoadingId by remember { mutableStateOf<Long?>(null) }
    var reload by remember { mutableIntStateOf(0) }
    var query by remember { mutableStateOf("") }

    LaunchedEffect(authRevision, hasSession, reload, query) {
        error = null
        membershipError = null
        if (!hasSession) return@LaunchedEffect
        if (query.isBlank()) {
            loadMyGroups(count = 100, offset = 0).collect { state ->
                state.processState(
                    loading = { loading = true },
                    error = { failure ->
                        error = "Не удалось загрузить сообщества через groups.get: $failure"
                        loading = false
                    },
                    success = { result ->
                        groups = result
                        loading = false
                    },
                    idle = {}
                )
            }
        } else {
            kotlinx.coroutines.delay(350)
            searchGroups(query, count = 50, offset = 0).collect { state ->
                state.processState(
                    loading = { loading = true },
                    error = { failure ->
                        error = "Поиск groups.search завершился ошибкой: $failure"
                        loading = false
                    },
                    success = { result ->
                        groups = result
                        loading = false
                    },
                    idle = {}
                )
            }
        }
    }

    Column(Modifier.fillMaxSize().background(NativeBackground)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = onBack) {
                Icon(Icons.Default.ArrowBack, contentDescription = "Назад", tint = NativePink)
            }
            Column(Modifier.weight(1f)) {
                Text("Сообщества", color = NativeWhite, fontSize = 23.sp, fontWeight = FontWeight.Bold)
                Text(
                    if (hasSession) if (query.isBlank()) "${groups.size} подписок" else "${groups.size} найдено"
                    else "Подключите аккаунт VK",
                    color = NativeMuted,
                    fontSize = 12.sp
                )
            }
            IconButton(onClick = { reload++ }, enabled = hasSession && !loading && membershipLoadingId == null) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить", tint = NativePink)
            }
        }
        if (!hasSession) {
            Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                NativeAuthRequired(onSignIn)
                OutlinedButton(onClick = onOpenWebGroups) { Text("Открыть сообщества VK") }
            }
        } else {
            OutlinedTextField(
                value = query,
                onValueChange = { query = it },
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                singleLine = true,
                label = { Text("Поиск сообществ VK") },
                placeholder = { Text("Название или ключевые слова") },
                colors = OutlinedTextFieldDefaults.colors(
                    focusedTextColor = NativeWhite,
                    unfocusedTextColor = NativeWhite,
                    focusedBorderColor = NativePink,
                    unfocusedBorderColor = Color(0xFF60445B),
                    focusedLabelColor = NativePink,
                    unfocusedLabelColor = NativeMuted,
                    cursorColor = NativePink
                )
            )
            membershipError?.let {
                Text(it, color = Color(0xFFFFB8D5), fontSize = 12.sp, modifier = Modifier.padding(horizontal = 18.dp, vertical = 6.dp))
            }
            when {
                loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = NativePink)
                }
                error != null -> Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    NativeError(error!!) { reload++ }
                    OutlinedButton(onClick = onOpenWebGroups) { Text("Открыть сообщества VK") }
                }
                groups.isEmpty() -> Box(Modifier.fillMaxSize().padding(24.dp), contentAlignment = Alignment.Center) {
                    Text(if (query.isBlank()) "VK не вернул сообщества для этой сессии." else "Ничего не найдено.", color = NativeMuted)
                }
                else -> LazyColumn(
                    contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(groups, key = { it.id }) { group ->
                        Surface(
                            color = NativeCard,
                            shape = RoundedCornerShape(18.dp),
                            border = androidx.compose.foundation.BorderStroke(1.dp, YagodkaVisual.GlassBorder),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Row(
                                Modifier.padding(12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Box(Modifier.size(50.dp).clip(RoundedCornerShape(15.dp)).background(Color(0xFF35152E)), contentAlignment = Alignment.Center) {
                                    val photo = group.photo200 ?: group.photo100 ?: group.photo50
                                    if (photo != null) {
                                        AsyncImage(model = photo, contentDescription = "Аватар сообщества ${group.name}", modifier = Modifier.fillMaxSize().clip(RoundedCornerShape(15.dp)), contentScale = ContentScale.Crop)
                                    } else {
                                        Icon(Icons.Default.Groups, null, tint = NativePink)
                                    }
                                }
                                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                    Text(group.name, color = NativeWhite, fontWeight = FontWeight.SemiBold)
                                    Text(
                                        buildString {
                                            append("vk.com/")
                                            append(group.screenName)
                                            group.membersCount?.let { append(" · "); append(it); append(" участников") }
                                        },
                                        color = NativeMuted,
                                        fontSize = 11.sp
                                    )
                                }
                                OutlinedButton(
                                    enabled = membershipLoadingId != group.id,
                                    onClick = {
                                        scope.launch {
                                            membershipError = null
                                            updateMembership(group.id, join = !group.isMember).collect { state ->
                                                state.processState(
                                                    loading = { membershipLoadingId = group.id },
                                                    error = { failure ->
                                                        membershipError = "Не удалось изменить подписку: $failure"
                                                        membershipLoadingId = null
                                                    },
                                                    success = {
                                                        membershipLoadingId = null
                                                        reload++
                                                    },
                                                    idle = {}
                                                )
                                            }
                                        }
                                    },
                                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp)
                                ) {
                                    Text(
                                        when {
                                            membershipLoadingId == group.id -> "..."
                                            group.isMember -> "Выйти"
                                            else -> "Вступить"
                                        },
                                        color = NativePink,
                                        fontSize = 11.sp
                                    )
                                }
                            }
                        }
                    }
                }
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
    val convoUseCase = org.koin.androidx.compose.koinInject<dev.meloda.fast.domain.ConvoUseCase>()
    var conversations by remember { mutableStateOf<List<NativeConversation>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }
    var searchQuery by remember { mutableStateOf("") }

    LaunchedEffect(legacyToken, authRevision, reload) {
        conversations = emptyList()
        error = null
        if (legacyToken == null) return@LaunchedEffect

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
                    loading = false
                }
            )
        }
    }

    val visibleConversations = remember(conversations, searchQuery) {
        conversations.filter { it.title.contains(searchQuery, ignoreCase = true) || it.preview.contains(searchQuery, ignoreCase = true) }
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
        if (legacyToken != null) {
            OutlinedTextField(
                value = searchQuery,
                onValueChange = { searchQuery = it },
                modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 4.dp),
                singleLine = true,
                placeholder = { Text("Поиск по диалогам") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null, tint = NativeMuted) },
                colors = OutlinedTextFieldDefaults.colors(
                    focusedTextColor = NativeWhite,
                    unfocusedTextColor = NativeWhite,
                    focusedBorderColor = NativePink,
                    unfocusedBorderColor = YagodkaVisual.GlassBorder,
                    focusedLabelColor = NativePink,
                    unfocusedLabelColor = NativeMuted,
                    cursorColor = NativePink
                ),
                shape = RoundedCornerShape(18.dp)
            )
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
            visibleConversations.isEmpty() -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text(
                    if (conversations.isEmpty()) "Диалогов пока нет" else "Ничего не найдено",
                    color = NativeMuted
                )
            }
            else -> LazyColumn(
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(visibleConversations, key = { it.peerId }) { item ->
                    Surface(
                        modifier = Modifier.fillMaxWidth().clickable { onOpenConversation(item.peerId, item.title) },
                        color = NativeCard,
                        shape = RoundedCornerShape(16.dp),
                        border = androidx.compose.foundation.BorderStroke(1.dp, YagodkaVisual.GlassBorder)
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
    val messagesUseCase = org.koin.androidx.compose.koinInject<dev.meloda.fast.domain.MessagesUseCase>()
    var messages by remember { mutableStateOf<List<NativeMessage>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var reload by remember { mutableIntStateOf(0) }

    LaunchedEffect(legacyToken, peerId, authRevision, reload) {
        messages = emptyList()
        error = null
        if (legacyToken == null) return@LaunchedEffect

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
                            shape = RoundedCornerShape(16.dp),
                            border = androidx.compose.foundation.BorderStroke(1.dp, if (message.fromMe) Color(0x99FF4DB8) else YagodkaVisual.GlassBorder)
                        ) {
                            Text(message.text.ifBlank { " " }, Modifier.widthIn(max = 300.dp).padding(12.dp), color = NativeWhite, fontSize = 13.sp)
                        }
                    }
                }
            }
        }
        YagodkaGlassCard(Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 8.dp)) {
            Row(
                Modifier.fillMaxWidth().padding(8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                OutlinedTextField(
                    value = "",
                    onValueChange = {},
                    enabled = false,
                    modifier = Modifier.weight(1f),
                    singleLine = true,
                    placeholder = { Text("Отправка сообщений пока не подключена") },
                    shape = RoundedCornerShape(22.dp)
                )
                IconButton(onClick = {}, enabled = false) {
                    Icon(Icons.Default.Lock, contentDescription = "Отправка недоступна", tint = NativeMuted)
                }
            }
        }
    }
}

@Composable
private fun NativeAuthRequired(onSignIn: () -> Unit) {
    Surface(
        Modifier.fillMaxWidth(),
        color = NativeCard,
        shape = RoundedCornerShape(18.dp),
        border = androidx.compose.foundation.BorderStroke(1.dp, YagodkaVisual.GlassBorder)
    ) {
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


private val VkPermissionLabels = listOf(
    1 to "Уведомления",
    2 to "Друзья",
    4 to "Фотографии",
    64 to "Истории",
    128 to "Wiki-страницы",
    256 to "Ссылка приложения в меню",
    1024 to "Статус",
    2048 to "Заметки",
    4096 to "Расширенные методы сообщений",
    8192 to "Стена",
    65536 to "Офлайн-доступ",
    131072 to "Документы",
    262144 to "Сообщества",
    524288 to "Оповещения",
    1048576 to "Статистика",
    4194304 to "Email",
    134217728 to "Товары"
)

@Composable
fun YagodkaAuthDiagnosticsScreen(
    onBack: () -> Unit,
    authRevision: Int
) {
    val accountService = koinInject<AccountService>()
    val scope = rememberCoroutineScope()
    val hasApiSession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }
    var loading by remember { mutableStateOf(false) }
    var permissionMask by remember { mutableStateOf<Int?>(null) }
    var errorText by remember { mutableStateOf<String?>(null) }
    var requestStarted by remember { mutableStateOf(false) }

    fun refreshPermissions() {
        if (!hasApiSession) {
            errorText = "Нет сохранённой нативной API-сессии. Вход в WebView не передаёт cookies в VK API."
            permissionMask = null
            return
        }
        scope.launch {
            loading = true
            errorText = null
            requestStarted = true
            runCatching { accountService.getAppPermissions().mapApiDefault().mapToState() }
                .onSuccess { state ->
                    state.processState(
                        error = { failure ->
                            errorText = when (failure) {
                                is State.Error.ApiError ->
                                    "VK API: ${failure.errorCode}; подкод: ${failure.errorSubcode ?: "не указан"}. ${failure.errorMessage}"
                                State.Error.ConnectionError -> "Не удалось подключиться к VK API. Проверь интернет-соединение."
                                State.Error.InternalError -> "Внутренняя ошибка обработки ответа VK."
                                State.Error.UnknownError -> "VK вернул неизвестную ошибку."
                                is State.Error.OAuthError -> "Ошибка авторизации OAuth. Требуется повторный вход в VK."
                            }
                        },
                        success = { mask -> permissionMask = mask },
                        loading = { loading = true },
                        idle = {}
                    )
                }
                .onFailure { throwable ->
                    errorText = throwable.message ?: "Не удалось выполнить диагностику VK API."
                }
            loading = false
        }
    }

    LaunchedEffect(authRevision) {
        if (hasApiSession && !requestStarted) refreshPermissions()
    }

    Column(
        Modifier.fillMaxSize().background(NativeBackground).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) {
                Icon(Icons.Default.ArrowBack, contentDescription = "Назад", tint = NativeWhite)
            }
            Column(Modifier.weight(1f)) {
                Text("Доступ и разрешения", color = NativeWhite, fontSize = 21.sp, fontWeight = FontWeight.Bold)
                Text("Проверка текущей сессии VK", color = NativeMuted, fontSize = 12.sp)
            }
            IconButton(onClick = { refreshPermissions() }, enabled = !loading) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить", tint = NativePink)
            }
        }

        Surface(
            modifier = Modifier.fillMaxWidth(),
            color = NativeCard,
            shape = RoundedCornerShape(18.dp),
            border = androidx.compose.foundation.BorderStroke(1.dp, NativePink.copy(alpha = 0.28f))
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Text("НАТИВНАЯ VK API-СЕССИЯ", color = NativePink, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                Text(
                    if (hasApiSession) "Сохранённая сессия найдена" else "Нативная сессия не найдена",
                    color = NativeWhite, fontSize = 16.sp, fontWeight = FontWeight.SemiBold
                )
                Text(
                    if (hasApiSession) "Проверка разрешений выполняется официальным методом account.getAppPermissions."
                    else "WebView-сессия сайта VK и нативный API-токен — разные механизмы. Сайт может быть авторизован, даже если API-сессии нет.",
                    color = NativeMuted, fontSize = 12.sp, lineHeight = 18.sp
                )
            }
        }

        when {
            loading -> Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                CircularProgressIndicator(color = NativePink, modifier = Modifier.size(22.dp), strokeWidth = 2.dp)
                Text("Запрашиваем разрешения у VK…", color = NativeMuted, fontSize = 13.sp)
            }
            errorText != null -> Surface(
                modifier = Modifier.fillMaxWidth(),
                color = Color(0xFF35151F),
                shape = RoundedCornerShape(14.dp)
            ) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Диагностика не завершена", color = NativeWhite, fontWeight = FontWeight.SemiBold)
                    Text(errorText.orEmpty(), color = Color(0xFFFFB8D5), fontSize = 12.sp, lineHeight = 18.sp)
                    Button(onClick = { refreshPermissions() }, enabled = hasApiSession) {
                        Text("Повторить проверку")
                    }
                }
            }
            permissionMask != null -> {
                val mask = permissionMask!!
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    color = NativeCard,
                    shape = RoundedCornerShape(18.dp)
                ) {
                    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text("ПОЛУЧЕННАЯ МАСКА РАЗРЕШЕНИЙ", color = NativePink, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                        Text(mask.toString(), color = NativeWhite, fontSize = 25.sp, fontWeight = FontWeight.Bold)
                        Text("Биты: 0x${mask.toUInt().toString(16).uppercase()}", color = NativeMuted, fontSize = 11.sp)
                        HorizontalDivider(color = NativeMuted.copy(alpha = 0.2f))
                        VkPermissionLabels.forEach { (bit, label) ->
                            val granted = (mask and bit) != 0
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    if (granted) Icons.Default.CheckCircle else Icons.Default.RadioButtonUnchecked,
                                    contentDescription = null,
                                    tint = if (granted) Color(0xFF69D99A) else NativeMuted,
                                    modifier = Modifier.size(18.dp)
                                )
                                Text(label, Modifier.weight(1f).padding(start = 9.dp), color = NativeWhite, fontSize = 13.sp)
                                Text(if (granted) "Есть" else "Нет", color = if (granted) Color(0xFF69D99A) else NativeMuted, fontSize = 11.sp)
                            }
                        }
                    }
                }
                Text(
                    "Это права, которые VK сообщает для текущего приложения. Наличие права не гарантирует доступ к каждому методу: ограничения типа приложения и серверные правила проверяются отдельно.",
                    color = NativeMuted, fontSize = 11.sp, lineHeight = 16.sp
                )
            }
            else -> Text("Нажми «Обновить», чтобы запросить данные у VK.", color = NativeMuted, fontSize = 13.sp)
        }
    }
}
