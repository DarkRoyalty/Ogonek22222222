package com.vknofeelings.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.AppPreferences
import com.vknofeelings.app.data.ChatPreview
import com.vknofeelings.app.data.FeedPost

private data class LocalMessage(val id: Long, val text: String, val mine: Boolean, val time: String)

@Composable
fun InteractiveFeedScreen(initialPosts: List<FeedPost>) {
    var posts by remember { mutableStateOf(initialPosts) }
    var composerOpen by remember { mutableStateOf(false) }
    var draft by remember { mutableStateOf("") }

    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) { PageTitle("Лента", "Ваш поток публикаций") }
                FilledTonalIconButton(onClick = { composerOpen = true }) { Icon(Icons.Default.Add, "Создать запись") }
            }
            Spacer(Modifier.height(8.dp))
            Surface(color = NFSurface, shape = RoundedCornerShape(14.dp)) {
                Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Info, null, tint = NFViolet)
                    Spacer(Modifier.width(8.dp))
                    Text("Локальный предпросмотр. Публикации пока не отправляются в сеть.", color = NFMuted, fontSize = 11.sp)
                }
            }
        }
        items(posts, key = { it.id }) { post ->
            Surface(color = NFSurface, shape = RoundedCornerShape(20.dp)) {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        NFAvatar(post.author.take(1), 42)
                        Spacer(Modifier.width(10.dp))
                        Column(Modifier.weight(1f)) {
                            Text(post.author, color = NFText, fontWeight = FontWeight.Bold)
                            Text("${post.handle} · ${post.time}", color = NFMuted, fontSize = 11.sp)
                        }
                        IconButton(onClick = {}) { Icon(Icons.Default.MoreVert, null, tint = NFMuted) }
                    }
                    Text(post.text, color = NFText, fontSize = 14.sp, lineHeight = 21.sp)
                    HorizontalDivider(color = NFLine)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        TextButton(onClick = {
                            posts = posts.map { if (it.id == post.id) it.copy(isLiked = !it.isLiked, likes = it.likes + if (it.isLiked) -1 else 1) else it }
                        }) {
                            Icon(if (post.isLiked) Icons.Default.Favorite else Icons.Default.FavoriteBorder, null,
                                tint = if (post.isLiked) Color(0xFFFF6B86) else NFMuted)
                            Spacer(Modifier.width(5.dp)); Text(post.likes.toString())
                        }
                        TextButton(onClick = {}) {
                            Icon(Icons.Default.ChatBubbleOutline, null); Spacer(Modifier.width(5.dp)); Text(post.comments.toString())
                        }
                        Spacer(Modifier.weight(1f))
                        IconButton(onClick = {
                            posts = posts.map { if (it.id == post.id) it.copy(isSaved = !it.isSaved) else it }
                        }) {
                            Icon(if (post.isSaved) Icons.Default.Bookmark else Icons.Default.BookmarkBorder, null,
                                tint = if (post.isSaved) NFViolet else NFMuted)
                        }
                    }
                }
            }
        }
    }

    if (composerOpen) {
        AlertDialog(
            onDismissRequest = { composerOpen = false },
            title = { Text("Новая публикация") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(value = draft, onValueChange = { draft = it }, modifier = Modifier.fillMaxWidth(),
                        placeholder = { Text("О чём хотите рассказать?") }, minLines = 3)
                    Text("Запись сохранится только в текущем сеансе приложения.", color = NFMuted, fontSize = 11.sp)
                }
            },
            confirmButton = {
                Button(enabled = draft.isNotBlank(), onClick = {
                    posts = listOf(FeedPost(System.currentTimeMillis(), "Гостевой профиль", "@guest", "только что", draft.trim(), 0, 0)) + posts
                    draft = ""; composerOpen = false
                }) { Text("Добавить") }
            },
            dismissButton = { TextButton(onClick = { composerOpen = false }) { Text("Отмена") } }
        )
    }
}

@Composable
fun InteractiveMessagesScreen(chats: List<ChatPreview>, onOpenChat: (ChatPreview) -> Unit) {
    var search by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 10.dp)) {
            PageTitle("Сообщения", "Диалоги и переписки")
            Spacer(Modifier.height(10.dp))
            OutlinedTextField(value = search, onValueChange = { search = it }, modifier = Modifier.fillMaxWidth(),
                placeholder = { Text("Поиск по диалогам") }, leadingIcon = { Icon(Icons.Default.Search, null) },
                singleLine = true, shape = RoundedCornerShape(15.dp))
        }
        LazyColumn(contentPadding = PaddingValues(horizontal = 16.dp, vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
            items(chats.filter { it.title.contains(search, true) || it.subtitle.contains(search, true) }, key = { it.id }) { chat ->
                Surface(color = NFSurface, shape = RoundedCornerShape(17.dp), modifier = Modifier.fillMaxWidth().clickable { onOpenChat(chat) }) {
                    Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                        NFAvatar(chat.title.take(1), 46); Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f)) {
                            Text(chat.title, color = NFText, fontWeight = FontWeight.SemiBold)
                            Text(chat.subtitle, color = NFMuted, fontSize = 12.sp, maxLines = 1)
                        }
                        Column(horizontalAlignment = Alignment.End) {
                            Text(chat.time, color = NFMuted, fontSize = 10.sp)
                            if (chat.unread > 0) Text(chat.unread.toString(), color = NFViolet, fontWeight = FontWeight.Bold)
                        }
                    }
                }
            }
            item { Text("Демо-диалоги. Сообщения пока не отправляются другим пользователям.", color = NFMuted, fontSize = 11.sp) }
        }
    }
}

@Composable
fun LocalChatScreen(chat: ChatPreview, onBack: () -> Unit) {
    val messages = remember(chat.id) {
        mutableStateListOf(
            LocalMessage(1, chat.subtitle, false, chat.time),
            LocalMessage(2, "Это локальный макет переписки VK No Feelings.", false, "12:41")
        )
    }
    var draft by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize()) {
        Row(Modifier.fillMaxWidth().background(NFSurface).padding(horizontal = 8.dp, vertical = 7.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, "Назад") }
            NFAvatar(chat.title.take(1), 38); Spacer(Modifier.width(10.dp))
            Column { Text(chat.title, color = NFText, fontWeight = FontWeight.Bold); Text("локальная переписка", color = NFMuted, fontSize = 10.sp) }
        }
        LazyColumn(Modifier.weight(1f).fillMaxWidth(), contentPadding = PaddingValues(14.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
            items(messages, key = { it.id }) { message ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = if (message.mine) Arrangement.End else Arrangement.Start) {
                    Surface(color = if (message.mine) Color(0xFF40336B) else NFSurface, shape = RoundedCornerShape(16.dp)) {
                        Column(Modifier.widthIn(max = 290.dp).padding(horizontal = 13.dp, vertical = 9.dp)) {
                            Text(message.text, color = NFText, fontSize = 14.sp)
                            Text(message.time, color = NFMuted, fontSize = 9.sp, modifier = Modifier.align(Alignment.End))
                        }
                    }
                }
            }
        }
        Row(Modifier.fillMaxWidth().background(NFSurface).padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(value = draft, onValueChange = { draft = it }, modifier = Modifier.weight(1f),
                placeholder = { Text("Сообщение") }, maxLines = 4, shape = RoundedCornerShape(22.dp))
            Spacer(Modifier.width(7.dp))
            FilledIconButton(enabled = draft.isNotBlank(), onClick = {
                messages.add(LocalMessage(System.currentTimeMillis(), draft.trim(), true, "сейчас")); draft = ""
            }) { Icon(Icons.Default.Send, "Отправить") }
        }
    }
}

@Composable
fun MediaHubScreen(title: String, onOpen: (String) -> Unit) {
    val entries = when (title.lowercase()) {
        "сообщества" -> listOf("Мои сообщества" to "Список групп и подписок", "Рекомендации" to "Подборки сообществ", "Обсуждения" to "Темы и комментарии")
        "фотографии", "медиа" -> listOf("Альбомы" to "Коллекции изображений", "Загрузки" to "Локальные файлы", "Сохранённое" to "Избранные изображения")
        "видео" -> listOf("Видеотека" to "Просмотренные и сохранённые", "Плейлисты" to "Подборки видео")
        "музыка" -> listOf("Моя музыка" to "Музыкальная библиотека", "Плейлисты" to "Ваши подборки", "Недавно слушали" to "История воспроизведения")
        "закладки" -> listOf("Публикации" to "Сохранённые записи", "Ссылки" to "Сохранённые материалы", "Медиа" to "Избранные файлы")
        else -> listOf("Люди" to "Поиск пользователей", "Сообщества" to "Поиск групп", "Публикации" to "Поиск по записям")
    }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { PageTitle(title, "Разделы клиента") }
        item {
            Surface(color = NFSurface, shape = RoundedCornerShape(15.dp)) {
                Row(Modifier.fillMaxWidth().padding(13.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Info, null, tint = NFViolet); Spacer(Modifier.width(8.dp))
                    Text("Пока доступна структура интерфейса. Контент подключим позже.", color = NFMuted, fontSize = 11.sp)
                }
            }
        }
        items(entries) { entry -> FeatureRow(Icons.Default.FolderOpen, entry.first, entry.second) { onOpen(entry.first) } }
    }
}

@Composable
fun PreferencesScreen(preferences: AppPreferences) {
    var compact by remember { mutableStateOf(preferences.compactMode) }
    var stories by remember { mutableStateOf(preferences.hideStories) }
    var recommendations by remember { mutableStateOf(preferences.hideRecommendations) }
    var quiet by remember { mutableStateOf(preferences.quietNotifications) }
    var previews by remember { mutableStateOf(preferences.showMessagePreviews) }
    var media by remember { mutableStateOf(preferences.saveMediaEnabled) }

    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item { PageTitle("Настройки", "Параметры сохраняются на устройстве") }
        item { PreferenceToggle("Компактный интерфейс", "Уменьшить отступы в списках", compact) { compact = it; preferences.compactMode = it } }
        item { PreferenceToggle("Скрывать истории", "Скрыть блок историй в ленте", stories) { stories = it; preferences.hideStories = it } }
        item { PreferenceToggle("Скрывать рекомендации", "Не показывать рекомендательные блоки", recommendations) { recommendations = it; preferences.hideRecommendations = it } }
        item { PreferenceToggle("Тихие уведомления", "Отключить звук уведомлений приложения", quiet) { quiet = it; preferences.quietNotifications = it } }
        item { PreferenceToggle("Предпросмотр сообщений", "Показывать текст в уведомлениях", previews) { previews = it; preferences.showMessagePreviews = it } }
        item { PreferenceToggle("Сохранять медиа", "Разрешить сохранение файлов в приложении", media) { media = it; preferences.saveMediaEnabled = it } }
        item { Text("Настройки локальные. Они не отправляются на сервер.", color = NFMuted, fontSize = 11.sp) }
    }
}

@Composable
private fun PreferenceToggle(title: String, subtitle: String, checked: Boolean, onChecked: (Boolean) -> Unit) {
    Surface(color = NFSurface, shape = RoundedCornerShape(16.dp)) {
        Row(Modifier.fillMaxWidth().padding(start = 15.dp, end = 10.dp, top = 10.dp, bottom = 10.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(title, color = NFText, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                Text(subtitle, color = NFMuted, fontSize = 11.sp)
            }
            Switch(checked = checked, onCheckedChange = onChecked)
        }
    }
}


@Composable
fun EditableGuestProfile(preferences: AppPreferences) {
    var name by remember { mutableStateOf(preferences.profileName) }
    var bio by remember { mutableStateOf(preferences.profileBio) }
    var editOpen by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize().padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        PageTitle("Профиль", "Локальный профиль этого устройства")
        Spacer(Modifier.height(8.dp))
        NFAvatar(name.trim().firstOrNull()?.uppercase() ?: "N", 92)
        Text(name, color = NFText, fontSize = 23.sp, fontWeight = FontWeight.Bold)
        Text(bio, color = NFMuted, fontSize = 13.sp)
        Button(onClick = { editOpen = true }) { Icon(Icons.Default.Edit, null); Spacer(Modifier.width(8.dp)); Text("Изменить профиль") }
        Surface(color = NFSurface, shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Гостевой режим", color = NFText, fontWeight = FontWeight.Bold)
                Text("Имя и описание сохраняются только на этом устройстве. Это не профиль VK и он не виден другим пользователям.", color = NFMuted, fontSize = 12.sp, lineHeight = 18.sp)
            }
        }
    }
    if (editOpen) {
        AlertDialog(
            onDismissRequest = { editOpen = false },
            title = { Text("Редактировать профиль") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    OutlinedTextField(value = name, onValueChange = { name = it.take(40) }, label = { Text("Имя") }, singleLine = true)
                    OutlinedTextField(value = bio, onValueChange = { bio = it.take(120) }, label = { Text("О себе") }, minLines = 2)
                }
            },
            confirmButton = {
                Button(onClick = {
                    val safeName = name.trim().ifBlank { "No Feelings" }
                    name = safeName
                    preferences.profileName = safeName
                    preferences.profileBio = bio.trim()
                    bio = bio.trim()
                    editOpen = false
                }) { Text("Сохранить") }
            },
            dismissButton = { TextButton(onClick = { editOpen = false }) { Text("Отмена") } }
        )
    }
}
