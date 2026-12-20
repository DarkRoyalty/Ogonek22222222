package com.vknofeelings.app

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
import com.vknofeelings.app.ui.*

private data class YagodkaNavItem(
    val page: YagodkaPage,
    val icon: ImageVector
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { NoFeelingsTheme { YagodkaRoot() } }
    }
}

@Composable
private fun YagodkaRoot() {
    var page by remember { mutableStateOf(YagodkaPage.HOME) }
    val history = remember { mutableStateListOf<YagodkaPage>() }

    fun navigate(target: YagodkaPage) {
        if (target != page) {
            history.add(page)
            page = target
        }
    }

    fun goBack() {
        page = if (history.isNotEmpty()) history.removeAt(history.lastIndex) else YagodkaPage.HOME
    }

    BackHandler(enabled = page != YagodkaPage.HOME) { goBack() }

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
        YagodkaPage.HOME,
        YagodkaPage.SERVICES,
        YagodkaPage.MESSAGES,
        YagodkaPage.PROFILE,
        YagodkaPage.FEED,
        YagodkaPage.COMMUNITIES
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
                    onSignIn = { navigate(YagodkaPage.AUTH) }
                )
                YagodkaPage.FEED -> YagodkaFeedScreen()
                YagodkaPage.MESSAGES -> YagodkaMessagesScreen { navigate(YagodkaPage.CHAT) }
                YagodkaPage.CHAT -> YagodkaChatScreen(onBack = { goBack() })
                YagodkaPage.PROFILE -> YagodkaProfileScreen(
                    onSignIn = { navigate(YagodkaPage.AUTH) },
                    onOpen = { target -> navigate(target) }
                )
                YagodkaPage.SERVICES -> YagodkaServicesScreen(onOpen = ::navigate)
                YagodkaPage.COMMUNITIES -> YagodkaCommunitiesScreen()
                YagodkaPage.VOICE -> YagodkaVoiceScreen(onBack = ::goBack)
                YagodkaPage.SETTINGS -> YagodkaSettingsScreen()
                YagodkaPage.AUTH -> YagodkaAuthScreen(onBack = ::goBack)
                else -> YagodkaGenericScreen(page)
            }
        }
    }
}
