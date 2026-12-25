#!/usr/bin/env python3
"""Connect profile menu entries to real in-app YAGODKA destinations."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def remove_all(relative: str, old: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count < 1:
        raise RuntimeError(f"{relative}: expected at least one {label} anchor, found {count}")
    path.write_text(source.replace(old, ""), encoding="utf-8")


def remove_if_present(relative: str, old: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if old not in source:
        print(f"Skip {label}: already absent from generated source.")
        return
    path.write_text(source.replace(old, ""), encoding="utf-8")


# Profile navigation adapter: keep the feature module independent of app routes.
route = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
replace_once(
    route,
    """    onPhotoClicked: (url: String) -> Unit
) {""",
    """    onPhotoClicked: (url: String) -> Unit,
    onMessageClicked: () -> Unit,
    onOpenFriends: () -> Unit,
    onOpenPhotos: () -> Unit,
    onOpenMusic: () -> Unit,
    onOpenSubscriptions: () -> Unit,
    onOpenBirthdays: () -> Unit = {},
    onOpenTools: () -> Unit = {},
    onOpenPrivacy: () -> Unit = {}
) {""",
    "profile route callback parameters"
)
replace_once(
    route,
    """            onSettingsButtonClicked = onSettingsButtonClicked,
            onPhotoClicked = onPhotoClicked,
        )""",
    """            onSettingsButtonClicked = onSettingsButtonClicked,
            onPhotoClicked = onPhotoClicked,
            onMessageClicked = onMessageClicked,
            onOpenFriends = onOpenFriends,
            onOpenPhotos = onOpenPhotos,
            onOpenMusic = onOpenMusic,
            onOpenSubscriptions = onOpenSubscriptions,
            onOpenBirthdays = onOpenBirthdays,
            onOpenTools = onOpenTools,
            onOpenPrivacy = onOpenPrivacy
        )""",
    "profile route callback forwarding"
)
# The Media Hub already owns the live VK photo gallery and local Music Center.
media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
replace_once(
    media,
    """fun YagodkaMediaHubScreen(
    onPhotoClicked: (String) -> Unit,
    onNavigateToMessagesHistory: ((Long, String?) -> Unit)? = null,
) {""",
    """fun YagodkaMediaHubScreen(
    onPhotoClicked: (String) -> Unit,
    onNavigateToMessagesHistory: ((Long, String?) -> Unit)? = null,
    initialTab: Int = 0,
) {""",
    "Media Hub initial tab"
)
replace_once(
    media,
    "var selectedTab by remember { mutableIntStateOf(0) }",
    "var selectedTab by remember { mutableIntStateOf(if (initialTab in setOf(0, 2, 3)) initialTab else 0) }",
    "Media Hub selected tab state"
)
replace_once(
    media,
    """            listOf("Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос").forEachIndexed { index, title ->
                Tab(selected = selectedTab == index, onClick = { selectedTab = index }, text = { Text(title) })
            }""",
    """            listOf("Фото", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос").forEachIndexed { index, title ->
                val destinationTab = listOf(0, 2, 3, 4, 5, 6, 7)[index]
                Tab(selected = selectedTab == destinationTab, onClick = { selectedTab = destinationTab }, text = { Text(title) })
            }""",
    "Media Hub tabs without VK Video"
)
replace_once(
    media,
    "ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp)",
    "ScrollableTabRow(selectedTabIndex = listOf(0, 2, 3).indexOf(selectedTab).coerceAtLeast(0), edgePadding = 12.dp)",
    "Media Hub selected tab index mapping"
)

# Do not fetch, count, or expose the VK Video catalog. Ordinary video attachments in chats are separate.
replace_once(
    media,
    '                        Text("Видео · ${videos.size}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.secondary)\n',
    "",
    "remove VK Video count"
)
replace_once(
    media,
    '            videoError = "Не удалось определить аккаунт VK."\n',
    "",
    "remove VK Video account error"
)
replace_once(
    media,
    '        videos = emptyList()\n',
    "",
    "remove VK Video reset"
)
replace_once(
    media,
    '        videoOffset = 0\n',
    "",
    "remove VK Video offset reset"
)
replace_once(
    media,
    '        videoTotal = 0\n',
    "",
    "remove VK Video total reset"
)
remove_all(
    media,
    '        videoError = null\n',
    "remove VK Video error reset"
)
replace_once(
    media,
    '''        val videoResult = runCatching {
            val payload = service.getMyVideos(
                mapOf("owner_id" to accountId.toString(), "count" to "40", "offset" to "0")
            ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            videoTotal = (payload["count"] as? Number)?.toInt() ?: 0
            parseMediaEntries(payload, accountId, true)
        }
''',
    "",
    "remove VK Video API request"
)
replace_once(
    media,
    '        videos = videoResult.getOrDefault(emptyList()).distinctBy { it.key }\n',
    "",
    "remove VK Video result assignment"
)
replace_once(
    media,
    '        videoOffset = videos.size\n',
    "",
    "remove VK Video offset assignment"
)
replace_once(
    media,
    '        videoError = videoResult.exceptionOrNull()?.message\n',
    "",
    "remove VK Video error assignment"
)
replace_once(
    media,
    '                                    onClick = { if (selectedTab == 0) loadMorePhotos() else loadMoreVideos() },\n',
    '                                    onClick = { loadMorePhotos() },\n',
    "remove VK Video pagination action"
)
remove_if_present(
    media,
    '''    fun loadMoreVideos() {
        if (accountId == null || videoLoadingMore || videoOffset >= videoTotal) return
        scope.launch {
            videoLoadingMore = true
            videoError = null
            runCatching {
                val page = service.getMyVideos(mapOf("owner_id" to accountId.toString(), "count" to "40", "offset" to videoOffset.toString()))
                    .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                videoTotal = (page["count"] as? Number)?.toInt() ?: videoTotal
                val next = parseMediaEntries(page, accountId, true)
                videos = (videos + next).distinctBy { it.key }
                videoOffset += (page["items"] as? List<*>)?.size ?: next.size
            }.onFailure { videoError = it.message ?: "Не удалось загрузить видео." }
            videoLoadingMore = false
        }
    }
''',
    "remove VK Video pagination"
)

# Discovery's Communities tab is the real subscriptions destination.
discovery = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
replace_once(
    discovery,
    "fun YagodkaDiscoveryScreen() {",
    "fun YagodkaDiscoveryScreen(initialTab: Int = 0) {",
    "Discovery initial tab"
)
replace_once(
    discovery,
    "var tab by remember { mutableIntStateOf(0) }",
    "var tab by remember { mutableIntStateOf(initialTab.coerceIn(0, 3)) }",
    "Discovery selected tab state"
)
replace_once(
    discovery,
    "LaunchedEffect(service) { load(0) }",
    "LaunchedEffect(service, initialTab) { load(initialTab.coerceIn(0, 3)) }",
    "Discovery initial data load"
)

# App-level destinations and profile callbacks.
main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
replace_once(
    main,
    "    onNavigateToCreateChat: () -> Unit = {}\n",
    "    onNavigateToCreateChat: () -> Unit = {},\n    onOpenProfile: (Long) -> Unit = {}\n",
    "MainScreen root profile callback parameter"
)
replace_once(
    main,
    """                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(
                                onClose = { navController.popBackStack() },
                                onNavigateToMessagesHistory = onNavigateToMessagesHistory
                            )
                        }
                        composable<YagodkaDiscoveryHub> {""",
    """                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(onClose = { navController.popBackStack() })
                        }
                        composable("yagodka_profile_photos") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 0)
                        }
                        composable("yagodka_profile_music") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 2)
                        }
                        composable("yagodka_profile_subscriptions") {
                            YagodkaDiscoveryScreen(initialTab = 1)
                        }
                        composable("yagodka_profile_birthdays") {
                            YagodkaBirthdaysScreen(
                                onOpenProfile = onOpenProfile,
                                onBack = { navController.popBackStack() }
                            )
                        }
                        composable<YagodkaDiscoveryHub> {""",
    "profile section destinations"
)
replace_once(
    main,
    """                            profileScreen(
                                activity = activity,
                                onSettingsButtonClicked = onSettingsButtonClicked,
                                onPhotoClicked = onPhotoClicked
                            )""",
    """                            profileScreen(
                                activity = activity,
                                onSettingsButtonClicked = onSettingsButtonClicked,
                                onPhotoClicked = onPhotoClicked,
                                onMessageClicked = { currentUserId?.let(onMessageClicked) },
                                onOpenFriends = {
                                    selectedItemIndex = friendsIndex
                                    navController.navigate(Friends) { launchSingleTop = true }
                                },
                                onOpenPhotos = {
                                    navController.navigate("yagodka_profile_photos") { launchSingleTop = true }
                                },
                                onOpenMusic = {
                                    navController.navigate("yagodka_profile_music") { launchSingleTop = true }
                                },
                                onOpenSubscriptions = {
                                    navController.navigate("yagodka_profile_subscriptions") { launchSingleTop = true }
                                },
                                onOpenBirthdays = {
                                    navController.navigate("yagodka_profile_birthdays") { launchSingleTop = true }
                                },
                                onOpenTools = { navController.navigate(YagodkaSystems) { launchSingleTop = true } },
                                onOpenPrivacy = { navController.navigate(YagodkaSystems) { launchSingleTop = true } }
                            )""",
    "profile menu navigation wiring"
)

print("YAGODKA profile menu is connected to internal Friends, Photos, Music and Subscriptions destinations.")

# Real birthdays destination backed by the existing FriendsUseCase and cached VK friend data.
birthdays_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaBirthdaysScreen.kt"
birthdays_path.write_text(r'''package dev.meloda.fast.presentation

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import dev.meloda.fast.data.State
import dev.meloda.fast.domain.FriendsUseCase
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.collect
import org.koin.compose.koinInject
import java.util.Calendar
import java.util.concurrent.TimeUnit

private data class YagodkaBirthdayEntry(val user: VkUser, val daysUntil: Long)

private fun daysUntilBirthday(value: String?, now: Calendar): Long? {
    if (value.isNullOrBlank()) return null
    val parts = value.split(".")
    if (parts.size !in 2..3) return null
    val day = parts[0].toIntOrNull() ?: return null
    val month = parts[1].toIntOrNull() ?: return null
    if (month !in 1..12 || day !in 1..31) return null
    val today = (now.clone() as Calendar).apply {
        set(Calendar.HOUR_OF_DAY, 0)
        set(Calendar.MINUTE, 0)
        set(Calendar.SECOND, 0)
        set(Calendar.MILLISECOND, 0)
    }
    val next = (today.clone() as Calendar).apply {
        set(Calendar.DAY_OF_MONTH, 1)
        set(Calendar.MONTH, month - 1)
        set(Calendar.DAY_OF_MONTH, day)
    }
    if (next.before(today)) next.add(Calendar.YEAR, 1)
    return TimeUnit.MILLISECONDS.toDays(next.timeInMillis - today.timeInMillis)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun YagodkaBirthdaysScreen(
    onOpenProfile: (Long) -> Unit,
    onBack: () -> Unit
) {
    val friendsUseCase: FriendsUseCase = koinInject()
    var entries by remember { mutableStateOf<List<YagodkaBirthdayEntry>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }
    var failed by remember { mutableStateOf(false) }

    LaunchedEffect(friendsUseCase) {
        friendsUseCase.getFriends(order = "hints", count = 5000, offset = 0).collect { state ->
            when (state) {
                is State.Success -> {
                    val today = Calendar.getInstance()
                    entries = state.data.mapNotNull { user ->
                        val days = daysUntilBirthday(user.birthday, today) ?: return@mapNotNull null
                        YagodkaBirthdayEntry(user, days)
                    }.sortedWith(compareBy<YagodkaBirthdayEntry> { it.daysUntil }.thenBy { it.user.fullName })
                    loading = false
                    failed = false
                }
                is State.Error -> { loading = false; failed = true }
                State.Loading -> { loading = true; failed = false }
                State.Idle -> Unit
            }
        }
    }

    Scaffold(
        containerColor = Color(0xFF0E0810),
        topBar = {
            TopAppBar(
                title = { Text("Дни рождения", color = Color(0xFFF9F2FC)) },
                navigationIcon = {
                    TextButton(onClick = onBack) { Text("‹", color = Color(0xFFFF8CDC), fontSize = 25.sp) }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color(0xFF0E0810))
            )
        }
    ) { padding ->
        when {
            loading -> Box(Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Color(0xFFFF8CDC))
            }
            failed -> Box(Modifier.fillMaxSize().padding(24.dp), contentAlignment = Alignment.Center) {
                Text("Не удалось загрузить друзей. Проверьте подключение и повторите попытку.", color = Color(0xFFF9F2FC))
            }
            else -> LazyColumn(
                modifier = Modifier.fillMaxSize().padding(padding),
                contentPadding = PaddingValues(12.dp),
                verticalArrangement = Arrangement.spacedBy(7.dp)
            ) {
                items(entries, key = { it.user.id }) { entry ->
                    Surface(
                        modifier = Modifier.fillMaxWidth().clickable { onOpenProfile(entry.user.id) },
                        shape = RoundedCornerShape(14.dp),
                        color = Color(0xFF1A1020)
                    ) {
                        Row(
                            Modifier.fillMaxWidth().padding(12.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            AsyncImage(
                                model = entry.user.photo100,
                                contentDescription = null,
                                modifier = Modifier.size(48.dp).clip(CircleShape)
                            )
                            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                Text(entry.user.fullName, color = Color(0xFFF9F2FC), fontWeight = FontWeight.SemiBold)
                                Text(
                                    if (entry.daysUntil == 0L) "Сегодня" else "Через ${entry.daysUntil} дн.",
                                    color = Color(0xFFBDAFC5), fontSize = 12.sp
                                )
                            }
                        }
                    }
                }
                if (entries.isEmpty()) item {
                    Text("У друзей нет доступных дат рождения.", color = Color(0xFFBDAFC5), modifier = Modifier.padding(16.dp))
                }
            }
        }
    }
}
''', encoding="utf-8")
print("YAGODKA real birthdays screen generated from FriendsUseCase.")
