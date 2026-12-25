package com.vknofeelings.app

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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.graphics.vector.ImageVector
import com.vknofeelings.app.data.NativeAccountSessionManager
import com.vknofeelings.app.diagnostics.YagodkaDiagnostics
import dev.meloda.fast.data.UserConfig
import org.koin.compose.koinInject
import com.vknofeelings.app.ui.*

private data class YagodkaNavItem(
    val page: YagodkaPage,
    val icon: ImageVector
)

class MainActivity : ComponentActivity() {
    var oauthCallback by mutableStateOf<Uri?>(null)
        private set

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        YagodkaDiagnostics.initialize(applicationContext)
        YagodkaDiagnostics.record("LIFECYCLE", "MainActivity onCreate; savedState=${savedInstanceState != null}")
        oauthCallback = intent?.data
        setContent { NoFeelingsTheme { YagodkaRoot() } }
    }

    override fun onNewIntent(intent: android.content.Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        YagodkaDiagnostics.recordUrl("OAUTH", "Incoming app link", intent.data?.toString())
        oauthCallback = intent.data
    }

    fun clearOAuthCallback() {
        oauthCallback = null
    }
}

@Composable
private fun YagodkaRoot() {
    val activity = LocalContext.current as MainActivity
    var page by remember { mutableStateOf(YagodkaPage.HOME) }
    val history = remember { mutableStateListOf<YagodkaPage>() }
    var selectedPeerId by remember { mutableLongStateOf(0L) }
    var selectedUserId by remember { mutableLongStateOf(0L) }
    var selectedPeerTitle by remember { mutableStateOf("Переписка") }
    var useWebLogin by remember { mutableStateOf(false) }
    var showCommunitiesWeb by remember { mutableStateOf(false) }
    val sessionManager = koinInject<NativeAccountSessionManager>()
    var authRevision by remember { mutableIntStateOf(0) }
    val hasLegacySession = remember(authRevision) { UserConfig.accessToken.isNotBlank() }


    LaunchedEffect(sessionManager) {
        if (sessionManager.restoreActive()) authRevision++
    }

    LaunchedEffect(activity.oauthCallback) {
        if (activity.oauthCallback != null) {
            page = YagodkaPage.AUTH
            useWebLogin = false
        }
    }

    fun navigate(target: YagodkaPage) {
        YagodkaDiagnostics.record("NAV", "Navigate ${page.name} -> ${target.name}")
        if (target != page) {
            history.add(page)
            page = target
            if (target == YagodkaPage.AUTH) useWebLogin = false
            if (target == YagodkaPage.COMMUNITIES) showCommunitiesWeb = false
        }
    }

    fun goBack() {
        page = if (history.isNotEmpty()) history.removeAt(history.lastIndex) else YagodkaPage.HOME
    }

    val webPages = setOf(
        YagodkaPage.AUTH, YagodkaPage.FEED, YagodkaPage.MESSAGES, YagodkaPage.MESSAGES_WEB, YagodkaPage.CHAT,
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
                            onClick = { navigate(item.page) },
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
                    hasLegacySession = hasLegacySession
                )
                YagodkaPage.FEED -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/feed", pageTitle = "Лента")
                YagodkaPage.MESSAGES_WEB -> VkWebLoginScreen(
                    onBack = ::goBack,
                    onSessionChanged = { authRevision++ },
                    initialUrl = if (selectedPeerId != 0L) "https://vk.com/im?sel=$selectedPeerId" else "https://vk.com/im",
                    pageTitle = "Сообщения VK"
                )
                YagodkaPage.MESSAGES -> if (hasLegacySession) {
                    YagodkaNativeMessagesScreen(
                        authRevision = authRevision,
                        onOpenWebMessages = { navigate(YagodkaPage.MESSAGES_WEB) },
                        onSignIn = { navigate(YagodkaPage.AUTH) },
                        onOpenConversation = { peerId, title ->
                            selectedPeerId = peerId
                            selectedPeerTitle = title
                            navigate(YagodkaPage.CHAT)
                        }
                    )
                } else {
                    // The official VK website is the working fallback when no native API session exists.
                    // It stays inside the Messages tab and never promotes WebView cookies to API tokens.
                    VkWebLoginScreen(
                        onBack = ::goBack,
                        onSessionChanged = { authRevision++ },
                        initialUrl = "https://vk.com/im",
                        pageTitle = "Сообщения VK"
                    )
                }
                YagodkaPage.CHAT -> if (hasLegacySession && selectedPeerId != 0L) {
                    YagodkaNativeChatScreen(
                        peerId = selectedPeerId,
                        title = selectedPeerTitle,
                        authRevision = authRevision,
                        onBack = ::goBack,
                        onOpenWebMessages = { navigate(YagodkaPage.MESSAGES_WEB) }
                    )
                } else if (selectedPeerId != 0L) {
                    VkWebLoginScreen(
                        onBack = ::goBack,
                        onSessionChanged = { authRevision++ },
                        initialUrl = "https://vk.com/im?sel=$selectedPeerId",
                        pageTitle = selectedPeerTitle
                    )
                } else {
                    VkWebLoginScreen(
                        onBack = ::goBack,
                        onSessionChanged = { authRevision++ },
                        initialUrl = "https://vk.com/im",
                        pageTitle = "Сообщения VK"
                    )
                }
                YagodkaPage.PROFILE -> YagodkaNativeProfileScreen(
                    authRevision = authRevision,
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onOpen = ::navigate,
                    onSessionChanged = { authRevision++ }
                )
                YagodkaPage.SUBSCRIPTIONS -> YagodkaNativeSubscriptionsScreen(
                    authRevision = authRevision,
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onBack = ::goBack,
                    onOpenUser = { userId -> selectedUserId = userId; navigate(YagodkaPage.USER_PROFILE) }
                )
                YagodkaPage.SERVICES -> YagodkaServicesScreen(onOpen = ::navigate)
                YagodkaPage.COMMUNITIES -> if (showCommunitiesWeb) {
                    VkWebLoginScreen(
                        onBack = { showCommunitiesWeb = false },
                        onSessionChanged = { authRevision++ },
                        initialUrl = "https://vk.com/groups",
                        pageTitle = "Сообщества VK"
                    )
                } else {
                    YagodkaNativeCommunitiesScreen(
                        authRevision = authRevision,
                        onSignIn = { navigate(YagodkaPage.AUTH) },
                        onOpenWeb = { showCommunitiesWeb = true }
                    )
                }
                YagodkaPage.VOICE -> YagodkaVoiceScreen(onBack = ::goBack)
                YagodkaPage.SETTINGS -> YagodkaSettingsScreen()
                YagodkaPage.DIAGNOSTICS -> YagodkaDiagnosticsScreen(onBack = ::goBack)
                YagodkaPage.AUTH -> if (useWebLogin) {
                    VkWebLoginScreen(
                        onBack = { useWebLogin = false },
                        initialUrl = "https://vk.com/login",
                        pageTitle = "Вход в VK",
                        onSessionChanged = { authRevision++ }
                    )
                } else {
                    VkIdLoginScreen(
                        callbackUri = activity.oauthCallback,
                        onCallbackHandled = activity::clearOAuthCallback,
                        onBack = ::goBack,
                        onUseWebLogin = { useWebLogin = true },
                        onAuthStateChanged = { authRevision++ }
                    )
                }
                YagodkaPage.FRIENDS -> YagodkaNativeFriendsScreen(authRevision = authRevision, onSignIn = { navigate(YagodkaPage.AUTH) }, onOpenUser = { userId -> selectedUserId = userId; navigate(YagodkaPage.USER_PROFILE) })
                YagodkaPage.USER_PROFILE -> YagodkaNativeUserProfileScreen(userId = selectedUserId, authRevision = authRevision, onBack = ::goBack)
                YagodkaPage.PHOTOS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/albums", pageTitle = "Фотографии")
                YagodkaPage.VIDEO -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/video", pageTitle = "Видео")
                YagodkaPage.MUSIC -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/audio", pageTitle = "Музыка")
                YagodkaPage.MEDIA -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/clips", pageTitle = "Клипы")
                YagodkaPage.NOTIFICATIONS -> VkWebLoginScreen(onBack = ::goBack, onSessionChanged = { authRevision++ }, initialUrl = "https://vk.com/notifications", pageTitle = "Уведомления")
                YagodkaPage.SEARCH -> YagodkaNativeUserSearchScreen(authRevision = authRevision, onSignIn = { navigate(YagodkaPage.AUTH) }, onOpenUser = { userId -> selectedUserId = userId; navigate(YagodkaPage.USER_PROFILE) })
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
