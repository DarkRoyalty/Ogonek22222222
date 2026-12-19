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
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                brush = androidx.compose.ui.graphics.Brush.verticalGradient(
                    colors = listOf(Color(0xFF171326), NFBackground, Color(0xFF090A10))
                )
            )
    ) {
        // Soft ambient accents keep the screen atmospheric without competing with the content.
        Box(
            Modifier
                .align(Alignment.TopEnd)
                .offset(x = 82.dp, y = (-74).dp)
                .size(250.dp)
                .clip(CircleShape)
                .background(Color(0xFF8C63E8).copy(alpha = 0.13f))
        )
        Box(
            Modifier
                .align(Alignment.BottomStart)
                .offset(x = (-105).dp, y = 95.dp)
                .size(230.dp)
                .clip(CircleShape)
                .background(Color(0xFF5A43A8).copy(alpha = 0.12f))
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(androidx.compose.foundation.rememberScrollState())
                .padding(horizontal = 26.dp, vertical = 34.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Surface(
                color = Color(0xFF28213D).copy(alpha = 0.88f),
                shape = RoundedCornerShape(50.dp),
                border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF8E75C9).copy(alpha = 0.28f))
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = 13.dp, vertical = 7.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(7.dp)
                ) {
                    Box(Modifier.size(6.dp).clip(CircleShape).background(Color(0xFFB69AFF)))
                    Text(
                        "ВАШЕ ПРОСТРАНСТВО",
                        color = Color(0xFFD8CCF5),
                        fontSize = 9.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.5.sp
                    )
                }
            }

            Spacer(Modifier.height(28.dp))

            Box(
                modifier = Modifier
                    .size(92.dp)
                    .clip(RoundedCornerShape(29.dp))
                    .background(
                        brush = androidx.compose.ui.graphics.Brush.linearGradient(
                            colors = listOf(Color(0xFFB49AFF), Color(0xFF7651C8), Color(0xFF51358F))
                        )
                    ),
                contentAlignment = Alignment.Center
            ) {
                Text("NF", color = Color.White, fontSize = 35.sp, fontWeight = FontWeight.Black, letterSpacing = (-1).sp)
            }

            Spacer(Modifier.height(20.dp))
            Text(
                "NO FEELINGS",
                color = NFText,
                fontSize = 27.sp,
                fontWeight = FontWeight.Black,
                letterSpacing = 3.2.sp
            )
            Spacer(Modifier.height(9.dp))
            Text(
                "Твой социальный мир.\nТвои правила.",
                color = Color(0xFFC5BED5),
                fontSize = 16.sp,
                lineHeight = 24.sp,
                textAlign = androidx.compose.ui.text.style.TextAlign.Center
            )

            Spacer(Modifier.height(30.dp))

            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = Color(0xFF191824).copy(alpha = 0.94f),
                shape = RoundedCornerShape(25.dp),
                border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF393148))
            ) {
                Column(
                    modifier = Modifier.padding(19.dp),
                    verticalArrangement = Arrangement.spacedBy(15.dp)
                ) {
                    Text("Начни с авторизации", color = NFText, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                    Text(
                        "Войди через VK, чтобы перейти к своему аккаунту. Или сначала осмотрись в гостевом режиме.",
                        color = NFMuted,
                        fontSize = 12.sp,
                        lineHeight = 18.sp
                    )

                    Button(
                        onClick = onVkLogin,
                        modifier = Modifier.fillMaxWidth().height(56.dp),
                        shape = RoundedCornerShape(17.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF8C6BE0), contentColor = Color.White)
                    ) {
                        Icon(Icons.Default.AccountCircle, contentDescription = null)
                        Spacer(Modifier.width(10.dp))
                        Text("Войти через VK", fontSize = 15.sp, fontWeight = FontWeight.Bold)
                        Spacer(Modifier.weight(1f))
                        Icon(Icons.Default.ArrowForward, contentDescription = null, modifier = Modifier.size(18.dp))
                    }

                    OutlinedButton(
                        onClick = onContinue,
                        modifier = Modifier.fillMaxWidth().height(54.dp),
                        shape = RoundedCornerShape(17.dp),
                        border = androidx.compose.foundation.BorderStroke(1.dp, Color(0xFF514767)),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = NFText)
                    ) {
                        Icon(Icons.Default.Explore, contentDescription = null, tint = Color(0xFFC2B1F2))
                        Spacer(Modifier.width(9.dp))
                        Text("Продолжить как гость", fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                    }

                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Icon(Icons.Default.Lock, contentDescription = null, tint = Color(0xFFB7A5E8), modifier = Modifier.size(15.dp))
                        Text(
                            "Вход выполняется на официальной странице VK.",
                            color = NFMuted,
                            fontSize = 10.sp,
                            lineHeight = 15.sp
                        )
                    }
                }
            }

            Spacer(Modifier.height(24.dp))
            Text(
                "НЕЗАВИСИМЫЙ КЛИЕНТ · РАННЯЯ ВЕРСИЯ",
                color = Color(0xFF777184),
                fontSize = 9.sp,
                fontWeight = FontWeight.Medium,
                letterSpacing = 1.25.sp,
                textAlign = androidx.compose.ui.text.style.TextAlign.Center
            )
        }
    }
}

@Composable
fun HomeScreen(onOpen: (String) -> Unit) {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        item {
            Text("VK NO FEELINGS", color = NFViolet, fontSize = 11.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 2.sp)
            Text("Всё своё.\nБез лишнего.", color = NFText, fontSize = 34.sp, lineHeight = 39.sp, fontWeight = FontWeight.ExtraBold)
            Text("Независимый клиент · ранняя версия", color = NFMuted, fontSize = 13.sp)
        }
        item {
            Surface(shape = RoundedCornerShape(24.dp), color = NFSurface) {
                Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        NFAvatar("NF", 48); Spacer(Modifier.width(12.dp))
                        Column { Text("Добро пожаловать", color = NFText, fontWeight = FontWeight.Bold, fontSize = 17.sp); Text("Гостевой режим активен", color = NFMuted, fontSize = 12.sp) }
                    }
                    Text("Интерфейс работает автономно. Реальные публикации и переписки подключим через сервер и разрешённые API.", color = NFMuted, fontSize = 13.sp, lineHeight = 19.sp)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { onOpen("Лента") }) { Text("Открыть ленту") }
                        OutlinedButton(onClick = { onOpen("Сообщения") }) { Text("Сообщения") }
                    }
                }
            }
        }
        item { SectionLabel("РАЗДЕЛЫ") }
        item { FeatureRow(Icons.Default.DynamicFeed, "Лента", "Публикации и обновления") { onOpen("Лента") } }
        item { FeatureRow(Icons.Default.ChatBubbleOutline, "Сообщения", "Диалоги и переписки") { onOpen("Сообщения") } }
        item { FeatureRow(Icons.Default.Groups, "Сообщества", "Группы и подписки") { onOpen("Сообщества") } }
        item { FeatureRow(Icons.Default.PermMedia, "Медиа", "Фото, видео и музыка") { onOpen("Медиа") } }
        item { FeatureRow(Icons.Default.Person, "Профиль", "Личная страница и настройки") { onOpen("Профиль") } }
    }
}

@Composable
fun FeedScreen(posts: List<FeedPost>) {
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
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
                        NFAvatar(post.author.take(1), 42); Spacer(Modifier.width(10.dp))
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
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { PageTitle("Сообщения", "Ваши диалоги") }
        item {
            OutlinedTextField(value = "", onValueChange = {}, modifier = Modifier.fillMaxWidth(), enabled = false,
                placeholder = { Text("Поиск по диалогам — скоро") }, leadingIcon = { Icon(Icons.Default.Search, null) }, shape = RoundedCornerShape(15.dp))
        }
        items(chats, key = { it.id }) { chat ->
            Surface(color = NFSurface, shape = RoundedCornerShape(17.dp)) {
                Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                    NFAvatar(chat.title.take(1), 46); Spacer(Modifier.width(12.dp))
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
        Spacer(Modifier.height(10.dp)); NFAvatar("NF", 88)
        Text("No Feelings", color = NFText, fontSize = 22.sp, fontWeight = FontWeight.Bold)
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
