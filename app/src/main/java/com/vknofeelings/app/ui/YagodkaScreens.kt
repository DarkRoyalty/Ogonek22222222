package com.vknofeelings.app.ui

import dev.meloda.yagodka.voice.VoiceStudioPanel

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Pink = Color(0xFFE84AAE)
private val PinkSoft = Color(0xFFFF8BCB)
private val Card = Color(0xFF1B101D)
private val Muted = Color(0xFFB49AAF)
private val White = Color(0xFFFFF4FB)

@Composable
fun YagodkaHomeScreen(
    onOpen: (YagodkaPage) -> Unit,
    onSignIn: () -> Unit,
    hasLegacySession: Boolean = false,
    hasWebSession: Boolean = false
) {
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 12.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("YAGODKA", color = White, fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 1.2.sp)
                    Text("NEXT ♡", color = PinkSoft, fontSize = 21.sp, fontWeight = FontWeight.Bold)
                }
                IconButton(onClick = { onOpen(YagodkaPage.SEARCH) }) { Icon(Icons.Default.Search, "Поиск", tint = White) }
                IconButton(onClick = { onOpen(YagodkaPage.NOTIFICATIONS) }) { Icon(Icons.Default.NotificationsNone, "Уведомления", tint = White) }
            }
        }
        item {
            Surface(
                color = Card,
                shape = RoundedCornerShape(24.dp),
                border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF55304B))
            ) {
                Column(
                    Modifier.fillMaxWidth().background(Brush.linearGradient(listOf(Color(0xFF35152E), Card))).padding(18.dp),
                    verticalArrangement = Arrangement.spacedBy(9.dp)
                ) {
                    Text(
                        when {
                            hasLegacySession -> "Сессия восстановлена"
                            hasWebSession -> "Вход на сайте VK найден"
                            else -> "Добро пожаловать"
                        },
                        color = White, fontSize = 20.sp, fontWeight = FontWeight.Bold
                    )
                    Text("Твоя новая VK. Твой стиль. ♡", color = PinkSoft, fontSize = 14.sp)
                    Text(
                        when {
                            hasLegacySession -> "Сохранённая сессия Fast Messenger доступна для нативных функций."
                            hasWebSession -> "Вход на официальном сайте VK доступен внутри приложения."
                            else -> "Открой официальный сайт VK или восстанови сохранённую сессию."
                        },
                        color = Muted, fontSize = 12.sp, lineHeight = 18.sp
                    )
                    Button(onClick = onSignIn, colors = ButtonDefaults.buttonColors(containerColor = Pink)) {
                        Icon(Icons.Default.AccountCircle, null)
                        Spacer(Modifier.width(8.dp))
                        Text(when {
                            hasLegacySession -> "Аккаунт VK"
                            hasWebSession -> "Открыть VK"
                            else -> "Открыть VK"
                        })
                    }
                }
            }
        }
        item { SectionHeader("БЫСТРЫЙ ДОСТУП", "Все разделы") { onOpen(YagodkaPage.SERVICES) } }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    QuickTile("Сообщения", Icons.Default.ChatBubbleOutline, Modifier.weight(1f)) { onOpen(YagodkaPage.MESSAGES) }
                    QuickTile("Лента", Icons.Default.DynamicFeed, Modifier.weight(1f)) { onOpen(YagodkaPage.FEED) }
                    QuickTile("Друзья", Icons.Default.PeopleAlt, Modifier.weight(1f)) { onOpen(YagodkaPage.FRIENDS) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    QuickTile("Сообщества", Icons.Default.Groups, Modifier.weight(1f)) { onOpen(YagodkaPage.COMMUNITIES) }
                    QuickTile("Музыка", Icons.Default.MusicNote, Modifier.weight(1f)) { onOpen(YagodkaPage.MUSIC) }
                    QuickTile("Медиа", Icons.Default.PlayCircleOutline, Modifier.weight(1f)) { onOpen(YagodkaPage.MEDIA) }
                }
            }
        }
        item { SectionHeader("НЕДАВНЯЯ АКТИВНОСТЬ", " ") {} }
        item { EmptyPanel(Icons.Default.History, "Активность появится здесь", "После подключения VK покажем реальные события аккаунта.") }
    }
}

@Composable
fun YagodkaMessagesScreen(onOpenChat: () -> Unit) {
    Column(Modifier.fillMaxSize()) {
        PageHeader("Сообщения", "Ваши диалоги VK", Icons.Default.Edit, onOpenChat)
        SearchField("Поиск по диалогам")
        EmptyPanel(
            Icons.Default.ChatBubbleOutline,
            "Пока нет диалогов",
            "Подключите VK — здесь появятся ваши реальные переписки."
        )
    }
}

@Composable
fun YagodkaChatScreen(onBack: () -> Unit) {
    Column(Modifier.fillMaxSize()) {
        PageHeader("Переписка", "Чат VK", Icons.Default.Call, {})
        Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, null); Text("Назад") }
        }
        EmptyPanel(Icons.Default.MarkChatUnread, "Диалог не выбран", "После загрузки списка диалогов можно будет открыть переписку.")
        Row(
            Modifier.fillMaxWidth().padding(10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            OutlinedTextField(
                value = "",
                onValueChange = {},
                enabled = false,
                modifier = Modifier.weight(1f),
                placeholder = { Text("Сообщение") },
                shape = RoundedCornerShape(24.dp),
                singleLine = true
            )
            Spacer(Modifier.width(8.dp))
            FilledIconButton(onClick = {}, enabled = false) { Icon(Icons.Default.Mic, "Голосовое сообщение") }
        }
    }
}

@Composable
fun YagodkaFeedScreen() {
    Column(Modifier.fillMaxSize()) {
        PageHeader("Лента", "Для вас · Подписки", Icons.Default.Search, {})
        EmptyPanel(Icons.Default.DynamicFeed, "Лента пока пуста", "После подключения VK загрузим публикации и подписки.")
    }
}

@Composable
fun YagodkaProfileScreen(onSignIn: () -> Unit, onOpen: (YagodkaPage) -> Unit) {
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(18.dp),
        verticalArrangement = Arrangement.spacedBy(13.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        item {
            Box(
                Modifier.size(104.dp).clip(CircleShape)
                    .background(Brush.linearGradient(listOf(Color(0xFF6A174D), Color(0xFF21101F)))),
                contentAlignment = Alignment.Center
            ) { Icon(Icons.Default.Person, null, tint = PinkSoft, modifier = Modifier.size(54.dp)) }
        }
        item { Text("Профиль VK", color = White, fontSize = 21.sp, fontWeight = FontWeight.Bold) }
        item { Text("Войдите, чтобы загрузить имя, фото и данные профиля.", color = Muted, fontSize = 12.sp, textAlign = TextAlign.Center) }
        item { Button(onClick = onSignIn, colors = ButtonDefaults.buttonColors(containerColor = Pink)) { Text("Подключить VK") } }
        item { ProfileRow("Друзья", Icons.Default.PeopleAlt) { onOpen(YagodkaPage.FRIENDS) } }
        item { ProfileRow("Фотографии", Icons.Default.PhotoLibrary) { onOpen(YagodkaPage.PHOTOS) } }
        item { ProfileRow("Музыка", Icons.Default.MusicNote) { onOpen(YagodkaPage.MUSIC) } }
        item { ProfileRow("Видео", Icons.Default.VideoLibrary) { onOpen(YagodkaPage.VIDEO) } }
        item { ProfileRow("Подписки", Icons.Default.Groups) { onOpen(YagodkaPage.COMMUNITIES) } }
    }
}

@Composable
fun YagodkaServicesScreen(onOpen: (YagodkaPage) -> Unit) {
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 18.dp, bottom = 28.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("Сервисы", color = White, fontSize = 26.sp, fontWeight = FontWeight.Bold)
                Text("Все возможности VK — в одном месте", color = Muted, fontSize = 13.sp)
            }
        }
        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = Color(0xFF211329),
                shape = RoundedCornerShape(24.dp),
                border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF75406F))
            ) {
                Column(
                    Modifier.background(
                        Brush.linearGradient(listOf(Color(0xFF3B1740), Color(0xFF211329), Color(0xFF171020)))
                    ).padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(5.dp)
                ) {
                    Text("ТВОЯ ЯГОДКА · VK", color = PinkSoft, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.3.sp)
                    Text("Любимые разделы рядом", color = White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                    Text("Открывай нужный сервис прямо внутри YAGODKA NEXT.", color = Color(0xFFE6D5E8), fontSize = 12.sp, lineHeight = 17.sp)
                }
            }
        }
        item { Text("СОЦИАЛЬНОЕ", color = PinkSoft, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.sp) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Друзья", Icons.Default.PeopleAlt, Modifier.weight(1f)) { onOpen(YagodkaPage.FRIENDS) }
                    ServiceTile("Сообщества", Icons.Default.Groups, Modifier.weight(1f)) { onOpen(YagodkaPage.COMMUNITIES) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Полный профиль", Icons.Default.AccountBox, Modifier.weight(1f)) { onOpen(YagodkaPage.FULL_PROFILE) }
                    ServiceTile("Стена", Icons.Default.DynamicFeed, Modifier.weight(1f)) { onOpen(YagodkaPage.WALL) }
                }
            }
        }
        item { Text("МЕДИА И КОНТЕНТ", color = PinkSoft, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.sp) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Фотографии", Icons.Default.PhotoLibrary, Modifier.weight(1f)) { onOpen(YagodkaPage.PHOTOS) }
                    ServiceTile("Музыка", Icons.Default.MusicNote, Modifier.weight(1f)) { onOpen(YagodkaPage.MUSIC) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Видео", Icons.Default.VideoLibrary, Modifier.weight(1f)) { onOpen(YagodkaPage.VIDEO) }
                    ServiceTile("Закладки", Icons.Default.BookmarkBorder, Modifier.weight(1f)) { onOpen(YagodkaPage.BOOKMARKS) }
                }
            }
        }
        item { Text("ОБЩЕНИЕ И ПРОЧЕЕ", color = PinkSoft, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.sp) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Подарки", Icons.Default.Redeem, Modifier.weight(1f)) { onOpen(YagodkaPage.GIFTS) }
                    ServiceTile("Ответы", Icons.Default.QuestionAnswer, Modifier.weight(1f)) { onOpen(YagodkaPage.ANSWERS) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Голосовые", Icons.Default.Mic, Modifier.weight(1f)) { onOpen(YagodkaPage.VOICE) }
                    ServiceTile("Настройки", Icons.Default.Settings, Modifier.weight(1f)) { onOpen(YagodkaPage.SETTINGS) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    ServiceTile("Диагностика", Icons.Default.BugReport, Modifier.weight(1f)) { onOpen(YagodkaPage.DIAGNOSTICS) }
                    Spacer(Modifier.weight(1f))
                }
            }
        }
        item {
            Text(
                "Разделы открываются через официальные страницы VK внутри приложения. Доступность зависит от авторизации и разрешений аккаунта.",
                color = Muted,
                fontSize = 11.sp,
                lineHeight = 16.sp,
                modifier = Modifier.padding(horizontal = 3.dp)
            )
        }
    }
}

@Composable
fun YagodkaCommunitiesScreen() {
    Column(Modifier.fillMaxSize()) {
        PageHeader("Сообщества", "Ваши группы и подписки", Icons.Default.Add, {})
        EmptyPanel(Icons.Default.Groups, "Сообществ пока нет", "Подключите VK, чтобы увидеть свои группы и рекомендации.")
    }
}

@Composable
fun YagodkaGenericScreen(page: YagodkaPage) {
    val (subtitle, icon, emptyTitle, emptyText) = when (page) {
        YagodkaPage.FRIENDS -> listOf("Ваш список друзей", Icons.Default.PeopleAlt, "Список друзей пуст", "Друзья загрузятся из VK после авторизации.")
        YagodkaPage.PHOTOS -> listOf("Альбомы и фотографии", Icons.Default.PhotoLibrary, "Фотографий пока нет", "Здесь будут ваши альбомы VK.")
        YagodkaPage.VIDEO -> listOf("Видеотека", Icons.Default.VideoLibrary, "Видео пока нет", "Здесь появятся ваши видео VK.")
        YagodkaPage.MUSIC -> listOf("Музыкальная библиотека", Icons.Default.MusicNote, "Музыка пока недоступна", "Раздел подключим после реализации соответствующего API.")
        YagodkaPage.MEDIA -> listOf("Фото, видео и файлы", Icons.Default.PermMedia, "Медиа пока нет", "Материалы будут загружаться из подключённого аккаунта.")
        YagodkaPage.NOTIFICATIONS -> listOf("Уведомления VK", Icons.Default.NotificationsNone, "Новых уведомлений нет", "После подключения появятся уведомления аккаунта.")
        YagodkaPage.SEARCH -> listOf("Поиск VK", Icons.Default.Search, "Поиск не подключён", "Глобальный поиск доступен на официальном сайте VK.")
        else -> listOf("Раздел VK", Icons.Default.Apps, "Пока пусто", "Содержимое появится после подключения VK.")
    }
    Column(Modifier.fillMaxSize()) {
        PageHeader(page.title, subtitle as String, icon as androidx.compose.ui.graphics.vector.ImageVector, {})
        if (page == YagodkaPage.SEARCH) SearchField("Поиск людей, сообществ и записей")
        EmptyPanel(icon as androidx.compose.ui.graphics.vector.ImageVector, emptyTitle as String, emptyText as String)
    }
}

@Composable
fun YagodkaVoiceScreen(onBack: () -> Unit) {
    VoiceStudioPanel(onClose = onBack)
}

@Composable
fun YagodkaAuthScreen(onBack: () -> Unit) {
    Column(
        Modifier.fillMaxSize().padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Icon(Icons.Default.Lock, null, tint = PinkSoft, modifier = Modifier.size(48.dp))
        Spacer(Modifier.height(18.dp))
        Text("Подключение VK", color = White, fontSize = 22.sp, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(10.dp))
        Text(
            "Экран авторизации подготовлен. Для безопасного входа через официальный OAuth VK нужно настроить ID приложения и разрешённый redirect URI. Пароль VK приложение запрашивать не будет.",
            color = Muted, fontSize = 13.sp, lineHeight = 19.sp, textAlign = TextAlign.Center
        )
        Spacer(Modifier.height(22.dp))
        Button(onClick = onBack, colors = ButtonDefaults.buttonColors(containerColor = Pink)) {
            Text("Вернуться")
        }
    }
}

@Composable
fun YagodkaSettingsScreen() {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { Text("Настройки", color = White, fontSize = 24.sp, fontWeight = FontWeight.Bold) }
        item { ProfileRow("Оформление", Icons.Default.DarkMode) {} }
        item { ProfileRow("Уведомления", Icons.Default.Notifications) {} }
        item { ProfileRow("Приватность", Icons.Default.Lock) {} }
        item { ProfileRow("Голосовые сообщения", Icons.Default.Mic) {} }
        item { ProfileRow("Память и данные", Icons.Default.Storage) {} }
        item { ProfileRow("О приложении", Icons.Default.Info) {} }
        item { Text("YAGODKA NEXT · интерфейс ранней версии", color = Muted, fontSize = 11.sp) }
    }
}

@Composable
private fun PageHeader(title: String, subtitle: String, action: androidx.compose.ui.graphics.vector.ImageVector, onAction: () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(start = 18.dp, end = 10.dp, top = 14.dp, bottom = 10.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, color = White, fontSize = 23.sp, fontWeight = FontWeight.Bold)
            Text(subtitle, color = Muted, fontSize = 11.sp)
        }
        IconButton(onClick = onAction) { Icon(action, null, tint = White) }
    }
}

@Composable
private fun SectionHeader(title: String, action: String, onClick: () -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(title, color = White, fontSize = 13.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
        TextButton(onClick = onClick) { Text(action, color = PinkSoft, fontSize = 11.sp) }
    }
}

@Composable
private fun QuickTile(title: String, icon: androidx.compose.ui.graphics.vector.ImageVector, modifier: Modifier, onClick: () -> Unit) {
    Surface(modifier = modifier.height(92.dp).clickable(onClick = onClick), color = Card, shape = RoundedCornerShape(17.dp), border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF3B2035))) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
            Icon(icon, null, tint = PinkSoft, modifier = Modifier.size(24.dp))
            Spacer(Modifier.height(7.dp))
            Text(title, color = White, fontSize = 10.sp, fontWeight = FontWeight.SemiBold)
        }
    }
}
 
@Composable
private fun ServiceTile(
    title: String,
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    modifier: Modifier,
    onClick: () -> Unit
) {
    Surface(
        modifier = modifier.height(112.dp).clickable(onClick = onClick),
        color = Color(0xFF24152B),
        shape = RoundedCornerShape(20.dp),
        border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF58345F))
    ) {
        Column(
            Modifier.fillMaxSize().background(
                Brush.linearGradient(listOf(Color(0xFF35203D), Color(0xFF211329)))
            ).padding(horizontal = 12.dp, vertical = 13.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Box(
                Modifier.size(38.dp).clip(RoundedCornerShape(13.dp))
                    .background(Color(0xFF57305F)),
                contentAlignment = Alignment.Center
            ) {
                Icon(icon, contentDescription = null, tint = Color(0xFFFFA5D7), modifier = Modifier.size(22.dp))
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(title, color = Color(0xFFFFF7FF), fontSize = 12.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                Icon(Icons.Default.ChevronRight, null, tint = Color(0xFFD8B8DD), modifier = Modifier.size(17.dp))
            }
        }
    }
}

@Composable
private fun ProfileRow(title: String, icon: androidx.compose.ui.graphics.vector.ImageVector, onClick: () -> Unit) {
    Surface(modifier = Modifier.fillMaxWidth().clickable(onClick = onClick), color = Card, shape = RoundedCornerShape(15.dp)) {
        Row(Modifier.padding(horizontal = 14.dp, vertical = 15.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(icon, null, tint = PinkSoft)
            Spacer(Modifier.width(13.dp))
            Text(title, color = White, fontSize = 14.sp, modifier = Modifier.weight(1f))
            Icon(Icons.Default.ChevronRight, null, tint = Muted)
        }
    }
}

@Composable
private fun SearchField(hint: String) {
    var value by remember { mutableStateOf("") }
    OutlinedTextField(
        value = value,
        onValueChange = { value = it },
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 7.dp),
        placeholder = { Text(hint) },
        leadingIcon = { Icon(Icons.Default.Search, null) },
        singleLine = true,
        shape = RoundedCornerShape(18.dp)
    )
}

@Composable
private fun EmptyPanel(icon: androidx.compose.ui.graphics.vector.ImageVector, title: String, message: String) {
    Column(
        Modifier.fillMaxWidth().padding(26.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Icon(icon, null, tint = PinkSoft, modifier = Modifier.size(43.dp))
        Spacer(Modifier.height(14.dp))
        Text(title, color = White, fontSize = 17.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center)
        Spacer(Modifier.height(7.dp))
        Text(message, color = Muted, fontSize = 12.sp, lineHeight = 18.sp, textAlign = TextAlign.Center)
    }
}

enum class YagodkaPage(val title: String) {
    HOME("Главная"), FEED("Лента"), MESSAGES("Сообщения"), MESSAGES_WEB("Сообщения VK"), PROFILE("Профиль"),
    SERVICES("Сервисы"), COMMUNITIES("Сообщества"), FRIENDS("Друзья"),
    PHOTOS("Фотографии"), VIDEO("Видео"), MUSIC("Музыка"), MEDIA("Медиа"),
    VOICE("Голосовое сообщение"), SETTINGS("Настройки"),
    SEARCH("Поиск"), USER_PROFILE("Профиль пользователя"), SUBSCRIPTIONS("Подписки"), NOTIFICATIONS("Уведомления"), CHAT("Переписка"), AUTH("Подключение VK"),
    DIAGNOSTICS("Диагностика приложения"),
    WALL("Стена"), BOOKMARKS("Закладки"), GIFTS("Подарки"), ANSWERS("Ответы"), FULL_PROFILE("Полный профиль")
}
