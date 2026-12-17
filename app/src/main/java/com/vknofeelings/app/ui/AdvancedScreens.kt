package com.vknofeelings.app.ui

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.graphics.BitmapFactory
import android.net.Uri
import android.widget.VideoView
import android.widget.MediaController
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTransformGestures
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
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import com.vknofeelings.app.data.AppPreferences
import com.vknofeelings.app.data.ChatPreview
import com.vknofeelings.app.data.FeedPost
import com.vknofeelings.app.data.LocalDataStore
import com.vknofeelings.app.data.LocalMessage
import com.vknofeelings.app.data.LocalNotifier

@Composable
fun InteractiveFeedScreen(store: LocalDataStore) {
    var posts by remember { mutableStateOf(store.getPosts()) }
    var composerOpen by remember { mutableStateOf(false) }
    var draft by remember { mutableStateOf("") }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) { PageTitle("Лента", "Публикации сохраняются на устройстве") }
                FilledTonalIconButton(onClick = { composerOpen = true }) { Icon(Icons.Default.Add, "Создать запись") }
            }
            Surface(color = NFSurface, shape = RoundedCornerShape(14.dp)) {
                Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Storage, null, tint = NFViolet)
                    Spacer(Modifier.width(8.dp))
                    Text("Автономный режим: публикации не отправляются в VK.", color = NFMuted, fontSize = 11.sp)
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
                    }
                    Text(post.text, color = NFText, fontSize = 14.sp, lineHeight = 21.sp)
                    HorizontalDivider(color = NFLine)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        TextButton(onClick = { store.toggleLike(post.id); posts = store.getPosts() }) {
                            Icon(if (post.isLiked) Icons.Default.Favorite else Icons.Default.FavoriteBorder, null,
                                tint = if (post.isLiked) Color(0xFFFF6B86) else NFMuted)
                            Spacer(Modifier.width(5.dp)); Text(post.likes.toString())
                        }
                        TextButton(onClick = {}) { Icon(Icons.Default.ChatBubbleOutline, null); Spacer(Modifier.width(5.dp)); Text(post.comments.toString()) }
                        Spacer(Modifier.weight(1f))
                        IconButton(onClick = { store.toggleSaved(post.id); posts = store.getPosts() }) {
                            Icon(if (post.isSaved) Icons.Default.Bookmark else Icons.Default.BookmarkBorder, null,
                                tint = if (post.isSaved) NFViolet else NFMuted)
                        }
                    }
                }
            }
        }
    }
    if (composerOpen) AlertDialog(
        onDismissRequest = { composerOpen = false }, title = { Text("Новая публикация") },
        text = { OutlinedTextField(value = draft, onValueChange = { draft = it }, modifier = Modifier.fillMaxWidth(), placeholder = { Text("О чём хотите рассказать?") }, minLines = 3) },
        confirmButton = { Button(enabled = draft.isNotBlank(), onClick = { store.addPost(draft.trim()); posts = store.getPosts(); draft = ""; composerOpen = false }) { Text("Сохранить") } },
        dismissButton = { TextButton(onClick = { composerOpen = false }) { Text("Отмена") } }
    )
}

@Composable
fun InteractiveMessagesScreen(chats: List<ChatPreview>, onOpenChat: (ChatPreview) -> Unit, store: LocalDataStore) {
    var search by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 10.dp)) {
            PageTitle("Сообщения", "Локальная история переписок")
            Spacer(Modifier.height(10.dp))
            OutlinedTextField(value = search, onValueChange = { search = it }, modifier = Modifier.fillMaxWidth(),
                placeholder = { Text("Поиск по диалогам") }, leadingIcon = { Icon(Icons.Default.Search, null) },
                singleLine = true, shape = RoundedCornerShape(15.dp))
        }
        LazyColumn(contentPadding = PaddingValues(horizontal = 16.dp, vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
            val filtered = chats.filter { it.title.contains(search, true) || it.subtitle.contains(search, true) ||
                store.getMessages(it.id).any { m -> m.text.contains(search, true) } }
            items(filtered, key = { it.id }) { chat ->
                Surface(color = NFSurface, shape = RoundedCornerShape(17.dp), modifier = Modifier.fillMaxWidth().clickable { onOpenChat(chat) }) {
                    Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                        NFAvatar(chat.title.take(1), 46); Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f)) {
                            Text(chat.title, color = NFText, fontWeight = FontWeight.SemiBold)
                            Text(store.getMessages(chat.id).lastOrNull()?.text ?: chat.subtitle, color = NFMuted, fontSize = 12.sp, maxLines = 1)
                        }
                        Text(chat.time, color = NFMuted, fontSize = 10.sp)
                    }
                }
            }
            item { Text("Переписки локальные и доступны только на этом устройстве.", color = NFMuted, fontSize = 11.sp) }
        }
    }
}

@Composable
fun LocalChatScreen(chat: ChatPreview, store: LocalDataStore, preferences: AppPreferences, onBack: () -> Unit) {
    var messages by remember(chat.id) { mutableStateOf(store.getMessages(chat.id)) }
    var draft by remember { mutableStateOf("") }
    val context = LocalContext.current
    val notificationPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) LocalNotifier.showMessage(context, chat.title, "Локальное сообщение сохранено", preferences.quietNotifications, preferences.showMessagePreviews)
    }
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
                val sentText = draft.trim()
                store.addMessage(chat.id, sentText, true); messages = store.getMessages(chat.id); draft = ""
                if (Build.VERSION.SDK_INT >= 33 && context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                    notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
                } else {
                    LocalNotifier.showMessage(context, chat.title, sentText, preferences.quietNotifications, preferences.showMessagePreviews)
                }
            }) { Icon(Icons.Default.Send, "Сохранить сообщение") }
        }
    }
}

@Composable
fun MediaHubScreen(title: String, onOpen: (String) -> Unit, store: LocalDataStore? = null) {
    val context = LocalContext.current
    val db = store
    var selectedUri by remember { mutableStateOf<Uri?>(null) }
    var selectedMime by remember { mutableStateOf("") }
    var selectedName by remember { mutableStateOf("") }
    var files by remember { mutableStateOf(db?.getFiles().orEmpty()) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            try { context.contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch (_: Exception) { }
            val mime = context.contentResolver.getType(uri) ?: "application/octet-stream"
            val name = runCatching {
                context.contentResolver.query(uri, arrayOf(android.provider.OpenableColumns.DISPLAY_NAME), null, null, null)?.use {
                    if (it.moveToFirst()) it.getString(0) else uri.lastPathSegment ?: "Файл"
                } ?: "Файл"
            }.getOrDefault("Файл")
            db?.addFile(uri.toString(), name, mime)
            files = db?.getFiles().orEmpty()
            selectedUri = uri; selectedMime = mime; selectedName = name
        }
    }

    if (selectedUri != null) {
        Column(Modifier.fillMaxSize().padding(12.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconButton(onClick = { selectedUri = null }) { Icon(Icons.Default.ArrowBack, "Назад") }
                Text(selectedName, color = NFText, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f), maxLines = 1)
                IconButton(onClick = {
                    runCatching { context.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(selectedUri, selectedMime).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)) }
                }) { Icon(Icons.Default.OpenInNew, "Открыть отдельно") }
            }
            if (selectedMime.startsWith("image/")) {
                val bitmap = remember(selectedUri) {
                    runCatching { context.contentResolver.openInputStream(selectedUri!!)?.use { BitmapFactory.decodeStream(it)?.asImageBitmap() } }.getOrNull()
                }
                if (bitmap != null) {
                    var imageScale by remember(selectedUri) { mutableFloatStateOf(1f) }
                    var imageOffset by remember(selectedUri) { mutableStateOf(Offset.Zero) }
                    androidx.compose.foundation.Image(
                        bitmap, null,
                        modifier = Modifier.fillMaxSize()
                            .pointerInput(selectedUri) {
                                detectTransformGestures { _, pan, zoom, _ ->
                                    imageScale = (imageScale * zoom).coerceIn(1f, 5f)
                                    imageOffset += pan
                                }
                            }
                            .graphicsLayer {
                                scaleX = imageScale; scaleY = imageScale
                                translationX = imageOffset.x; translationY = imageOffset.y
                            },
                        contentScale = androidx.compose.ui.layout.ContentScale.Fit
                    )
                } else Text("Не удалось открыть изображение.", color = NFMuted)
            } else if (selectedMime.startsWith("video/")) {
                AndroidView(factory = { viewContext ->
                    VideoView(viewContext).apply {
                        val controls = MediaController(viewContext)
                        controls.setAnchorView(this)
                        setMediaController(controls)
                        setVideoURI(selectedUri)
                        setOnPreparedListener { player -> player.isLooping = false; start() }
                    }
                }, modifier = Modifier.fillMaxWidth().weight(1f))
            } else {
                Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(Icons.Default.InsertDriveFile, null, tint = NFViolet, modifier = Modifier.size(56.dp))
                    Text(selectedName, color = NFText)
                    Text("Предпросмотр для этого формата недоступен. Откройте файл внешним приложением.", color = NFMuted)
                }
            }
        }
        return
    }

    if (title.equals("поиск", true)) {
        var query by remember { mutableStateOf("") }
        Column(Modifier.fillMaxSize().padding(16.dp)) {
            PageTitle("Поиск", "По локальным публикациям и файлам")
            OutlinedTextField(value = query, onValueChange = { query = it }, modifier = Modifier.fillMaxWidth(),
                placeholder = { Text("Введите запрос") }, leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true)
            val posts = db?.getPosts().orEmpty().filter { it.text.contains(query, true) || it.author.contains(query, true) }
            val matchedFiles = files.filter { it.name.contains(query, true) }
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(posts, key = { "p${it.id}" }) { Text("Публикация · ${it.author}: ${it.text}", color = NFText, modifier = Modifier.padding(8.dp)) }
                items(matchedFiles, key = { "f${it.id}" }) { Text("Файл · ${it.name}", color = NFText, modifier = Modifier.padding(8.dp).clickable { selectedUri = Uri.parse(it.uri); selectedMime = it.mimeType; selectedName = it.name }) }
                if (query.isNotBlank() && posts.isEmpty() && matchedFiles.isEmpty()) item { Text("Ничего не найдено", color = NFMuted) }
            }
        }
        return
    }

    val isFilesPage = title.equals("загрузки", true) || title.equals("альбомы", true) || title.equals("видеотека", true) || title.equals("медиа", true) || title.equals("фотографии", true)
    val entries = when (title.lowercase()) {
        "сообщества" -> listOf("Мои сообщества" to "Список групп и подписок", "Рекомендации" to "Подборки сообществ", "Обсуждения" to "Темы и комментарии")
        "фотографии", "медиа", "альбомы", "загрузки" -> listOf("Загрузки" to "Импортированные файлы и медиа", "Выбрать файл" to "Добавить фото, видео или документ")
        "видео" -> listOf("Видеотека" to "Импортированные видео", "Выбрать файл" to "Добавить видео")
        "музыка" -> listOf("Моя музыка" to "Музыкальная библиотека", "Плейлисты" to "Ваши подборки")
        "закладки" -> listOf("Публикации" to "Сохранённые записи", "Медиа" to "Избранные файлы")
        else -> listOf("Люди" to "Локальный поиск", "Сообщества" to "Поиск групп", "Публикации" to "Поиск по записям")
    }
    Column(Modifier.fillMaxSize().padding(16.dp)) {
        PageTitle(title, "Локальная медиатека и файлы")
        if (isFilesPage && db != null) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Button(onClick = { picker.launch(arrayOf("image/*", "video/*", "application/pdf", "*/*")) }) {
                    Icon(Icons.Default.Add, null); Spacer(Modifier.width(6.dp)); Text("Добавить файл")
                }
                OutlinedButton(onClick = { files = db.getFiles() }) { Icon(Icons.Default.Refresh, null); Text("Обновить") }
            }
            Text("Сохраняется доступ к выбранному файлу; доступность зависит от исходного хранилища.", color = NFMuted, fontSize = 11.sp)
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(files, key = { it.id }) { file ->
                    Surface(color = NFSurface, shape = RoundedCornerShape(14.dp), modifier = Modifier.fillMaxWidth().clickable {
                        selectedUri = Uri.parse(file.uri); selectedMime = file.mimeType; selectedName = file.name
                    }) {
                        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                            Icon(if (file.mimeType.startsWith("image/")) Icons.Default.Image else if (file.mimeType.startsWith("video/")) Icons.Default.PlayCircle else Icons.Default.InsertDriveFile, null, tint = NFViolet)
                            Spacer(Modifier.width(10.dp)); Text(file.name, color = NFText, modifier = Modifier.weight(1f), maxLines = 1)
                            IconButton(onClick = { db.deleteFile(file.id); files = db.getFiles() }) { Icon(Icons.Default.DeleteOutline, "Убрать из списка") }
                        }
                    }
                }
                if (files.isEmpty()) item { Text("Пока нет загруженных файлов. Нажмите «Добавить файл».", color = NFMuted) }
            }
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                items(entries) { entry -> FeatureRow(Icons.Default.FolderOpen, entry.first, entry.second) {
                    if (entry.first == "Выбрать файл") picker.launch(arrayOf("image/*", "video/*", "*/*")) else onOpen(entry.first)
                } }
            }
        }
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
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        item {
            Surface(color = NFSurface, shape = RoundedCornerShape(22.dp)) {
                Column(
                    Modifier.fillMaxWidth().padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(9.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                        Text("ПРОФИЛЬ", color = NFViolet, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.2.sp)
                        Spacer(Modifier.weight(1f))
                        Surface(color = NFSurfaceElevated, shape = RoundedCornerShape(20.dp)) {
                            Text("ГОСТЬ", color = NFMuted, fontSize = 9.sp, modifier = Modifier.padding(horizontal = 9.dp, vertical = 5.dp))
                        }
                    }
                    NFAvatar(name.trim().firstOrNull()?.uppercase() ?: "Я", 76)
                    Text(name, color = NFText, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text(bio.ifBlank { "Добавь короткое описание о себе" }, color = NFMuted, fontSize = 12.sp)
                    FilledTonalButton(
                        onClick = { editOpen = true },
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(13.dp),
                        contentPadding = PaddingValues(vertical = 10.dp)
                    ) {
                        Icon(Icons.Default.Edit, null, modifier = Modifier.size(17.dp))
                        Spacer(Modifier.width(7.dp))
                        Text("Изменить профиль")
                    }
                }
            }
        }
        item { SectionLabel("АККАУНТ") }
        item {
            Surface(color = NFSurface, shape = RoundedCornerShape(16.dp)) {
                Column(Modifier.fillMaxWidth().padding(13.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.PersonOutline, null, tint = NFViolet, modifier = Modifier.size(19.dp))
                        Spacer(Modifier.width(10.dp))
                        Column(Modifier.weight(1f)) {
                            Text("Локальный профиль", color = NFText, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                            Text("Имя и описание на этом устройстве", color = NFMuted, fontSize = 11.sp)
                        }
                    }
                    HorizontalDivider(color = NFLine)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.CloudOff, null, tint = NFMuted, modifier = Modifier.size(19.dp))
                        Spacer(Modifier.width(10.dp))
                        Column(Modifier.weight(1f)) {
                            Text("VK не подключён", color = NFText, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                            Text("Это не данные аккаунта VK", color = NFMuted, fontSize = 11.sp)
                        }
                    }
                }
            }
        }
        item { SectionLabel("ПЕРСОНАЛИЗАЦИЯ") }
        item { FeatureRow(Icons.Default.Tune, "Настройки", "Оформление и поведение приложения") { } }
        item { FeatureRow(Icons.Default.FolderOpen, "Медиа", "Локальные файлы и загрузки") { } }
    }
    if (editOpen) AlertDialog(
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
                val safeName = name.trim().ifBlank { "Ягодка" }
                name = safeName
                bio = bio.trim()
                preferences.profileName = safeName
                preferences.profileBio = bio
                editOpen = false
            }) { Text("Сохранить") }
        },
        dismissButton = { TextButton(onClick = { editOpen = false }) { Text("Отмена") } }
    )
}
