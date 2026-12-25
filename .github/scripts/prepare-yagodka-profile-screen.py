#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile.write_text(r'''package dev.meloda.fast.profile.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.TextButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import com.slack.eithernet.successOrElse
import dev.meloda.fast.network.service.newsfeed.NewsfeedService
import dev.meloda.fast.profile.model.ProfileScreenState
import kotlinx.coroutines.launch
import org.koin.compose.koinInject
import dev.meloda.fast.ui.components.YagodkaPanel

private val Pink = Color(0xFFFF4DB8)
private val Purple = Color(0xFFB03AE0)
private val Violet = Color(0xFF7A2BD9)
private val MainText = Color(0xFFF9F2FC)
private val MutedText = Color(0xFFBDAFC5)

@Composable
fun ProfileRoute(
    screenState: ProfileScreenState,
    onSettingsButtonClicked: () -> Unit,
    onPhotoClicked: (url: String) -> Unit,
    onMessageClicked: () -> Unit = {},
    onOpenFriends: () -> Unit = {},
    onOpenPhotos: () -> Unit = {},
    onOpenMusic: () -> Unit = {},
    onOpenSubscriptions: () -> Unit = {},
    onOpenBirthdays: () -> Unit = {},
    onOpenTools: () -> Unit = {},
    onOpenPrivacy: () -> Unit = {}
) {
    ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools, onOpenPrivacy)
}

@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {},
    onMessageClicked: () -> Unit = {},
    onOpenFriends: () -> Unit = {},
    onOpenPhotos: () -> Unit = {},
    onOpenMusic: () -> Unit = {},
    onOpenSubscriptions: () -> Unit = {},
    onOpenBirthdays: () -> Unit = {},
    onOpenTools: () -> Unit = {},
    onOpenPrivacy: () -> Unit = {}
) {
    val newsfeedService = koinInject<NewsfeedService>()
    val coroutineScope = rememberCoroutineScope()
    var showAppInfo by remember { mutableStateOf(false) }
    var showDetails by remember { mutableStateOf(false) }
    var requestSent by remember(screenState.userId, screenState.friendStatus) {
        mutableStateOf(screenState.friendStatus == 1)
    }
    var requestLoading by remember { mutableStateOf(false) }
    var requestError by remember { mutableStateOf<String?>(null) }

    Scaffold(containerColor = Color(0xFF0E0810)) { padding ->
        if (showAppInfo) {
            AlertDialog(
                onDismissRequest = { showAppInfo = false },
                title = { Text("Информация о приложении", color = MainText) },
                text = {
                    Text(
                        "YAGODKA NEXT\nСодержимое этого раздела добавим позже.",
                        color = MutedText
                    )
                },
                confirmButton = {
                    TextButton(onClick = { showAppInfo = false }) {
                        Text("Закрыть", color = Pink)
                    }
                },
                containerColor = Color(0xFF1A101E),
                titleContentColor = MainText,
                textContentColor = MutedText
            )
        }
        LazyColumn(
            modifier = Modifier.fillMaxSize().statusBarsPadding(),
            contentPadding = PaddingValues(bottom = padding.calculateBottomPadding() + 22.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item { ProfileCover(screenState, { showAppInfo = true }, onPhotoClicked) }

            item {
                YagodkaPanel(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp).clickable(onClick = onOpenPrivacy),
                    contentPadding = PaddingValues(horizontal = 16.dp, vertical = 14.dp),
                    shape = RoundedCornerShape(16.dp)
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Приватность и безопасность", color = MainText, fontWeight = FontWeight.SemiBold)
                        Spacer(Modifier.weight(1f))
                        Text("›", color = Pink, fontSize = 20.sp)
                    }
                }
            }

            item {
                Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Surface(
                        modifier = Modifier.weight(1f).height(48.dp).clickable(onClick = onMessageClicked),
                        shape = RoundedCornerShape(15.dp),
                        color = Color.Transparent
                    ) {
                        Box(Modifier.background(Brush.horizontalGradient(listOf(Pink, Purple, Violet))), contentAlignment = Alignment.Center) {
                            Text("Сообщение", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 15.sp)
                        }
                    }
                    if (!screenState.isOwnProfile && screenState.userId != null && screenState.isFriend != null) {
                        val alreadyFriend = screenState.isFriend == true
                        Surface(
                            modifier = Modifier.weight(1f).height(48.dp).clickable(
                                enabled = !alreadyFriend && !requestSent && !requestLoading
                            ) {
                                if (!alreadyFriend && !requestSent && !requestLoading) {
                                    requestLoading = true
                                    requestError = null
                                    coroutineScope.launch {
                                        runCatching {
                                            newsfeedService.addFriend(
                                                mapOf("user_id" to screenState.userId.toString())
                                            ).successOrElse { throw IllegalStateException(it.toString()) }
                                                .requireResponse()
                                        }.onSuccess {
                                            requestSent = true
                                        }.onFailure {
                                            requestError = it.message ?: "Не удалось отправить заявку."
                                        }
                                        requestLoading = false
                                    }
                                }
                            },
                            shape = RoundedCornerShape(15.dp),
                            color = Color(0xFF211727),
                            border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x55FF8CDC))
                        ) {
                            Box(contentAlignment = Alignment.Center) {
                                Text(
                                    when {
                                        alreadyFriend -> "У Вас в друзьях"
                                        requestLoading -> "Отправляем…"
                                        requestSent -> "Заявка отправлена"
                                        screenState.friendStatus == 2 -> "Принять заявку"
                                        else -> "Добавить в друзья"
                                    },
                                    color = MainText,
                                    fontWeight = FontWeight.SemiBold,
                                    fontSize = 12.sp
                                )
                            }
                        }
                    }
                }
            }

            requestError?.let { message ->
                item {
                    Text(
                        message,
                        color = Color(0xFFFF8B9B),
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 18.dp)
                    )
                }
            }

            if (screenState.friendsCount != null || screenState.mutualFriendsCount != null || screenState.followersCount != null || screenState.friendAvatars.isNotEmpty()) {
                item {
                    YagodkaPanel(Modifier.fillMaxWidth().padding(horizontal = 16.dp), contentPadding = PaddingValues(16.dp), shape = RoundedCornerShape(20.dp)) {
                        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            if (screenState.friendsCount != null || screenState.mutualFriendsCount != null || screenState.friendAvatars.isNotEmpty()) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Column(Modifier.weight(1f)) {
                                        Text(buildString {
                                            screenState.friendsCount?.let { append(it).append(" друзей") }
                                            if (screenState.friendsCount != null && screenState.mutualFriendsCount != null) append(" · ")
                                            screenState.mutualFriendsCount?.let { append(it).append(" общих") }
                                        }, color = MainText, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                                        Text("Друзья", color = MutedText, fontSize = 12.sp)
                                    }
                                    Row(horizontalArrangement = Arrangement.spacedBy((-8).dp)) {
                                        screenState.friendAvatars.take(5).forEach { url ->
                                            AsyncImage(url, "Аватар друга", Modifier.size(30.dp).clip(CircleShape), contentScale = ContentScale.Crop)
                                        }
                                    }
                                }
                            }
                            screenState.followersCount?.let { ProfileInfoLine("Подписчики", it.toString()) }
                        }
                    }
                }
            }

            if (!screenState.city.isNullOrBlank() || !screenState.workplace.isNullOrBlank()) {
                item {
                    YagodkaPanel(Modifier.fillMaxWidth().padding(horizontal = 16.dp), contentPadding = PaddingValues(horizontal = 16.dp, vertical = 7.dp), shape = RoundedCornerShape(20.dp)) {
                        Column {
                            screenState.city?.takeIf { it.isNotBlank() }?.let { ProfileInfoLine("Город", it) }
                            screenState.workplace?.takeIf { it.isNotBlank() }?.let { ProfileInfoLine("Место работы", it) }
                        }
                    }
                }
            }

            screenState.statusText?.takeIf { it.isNotBlank() }?.let { status ->
                item {
                    YagodkaPanel(Modifier.fillMaxWidth().padding(horizontal = 16.dp), contentPadding = PaddingValues(16.dp), shape = RoundedCornerShape(20.dp)) {
                        Text(status, color = MainText, fontSize = 14.sp)
                    }
                }
            }

            item {
                YagodkaPanel(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp).clickable { showDetails = !showDetails },
                    contentPadding = PaddingValues(16.dp), shape = RoundedCornerShape(18.dp)
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text("Подробная информация", color = MainText, fontWeight = FontWeight.SemiBold)
                            Spacer(Modifier.weight(1f))
                            Text(if (showDetails) "⌃" else "⌄", color = MutedText, fontSize = 20.sp)
                        }
                        if (showDetails) {
                            var hasDetails = false
                            screenState.birthday?.takeIf { it.isNotBlank() }?.let {
                                ProfileInfoLine("День рождения", it)
                                hasDetails = true
                            }
                            screenState.city?.takeIf { it.isNotBlank() }?.let {
                                ProfileInfoLine("Город", it)
                                hasDetails = true
                            }
                            screenState.workplace?.takeIf { it.isNotBlank() }?.let {
                                ProfileInfoLine("Место работы", it)
                                hasDetails = true
                            }
                            screenState.followersCount?.let {
                                ProfileInfoLine("Подписчики", it.toString())
                                hasDetails = true
                            }
                            screenState.userId?.let {
                                ProfileInfoLine("VK ID", it.toString())
                                hasDetails = true
                            }
                            if (!hasDetails) {
                                Text("Дополнительные сведения пока недоступны.", color = MutedText, fontSize = 13.sp)
                            }
                        }
                    }
                }
            }

            if (screenState.photos.isNotEmpty()) {
                item {
                    Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text("ФОТОГРАФИИ " + screenState.photos.size, color = MainText, fontWeight = FontWeight.Bold, fontSize = 13.sp, letterSpacing = 1.sp)
                            Spacer(Modifier.weight(1f))
                            Text("Все фото  ›", color = Pink, fontSize = 12.sp, modifier = Modifier.clickable(onClick = onOpenPhotos))
                        }
                        screenState.photos.take(6).chunked(3).forEach { photoRow ->
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                photoRow.forEach { url ->
                                    AsyncImage(url, "Фотография профиля", Modifier.weight(1f).height(112.dp).clip(RoundedCornerShape(12.dp)).clickable { onPhotoClicked(url) }, contentScale = ContentScale.Crop)
                                }
                                repeat(3 - photoRow.size) { Spacer(Modifier.weight(1f).height(112.dp)) }
                            }
                        }
                    }
                }
            }

            if (screenState.isLoading && screenState.fullName == null) {
                item { Box(Modifier.fillMaxWidth().padding(24.dp), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = Pink) } }
            }
        }
    }
}

@Composable
private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit) {
    Box(
        Modifier.fillMaxWidth().height(236.dp)
            .background(Brush.linearGradient(listOf(Color(0xFF24112C), Color(0xFF100A17), Color(0xFF32142F))))
    ) {
        state.coverUrl?.takeIf { it.isNotBlank() }?.let { cover ->
            AsyncImage(cover, "Обложка профиля", Modifier.fillMaxSize().clickable { onPhotoClicked(cover) }, contentScale = ContentScale.Crop)
        }
        Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0x220E0810), Color(0x330E0810), Color(0xF20E0810)))))
        Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp).padding(top = 22.dp, bottom = 14.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("Моя страница", color = Color.White, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
            Spacer(Modifier.weight(1f))
            Surface(Modifier.size(40.dp).clickable(onClick = onMenu), shape = CircleShape, color = Color(0x667A647F)) {
                Box(contentAlignment = Alignment.Center) { Text("⋯", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold) }
            }
        }
        Row(Modifier.align(Alignment.BottomStart).fillMaxWidth().padding(horizontal = 20.dp, vertical = 16.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(13.dp)) {
            state.avatarUrl?.takeIf { it.isNotBlank() }?.let { avatar ->
                AsyncImage(avatar, "Аватар профиля", Modifier.size(66.dp).clip(CircleShape).clickable { onPhotoClicked(avatar) }, contentScale = ContentScale.Crop)
            }
            Column(verticalArrangement = Arrangement.spacedBy(5.dp), modifier = Modifier.weight(1f)) {
                state.fullName?.takeIf { it.isNotBlank() }?.let {
                    Text(it, color = Color.White, fontSize = 22.sp, fontWeight = FontWeight.Bold, maxLines = 2, overflow = TextOverflow.Ellipsis)
                }
                state.online?.let { online ->
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        Box(Modifier.size(7.dp).clip(CircleShape).background(if (online) Color(0xFF48D597) else MutedText))
                        Text(if (online) "в сети" else "не в сети", color = Color(0xFFE5DCE9), fontSize = 12.sp)
                    }
                }
            }
        }
    }
}

@Composable
private fun ProfileInfoLine(label: String, value: String) {
    Row(Modifier.fillMaxWidth().padding(vertical = 9.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(label, color = MutedText, fontSize = 13.sp, modifier = Modifier.weight(0.85f))
        Text(value, color = MainText, fontSize = 14.sp, fontWeight = FontWeight.Medium, textAlign = TextAlign.End, modifier = Modifier.weight(1.15f))
    }
}
''', encoding="utf-8")
print("Generated VK-structured YAGODKA NEXT profile.")
