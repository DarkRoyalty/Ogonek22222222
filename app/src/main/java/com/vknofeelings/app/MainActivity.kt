package com.vknofeelings.app

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.fragment.app.FragmentActivity
import dev.meloda.fast.presentation.YagodkaPrivacyGate
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Apps
import androidx.compose.material.icons.filled.ChatBubbleOutline
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import com.vknofeelings.app.data.FastMessengerSessionRestorer
import com.vknofeelings.app.ota.YagodkaOtaUpdater
import dev.meloda.fast.service.longpolling.LongPollingService
import dev.meloda.fast.data.UserConfig
import org.koin.androidx.compose.koinInject
import com.vknofeelings.app.ui.*

private data class YagodkaNavItem(
    val page: YagodkaPage,
    val icon: ImageVector
)

class MainActivity : FragmentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        YagodkaOtaUpdater.onAppStarted(this)
        setContent {
            YagodkaPrivacyGate {
                NoFeelingsTheme { YagodkaRoot() }
            }
        }
    }

}

@Composable
private fun YagodkaRoot() {
    val featureRegistry = remember { YagodkaFeatureCatalog.createRegistry() }
    var page by remember { mutableStateOf(YagodkaPage.HOME) }
    var authWebViewVisible by remember { mutableStateOf(false) }
    val history = remember { mutableStateListOf<YagodkaPage>() }
    var selectedPeerId by remember { mutableLongStateOf(0L) }
    var selectedPeerTitle by remember { mutableStateOf("Переписка") }
    val context = LocalContext.current
    val sessionRestorer = koinInject<FastMessengerSessionRestorer>()
    var authRevision by remember { mutableIntStateOf(0) }
    val hasLegacySession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }


    LaunchedEffect(sessionRestorer) {
        if (sessionRestorer.restore()) {
            authRevision++
            // Resume the original Fast Messenger Long Poll runtime after restoring
            // a previously persisted account; no new credential is created here.
            context.startService(Intent(context, LongPollingService::class.java))
        }
    }


    fun navigate(target: YagodkaPage) {
        if (target != page) {
            history.add(page)
            page = target
        }
    }

    fun goBack() {
        page = if (history.isNotEmpty()) history.removeAt(history.lastIndex) else YagodkaPage.HOME
    }

    val webPages = setOf(
        YagodkaPage.FEED, YagodkaPage.MESSAGES_WEB, YagodkaPage.COMMUNITIES, YagodkaPage.FRIENDS,
        YagodkaPage.PHOTOS, YagodkaPage.VIDEO, YagodkaPage.MUSIC,
        YagodkaPage.MEDIA, YagodkaPage.NOTIFICATIONS, YagodkaPage.SEARCH,
        YagodkaPage.WALL, YagodkaPage.BOOKMARKS, YagodkaPage.GIFTS, YagodkaPage.VK_SETTINGS,
        YagodkaPage.ANSWERS, YagodkaPage.FULL_PROFILE
    )
    BackHandler(enabled = page != YagodkaPage.HOME && page !in webPages && !(page == YagodkaPage.AUTH && authWebViewVisible)) { goBack() }

    val rootTabs = remember(page) {
        val secondTab = when (page) {
            YagodkaPage.FEED -> YagodkaNavItem(YagodkaPage.FEED, Icons.Default.Star)
            YagodkaPage.COMMUNITIES -> YagodkaNavItem(YagodkaPage.COMMUNITIES, Icons.Default.Apps)
            else -> YagodkaNavItem(YagodkaPage.SERVICES, Icons.Default.Apps)
        }
        listOf(
            YagodkaNavItem(YagodkaPage.HOME, Icons.Default.Home),
            secondTab,
            YagodkaNavItem(YagodkaPage.MESSAGES, Icons.Default.ChatBubbleOutline),
            YagodkaNavItem(YagodkaPage.PROFILE, Icons.Default.Person)
        ).filter { YagodkaFeatureCatalog.isRegistered(featureRegistry, it.page) }
    }

    val showBottomBar = page in setOf(
        YagodkaPage.HOME, YagodkaPage.SERVICES, YagodkaPage.MESSAGES,
        YagodkaPage.PROFILE, YagodkaPage.FEED, YagodkaPage.COMMUNITIES
    )

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                NavigationBar(
                    containerColor = androidx.compose.ui.graphics.Color(0xF20E0810),
                    contentColor = NFText,
                    tonalElevation = 0.dp
                ) {
                    rootTabs.forEach { item ->
                        NavigationBarItem(
                            selected = page == item.page,
                            onClick = { navigate(item.page) },
                            icon = { Icon(item.icon, contentDescription = item.page.title) },
                            label = { Text(item.page.title) },
                            colors = androidx.compose.material3.NavigationBarItemDefaults.colors(
                                selectedIconColor = NFText,
                                selectedTextColor = NFViolet,
                                indicatorColor = androidx.compose.ui.graphics.Color(0x553F173B),
                                unselectedIconColor = NFMuted,
                                unselectedTextColor = YagodkaVisual.Tertiary
                            )
                        )
                    }
                }
            }
        },
        containerColor = NFBackground
    ) { padding ->
        YagodkaScreenBackground(Modifier.padding(padding)) {
            androidx.compose.foundation.layout.Box(Modifier.fillMaxSize()) {
                when (page) {
                YagodkaPage.HOME -> YagodkaHomeScreen(
                    onOpen = { target -> navigate(target) },
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    hasLegacySession = hasLegacySession
                )
                YagodkaPage.FEED -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/feed", pageTitle = "Лента")
                YagodkaPage.MESSAGES_WEB -> VkWebLoginScreen(
                    onBack = ::goBack,
                    onSessionChanged = { authRevision++ },
                    initialUrl = if (selectedPeerId != 0L) "https://vk.com/im?sel=$selectedPeerId" else "https://vk.com/im",
                    pageTitle = "Сообщения VK"
                )
                YagodkaPage.MESSAGES -> YagodkaNativeMessagesScreen(
                    authRevision = authRevision,
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onOpenWebMessages = { navigate(YagodkaPage.MESSAGES_WEB) },
                    onOpenConversation = { peerId, title ->
                        selectedPeerId = peerId
                        selectedPeerTitle = title
                        navigate(YagodkaPage.CHAT)
                    }
                )
                YagodkaPage.CHAT -> if (selectedPeerId != 0L) {
                    YagodkaNativeChatScreen(
                        peerId = selectedPeerId,
                        title = selectedPeerTitle,
                        authRevision = authRevision,
                        onBack = ::goBack,
                        onOpenWebMessages = { navigate(YagodkaPage.MESSAGES_WEB) }
                    )
                } else {
                    YagodkaNativeMessagesScreen(
                        authRevision = authRevision,
                        onOpenWebMessages = { navigate(YagodkaPage.MESSAGES_WEB) },
                        onSignIn = { navigate(YagodkaPage.AUTH) },
                        onOpenConversation = { peerId, title ->
                            selectedPeerId = peerId
                            selectedPeerTitle = title
                        }
                    )
                }
                YagodkaPage.PROFILE -> YagodkaNativeProfileScreen(
                    authRevision = authRevision,
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onOpen = ::navigate
                )
                YagodkaPage.SERVICES -> YagodkaServicesScreen(onOpen = ::navigate)
                YagodkaPage.COMMUNITIES -> YagodkaNativeCommunitiesScreen(
                    authRevision = authRevision,
                    onBack = ::goBack,
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onOpenWebGroups = { navigate(YagodkaPage.COMMUNITIES_WEB) }
                )
                YagodkaPage.COMMUNITIES_WEB -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/groups", pageTitle = "Сообщества VK")
                YagodkaPage.VOICE -> YagodkaVoiceScreen(onBack = ::goBack)
                YagodkaPage.SETTINGS -> YagodkaSettingsScreen(onOpen = ::navigate)
                YagodkaPage.AUTH_DIAGNOSTICS -> YagodkaAuthDiagnosticsScreen(
                    onBack = ::goBack,
                    authRevision = authRevision
                )
                YagodkaPage.AUTH -> if (authWebViewVisible) {
                    VkWebLoginScreen(
                        onBack = { authWebViewVisible = false },
                        initialUrl = "https://vk.com/login",
                        pageTitle = "Вход в VK",
                        onSessionChanged = { authRevision++ }
                    )
                } else {
                    LoginScreen(onVkLogin = { authWebViewVisible = true })
                }
                YagodkaPage.FRIENDS -> YagodkaNativeFriendsScreen(
                    authRevision = authRevision,
                    onBack = ::goBack,
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onOpenWebFriends = { navigate(YagodkaPage.FRIENDS_WEB) }
                )
                YagodkaPage.FRIENDS_WEB -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/friends", pageTitle = "Друзья VK")
                YagodkaPage.PHOTOS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/albums", pageTitle = "Фотографии")
                YagodkaPage.VIDEO -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/video", pageTitle = "Видео")
                YagodkaPage.MUSIC -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/audio", pageTitle = "Музыка")
                YagodkaPage.MEDIA -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/clips", pageTitle = "Клипы")
                YagodkaPage.NOTIFICATIONS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/notifications", pageTitle = "Уведомления")
                YagodkaPage.SEARCH -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/search", pageTitle = "Поиск")
                YagodkaPage.WALL -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/id0?section=wall", pageTitle = "Стена")
                YagodkaPage.BOOKMARKS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/bookmarks", pageTitle = "Закладки")
                YagodkaPage.GIFTS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/gifts", pageTitle = "Подарки")
                YagodkaPage.ANSWERS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/feed?section=notifications", pageTitle = "Ответы")
                YagodkaPage.FULL_PROFILE -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/id0", pageTitle = "Полный профиль")
                YagodkaPage.VK_SETTINGS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/settings", pageTitle = "Настройки VK")
                    else -> YagodkaGenericScreen(page)
                }
            }
        }
    }
}
