package com.vknofeelings.app.ui

import android.widget.Toast

import com.vknofeelings.yagodka.voice.VoiceStudioPanel

import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Pink = YagodkaVisual.Pink
private val PinkSoft = Color(0xFFFF8CDC)
private val Card = Color(0xB31A101D)
private val Muted = YagodkaVisual.Muted
private val White = YagodkaVisual.Text

@Composable
fun YagodkaHomeScreen(
    onOpen: (YagodkaPage) -> Unit,
    onSignIn: () -> Unit,
    hasLegacySession: Boolean = false,
    hasWebSession: Boolean = false
) {
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 10.dp, bottom = 26.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconButton(onClick = { onOpen(YagodkaPage.SEARCH) }) {
                    Icon(Icons.Default.CameraAlt, contentDescription = "Камера", tint = White)
                }
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(1.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Новости", color = White, fontSize = 21.sp, fontWeight = FontWeight.Bold)
                        Icon(Icons.Default.ExpandMore, contentDescription = "Выбрать ленту", tint = PinkSoft)
                    }
                    Text("Интересное", color = Muted, fontSize = 12.sp)
                }
                IconButton(onClick = { onOpen(YagodkaPage.NOTIFICATIONS) }) {
                    Icon(Icons.Default.NotificationsNone, contentDescription = "Уведомления", tint = White)
                }
            }
        }
        item {
            YagodkaGlassCard(Modifier.fillMaxWidth()) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 15.dp, vertical = 13.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        Modifier.size(42.dp).clip(CircleShape)
                            .background(Brush.linearGradient(listOf(Pink, YagodkaVisual.DeepViolet))),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(Icons.Default.AccountCircle, contentDescription = null, tint = White)
                    }
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(
                            when {
                                hasLegacySession -> "Сессия VK подключена"
                                hasWebSession -> "Вход на VK найден"
                                else -> "Подключите VK"
                            },
                            color = White,
                            fontSize = 14.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            if (hasLegacySession || hasWebSession) "Что у Вас нового?" else "Войдите, чтобы публиковать записи",
                            color = Muted,
                            fontSize = 12.sp
                        )
                    }
                    IconButton(onClick = { if (hasLegacySession || hasWebSession) onOpen(YagodkaPage.FEED) else onSignIn() }) {
                        Icon(Icons.Default.Add, contentDescription = "Создать запись", tint = PinkSoft)
                    }
                }
            }
        }
        item {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text("Истории", color = White, fontSize = 16.sp, fontWeight = FontWeight.Bold)
                Text("Все", color = PinkSoft, fontSize = 12.sp, modifier = Modifier.clickable { onOpen(YagodkaPage.FEED) })
            }
            YagodkaGlassCard(Modifier.fillMaxWidth()) {
                Row(
                    Modifier.fillMaxWidth().padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        Modifier.size(46.dp).border(2.dp, YagodkaVisual.Accent, CircleShape)
                            .padding(3.dp).clip(CircleShape).background(Color(0x331A101D)),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(Icons.Default.Add, contentDescription = null, tint = PinkSoft)
                    }
                    Spacer(Modifier.width(12.dp))
                    Column {
                        Text("Истории появятся здесь", color = White, fontSize = 13.sp, fontWeight = FontWeight.Medium)
                        Text("Покажем только реальные истории аккаунта.", color = Muted, fontSize = 11.sp)
                    }
                }
            }
        }
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Публикации", color = White, fontSize = 16.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                TextButton(onClick = { onOpen(YagodkaPage.FEED) }) { Text("Открыть ленту", color = PinkSoft) }
            }
            EmptyPanel(
                Icons.Default.DynamicFeed,
                "Пока нет публикаций",
                if (hasLegacySession || hasWebSession) "В ленте пока нет загруженных записей." else "Подключите VK, чтобы увидеть публикации и подписки."
            )
        }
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
                color = Color(0xB31A101D),
                shape = RoundedCornerShape(24.dp),
                border = androidx.compose.foundation.BorderStroke(1.dp, YagodkaVisual.GlassBorder)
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
        item { Text("ФОТО, МУЗЫКА И ВИДЕО", color = PinkSoft, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.sp) }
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
fun YagodkaSettingsScreen(onOpen: (YagodkaPage) -> Unit) {
    val context = LocalContext.current
    dev.yagodka.ui.YagodkaSettingsHostScreen(
        onCategorySelected = { category ->
            when (category.id) {
                "voice_studio" -> onOpen(YagodkaPage.VOICE)
                "vk_original" -> onOpen(YagodkaPage.VK_SETTINGS)
                else -> Toast.makeText(
                    context,
                    "Раздел «${category.title}» будет подключён к соответствующему модулю.",
                    Toast.LENGTH_SHORT
                ).show()
            }
        },
        modifier = Modifier.fillMaxSize()
    )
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
    SERVICES("Сервисы"), COMMUNITIES("Сообщества"), COMMUNITIES_WEB("Сообщества VK"), FRIENDS("Друзья"), FRIENDS_WEB("Друзья VK"),
    PHOTOS("Фотографии"), VIDEO("Видео"), MUSIC("Музыка"), MEDIA("Медиа"),
    VOICE("Голосовое сообщение"), SETTINGS("Настройки"),
    SEARCH("Поиск"), NOTIFICATIONS("Уведомления"), CHAT("Переписка"), AUTH("Подключение VK"),
    WALL("Стена"), BOOKMARKS("Закладки"), GIFTS("Подарки"), ANSWERS("Ответы"), FULL_PROFILE("Полный профиль"),
    AUTH_DIAGNOSTICS("Доступ и разрешения"), VK_SETTINGS("Настройки VK")
}
