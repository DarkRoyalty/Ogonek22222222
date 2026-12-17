package com.vknofeelings.app.ui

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
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.ChatPreview
import com.vknofeelings.app.data.FeedPost

@Composable
fun LoginScreen(onContinue: () -> Unit, onVkLogin: () -> Unit) {
    Box(Modifier.fillMaxSize().background(NFBackground)) {
        Column(Modifier.fillMaxWidth().align(Alignment.Center).padding(horizontal = 28.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(18.dp)) {
            Box(Modifier.size(86.dp).clip(RoundedCornerShape(28.dp)).background(NFViolet), contentAlignment = Alignment.Center) {
                Text("Я", color = Color.White, fontSize = 34.sp, fontWeight = FontWeight.Black)
            }
            Text("ЯГОДКА", color = NFText, fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 3.sp)
            Text("Твой социальный мир.\nТвои правила.", color = NFMuted, fontSize = 15.sp, lineHeight = 23.sp)
            Spacer(Modifier.height(8.dp))
            Button(onClick = onVkLogin, modifier = Modifier.fillMaxWidth().height(54.dp), shape = RoundedCornerShape(16.dp)) {
                Icon(Icons.Default.AccountCircle, null); Spacer(Modifier.width(10.dp)); Text("Войти через VK")
            }
            OutlinedButton(onClick = onContinue, modifier = Modifier.fillMaxWidth().height(54.dp), shape = RoundedCornerShape(16.dp)) {
                Text("Продолжить без авторизации")
            }
            Text("Авторизация VK пока не подключена. Не вводи пароль на сторонних страницах.", color = NFMuted, fontSize = 11.sp, lineHeight = 16.sp)
        }
        Text("VK ЯГОДКА · EARLY ACCESS", Modifier.align(Alignment.BottomCenter).padding(bottom = 26.dp), color = NFMuted, fontSize = 10.sp, letterSpacing = 1.4.sp)
    }
}

@Composable
fun HomeScreen(onOpen: (String) -> Unit) {
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = NFSurface,
                shape = RoundedCornerShape(22.dp)
            ) {
                Row(
                    Modifier.padding(horizontal = 16.dp, vertical = 14.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        Modifier.size(48.dp).clip(RoundedCornerShape(16.dp)).background(NFViolet),
                        contentAlignment = Alignment.Center
                    ) { Text("Я", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Black) }
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text("Всё важное рядом", color = NFText, fontSize = 17.sp, fontWeight = FontWeight.Bold)
                        Text("Ягодка · личное пространство", color = NFMuted, fontSize = 11.sp)
                    }
                    Icon(Icons.Default.ChevronRight, null, tint = NFMuted)
                }
            }
        }
        item { SectionLabel("БЫСТРЫЙ ДОСТУП") }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                QuickAction(Icons.Default.DynamicFeed, "Лента", Modifier.weight(1f)) { onOpen("Лента") }
                QuickAction(Icons.Default.ChatBubbleOutline, "Сообщения", Modifier.weight(1f)) { onOpen("Сообщения") }
                QuickAction(Icons.Default.PermMedia, "Медиа", Modifier.weight(1f)) { onOpen("Медиа") }
            }
        }
        item { SectionLabel("РАЗДЕЛЫ") }
        item { FeatureRow(Icons.Default.Groups, "Сообщества", "Группы и подписки") { onOpen("Сообщества") } }
        item { FeatureRow(Icons.Default.PhotoLibrary, "Фотографии", "Альбомы и изображения") { onOpen("Фотографии") } }
        item { FeatureRow(Icons.Default.PlayCircleOutline, "Видео", "Видеотека") { onOpen("Видео") } }
        item { FeatureRow(Icons.Default.MusicNote, "Музыка", "Музыкальная библиотека") { onOpen("Музыка") } }
        item {
            Surface(color = NFSurfaceElevated, shape = RoundedCornerShape(14.dp)) {
                Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Info, null, tint = NFViolet, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(9.dp))
                    Text("Гостевой режим: данные пока сохраняются локально.", color = NFMuted, fontSize = 11.sp)
                }
            }
        }
    }
}

@Composable
private fun QuickAction(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    title: String,
    modifier: Modifier = Modifier,
    onClick: () -> Unit
) {
    Surface(
        modifier = modifier.clickable(onClick = onClick),
        color = NFSurface,
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            Modifier.padding(vertical = 13.dp, horizontal = 5.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(7.dp)
        ) {
            Icon(icon, null, tint = NFViolet, modifier = Modifier.size(22.dp))
            Text(title, color = NFText, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
        }
    }
}

@Composable
fun FeedScreen(posts: List<FeedPost>) {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        item {
            PageTitle("Лента", "Публикации и обновления")
            Surface(color = NFSurface, shape = RoundedCornerShape(16.dp)) {
                Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Info, null, tint = NFViolet); Spacer(Modifier.width(10.dp))
                    Text("Сейчас отображаются демонстрационные записи.", color = NFMuted, fontSize = 12.sp)
                }
            }
        }
        items(posts, key = { it.id }) { post ->
            Surface(color = NFSurface, shape = RoundedCornerShape(20.dp)) {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        NFAvatar(post.author.take(1), 38); Spacer(Modifier.width(10.dp))
                        Column(Modifier.weight(1f)) {
                            Text(post.author, color = NFText, fontWeight = FontWeight.Bold)
                            Text("${post.handle} · ${post.time}", color = NFMuted, fontSize = 11.sp)
                        }
                        IconButton(onClick = {}) { Icon(Icons.Default.MoreHoriz, null, tint = NFMuted) }
                    }
                    Text(post.text, color = NFText, fontSize = 14.sp, lineHeight = 21.sp)
                    HorizontalDivider(color = NFLine)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        TextButton(onClick = {}) { Icon(Icons.Default.FavoriteBorder, null); Spacer(Modifier.width(5.dp)); Text(post.likes.toString()) }
                        TextButton(onClick = {}) { Icon(Icons.Default.ChatBubbleOutline, null); Spacer(Modifier.width(5.dp)); Text(post.comments.toString()) }
                        Spacer(Modifier.weight(1f))
                        IconButton(onClick = {}) { Icon(Icons.Default.BookmarkBorder, null, tint = NFMuted) }
                    }
                }
            }
        }
    }
}

@Composable
fun MessagesScreen(chats: List<ChatPreview>) {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
        item { PageTitle("Сообщения", "Ваши диалоги") }
        item {
            OutlinedTextField(value = "", onValueChange = {}, modifier = Modifier.fillMaxWidth(), enabled = false,
                placeholder = { Text("Поиск по диалогам — скоро") }, leadingIcon = { Icon(Icons.Default.Search, null) }, shape = RoundedCornerShape(15.dp))
        }
        items(chats, key = { it.id }) { chat ->
            Surface(color = NFSurface, shape = RoundedCornerShape(17.dp)) {
                Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                    NFAvatar(chat.title.take(1), 42); Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(chat.title, color = NFText, fontWeight = FontWeight.SemiBold)
                        Text(chat.subtitle, color = NFMuted, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                    Column(horizontalAlignment = Alignment.End) {
                        Text(chat.time, color = NFMuted, fontSize = 10.sp)
                        if (chat.unread > 0) Text(chat.unread.toString(), color = NFViolet, fontWeight = FontWeight.Bold)
                    }
                }
            }
        }
        item { Text("Диалоги пока демонстрационные. Онлайн-обмен сообщениями требует серверной части.", color = NFMuted, fontSize = 11.sp) }
    }
}

@Composable
fun ServicesScreen(onOpen: (String) -> Unit) {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(11.dp)) {
        item { PageTitle("Сервисы", "Дополнительные разделы клиента") }
        item { FeatureRow(Icons.Default.Groups, "Сообщества", "Группы, подписки и обсуждения") { onOpen("Сообщества") } }
        item { FeatureRow(Icons.Default.PhotoLibrary, "Фотографии", "Альбомы и просмотр изображений") { onOpen("Фотографии") } }
        item { FeatureRow(Icons.Default.PlayCircleOutline, "Видео", "Видеотека и просмотр") { onOpen("Видео") } }
        item { FeatureRow(Icons.Default.MusicNote, "Музыка", "Музыкальный раздел") { onOpen("Музыка") } }
        item { FeatureRow(Icons.Default.Bookmarks, "Закладки", "Сохранённые материалы") { onOpen("Закладки") } }
        item { FeatureRow(Icons.Default.Search, "Поиск", "Поиск по разделам") { onOpen("Поиск") } }
    }
}

@Composable
fun ProfileScreen() {
    Column(Modifier.fillMaxSize().padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        PageTitle("Профиль", "Локальный гостевой профиль")
        Spacer(Modifier.height(10.dp)); NFAvatar("Я", 88)
        Text("Ягодка", color = NFText, fontSize = 22.sp, fontWeight = FontWeight.Bold)
        Text("Гостевой профиль · VK не подключён", color = NFMuted, fontSize = 12.sp)
        Surface(color = NFSurface, shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Профиль приложения", color = NFText, fontWeight = FontWeight.Bold)
                Text("После появления собственного backend здесь можно будет хранить настройки и пользовательские данные отдельно от VK.", color = NFMuted, fontSize = 13.sp, lineHeight = 19.sp)
            }
        }
    }
}

@Composable
fun SettingsScreen() {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { PageTitle("Настройки", "Персонализация клиента") }
        item { FeatureRow(Icons.Default.Palette, "Оформление", "Тема и внешний вид") {} }
        item { FeatureRow(Icons.Default.Notifications, "Уведомления", "Настройки уведомлений") {} }
        item { FeatureRow(Icons.Default.Lock, "Приватность", "Локальные данные и безопасность") {} }
        item { FeatureRow(Icons.Default.Storage, "Хранилище", "Кэш и загруженные файлы") {} }
        item { FeatureRow(Icons.Default.Info, "О приложении", "VK No Feelings · 0.5.0") {} }
    }
}

@Composable
fun PlaceholderScreen(title: String) {
    Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        PageTitle(title, "Раздел подготовлен для следующего этапа разработки")
        Surface(color = NFSurface, shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(Icons.Default.Construction, null, tint = NFViolet, modifier = Modifier.size(28.dp))
                Text("Раздел в разработке", color = NFText, fontWeight = FontWeight.Bold)
                Text("Здесь появится полноценная функция после подключения источников данных и серверной логики.", color = NFMuted, fontSize = 13.sp, lineHeight = 19.sp)
            }
        }
    }
}

@Composable
fun FeatureRow(icon: androidx.compose.ui.graphics.vector.ImageVector, title: String, subtitle: String, onClick: () -> Unit) {
    Surface(color = NFSurface, shape = RoundedCornerShape(17.dp), modifier = Modifier.fillMaxWidth().clickable(onClick = onClick)) {
        Row(Modifier.padding(15.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(42.dp).clip(RoundedCornerShape(13.dp)).background(NFSurfaceElevated), contentAlignment = Alignment.Center) { Icon(icon, null, tint = NFViolet) }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) { Text(title, color = NFText, fontWeight = FontWeight.SemiBold); Text(subtitle, color = NFMuted, fontSize = 11.sp) }
            Icon(Icons.Default.ChevronRight, null, tint = NFMuted)
        }
    }
}

@Composable
fun PageTitle(title: String, subtitle: String) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(title, color = NFText, fontSize = 27.sp, fontWeight = FontWeight.Bold)
        Text(subtitle, color = NFMuted, fontSize = 12.sp)
    }
}
@Composable fun SectionLabel(text: String) { Text(text, color = NFMuted, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp) }
@Composable fun NFAvatar(text: String, size: Int) {
    Box(Modifier.size(size.dp).clip(CircleShape).background(NFViolet), contentAlignment = Alignment.Center) {
        Text(text, color = Color.White, fontSize = (size / 2.7).sp, fontWeight = FontWeight.Black)
    }
}
