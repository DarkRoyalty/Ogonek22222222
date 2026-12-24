package com.vknofeelings.app

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.padding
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
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import com.vknofeelings.app.data.FastMessengerSessionRestorer
import dev.meloda.fast.service.longpolling.LongPollingService
import org.koin.androidx.compose.koinInject
import com.vknofeelings.app.data.vk.VkAuthManager
import com.vknofeelings.app.ui.*

private data class YagodkaNavItem(
    val page: YagodkaPage,
    val icon: ImageVector
)

class MainActivity : ComponentActivity() {
    private var oauthCallback by mutableStateOf<Uri?>(null)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        oauthCallback = intent?.data
        setContent { NoFeelingsTheme { YagodkaRoot(oauthCallback, onOAuthCallbackHandled = { oauthCallback = null }) } }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        oauthCallback = intent.data
    }
}

@Composable
private fun YagodkaRoot(oauthCallback: Uri?, onOAuthCallbackHandled: () -> Unit) {
    var page by remember { mutableStateOf(YagodkaPage.HOME) }
    val history = remember { mutableStateListOf<YagodkaPage>() }
    var useWebLogin by remember { mutableStateOf(false) }
    var selectedPeerId by remember { mutableLongStateOf(0L) }
    var selectedPeerTitle by remember { mutableStateOf("Переписка") }
    val context = LocalContext.current
    val sessionRestorer = koinInject<FastMessengerSessionRestorer>()
    val authManager = remember(context) { VkAuthManager(context) }
    val sessionStore = authManager.sessionStore
    var authRevision by remember { mutableIntStateOf(0) }
    val hasApiSession = remember(authRevision) { !sessionStore.getAccessToken().isNullOrBlank() }

    // Do not inspect the WebView cookie jar. Web cookies remain owned by Android WebView.
    val hasWebSession = false

    LaunchedEffect(sessionRestorer) {
        if (sessionRestorer.restore()) {
            authRevision++
            // Resume the original Fast Messenger Long Poll runtime after restoring
            // a previously persisted account; no new credential is created here.
            context.startService(Intent(context, LongPollingService::class.java))
        }
    }

    LaunchedEffect(oauthCallback) {
        if (oauthCallback != null) page = YagodkaPage.AUTH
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
        YagodkaPage.AUTH, YagodkaPage.FEED, YagodkaPage.MESSAGES, YagodkaPage.MESSAGES_WEB, YagodkaPage.COMMUNITIES, YagodkaPage.FRIENDS,
        YagodkaPage.PHOTOS, YagodkaPage.VIDEO, YagodkaPage.MUSIC,
        YagodkaPage.MEDIA, YagodkaPage.NOTIFICATIONS, YagodkaPage.SEARCH,
        YagodkaPage.WALL, YagodkaPage.BOOKMARKS, YagodkaPage.GIFTS,
        YagodkaPage.ANSWERS, YagodkaPage.FULL_PROFILE
    )
    BackHandler(enabled = page != YagodkaPage.HOME && page !in webPages) { goBack() }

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
        )
    }

    val showBottomBar = page in setOf(
        YagodkaPage.HOME, YagodkaPage.SERVICES, YagodkaPage.MESSAGES,
        YagodkaPage.PROFILE, YagodkaPage.FEED, YagodkaPage.COMMUNITIES
    )

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                NavigationBar {
                    rootTabs.forEach { item ->
                        NavigationBarItem(
                            selected = page == item.page,
                            onClick = {
                                if (item.page == YagodkaPage.MESSAGES) selectedPeerId = 0L
                                navigate(item.page)
                            },
                            icon = { Icon(item.icon, contentDescription = item.page.title) },
                            label = { Text(item.page.title) }
                        )
                    }
                }
            }
        },
        containerColor = NFBackground
    ) { padding ->
        androidx.compose.foundation.layout.Box(Modifier.padding(padding)) {
            when (page) {
                YagodkaPage.HOME -> YagodkaHomeScreen(
                    onOpen = { target -> navigate(target) },
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    hasApiSession = hasApiSession,
                    hasWebSession = hasWebSession
                )
                YagodkaPage.FEED -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/feed", pageTitle = "Лента")
                YagodkaPage.MESSAGES_WEB -> VkWebLoginScreen(
                    onBack = ::goBack,
                    onSessionChanged = { authRevision++ },
                    initialUrl = if (selectedPeerId != 0L) "https://vk.com/im?sel=$selectedPeerId" else "https://vk.com/im",
                    pageTitle = "Сообщения VK"
                )
                YagodkaPage.MESSAGES -> VkWebLoginScreen(
                    onBack = ::goBack,
                    onSessionChanged = { authRevision++ },
                    initialUrl = if (selectedPeerId != 0L) "https://vk.com/im?sel=$selectedPeerId" else "https://vk.com/im",
                    pageTitle = "Сообщения",
                    embedded = true
                )
                YagodkaPage.CHAT -> if (selectedPeerId != 0L) {
                    YagodkaNativeChatScreen(
                        peerId = selectedPeerId,
                        title = selectedPeerTitle,
                        authRevision = authRevision,
                        onBack = ::goBack,
                        onOpenWebMessages = { navigate(YagodkaPage.MESSAGES) }
                    )
                } else {
                    YagodkaNativeMessagesScreen(
                        authRevision = authRevision,
                        onOpenWebMessages = { navigate(YagodkaPage.MESSAGES) },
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
                YagodkaPage.COMMUNITIES -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/groups", pageTitle = "Сообщества")
                YagodkaPage.VOICE -> YagodkaVoiceScreen(onBack = ::goBack)
                YagodkaPage.SETTINGS -> YagodkaSettingsScreen()
                YagodkaPage.API_STATUS -> YagodkaApiStatusScreen()
                YagodkaPage.AUTH -> if (useWebLogin) {
                    VkWebLoginScreen(
                        onBack = { useWebLogin = false },
                        initialUrl = "https://vk.com/login",
                        pageTitle = "Вход в VK",
                        onSessionChanged = { authRevision++ }
                    )
                } else {
                    VkIdLoginScreen(
                        callbackUri = oauthCallback,
                        onCallbackHandled = { onOAuthCallbackHandled(); authRevision++ },
                        onBack = ::goBack,
                        onUseWebLogin = { useWebLogin = true },
                        onAuthStateChanged = { authRevision++ }
                    )
                }
                YagodkaPage.FRIENDS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/friends", pageTitle = "Друзья")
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
                else -> YagodkaGenericScreen(page)
            }
        }
    }
}
