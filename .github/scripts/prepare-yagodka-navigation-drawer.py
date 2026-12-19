#!/usr/bin/env python3
"""Replace the crowded bottom tab row with a YAGODKA NEXT left navigation drawer."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
target = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
target.parent.mkdir(parents=True, exist_ok=True)

target.write_text(r'''package dev.meloda.fast.presentation

import androidx.activity.compose.BackHandler
import androidx.activity.compose.LocalActivity
import androidx.appcompat.app.AppCompatActivity
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.foundation.BorderStroke
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.NavigationDrawerItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.navigation
import androidx.navigation.compose.rememberNavController
import coil.compose.SubcomposeAsyncImage
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.hazeEffect
import dev.chrisbanes.haze.materials.ExperimentalHazeMaterialsApi
import dev.chrisbanes.haze.materials.HazeMaterials
import dev.meloda.fast.convos.model.ConvoNavigationIntent
import dev.meloda.fast.convos.navigation.convosGraph
import dev.meloda.fast.friends.navigation.Friends
import dev.meloda.fast.friends.navigation.friendsScreen
import dev.meloda.fast.model.BaseError
import dev.meloda.fast.model.BottomNavigationItem
import dev.meloda.fast.navigation.MainGraph
import dev.meloda.fast.navigation.YagodkaHome
import dev.meloda.fast.navigation.YagodkaMediaHub
import dev.meloda.yagodka.home.YagodkaHomeScreen
import dev.meloda.fast.navigation.YagodkaSystems
import dev.meloda.fast.navigation.YagodkaDiscoveryHub
import dev.meloda.fast.profile.navigation.profileScreen
import dev.meloda.fast.ui.theme.LocalBottomPadding
import dev.meloda.fast.ui.theme.LocalHazeState
import dev.meloda.fast.ui.theme.LocalNavController
import dev.meloda.fast.ui.theme.LocalReselectedTab
import dev.meloda.fast.ui.theme.LocalThemeConfig
import dev.meloda.fast.ui.theme.LocalUser
import dev.meloda.fast.common.ImmutableList
import dev.meloda.fast.ui.components.YagodkaDesignTokens
import kotlinx.coroutines.launch

@OptIn(ExperimentalHazeMaterialsApi::class)
@Composable
fun MainScreen(
    navigationItems: ImmutableList<BottomNavigationItem>,
    onError: (BaseError) -> Unit = {},
    onSettingsButtonClicked: () -> Unit = {},
    onNavigateToMessagesHistory: (convoId: Long) -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {},
    onMessageClicked: (userid: Long) -> Unit = {},
    onNavigateToCreateChat: () -> Unit = {}
) {
    val activity = LocalActivity.current as? AppCompatActivity ?: return
    val theme = LocalThemeConfig.current
    val hazeState = remember { HazeState(true) }
    val navController = rememberNavController()
    val drawerState = androidx.compose.material3.rememberDrawerState(
        initialValue = androidx.compose.material3.DrawerValue.Closed
    )
    val scope = rememberCoroutineScope()

    var selectedItemIndex by rememberSaveable { mutableIntStateOf(0.coerceAtMost(navigationItems.lastIndex)) }
    var tabReselected by remember {
        mutableStateOf(navigationItems.associate { it.route to false })
    }

    BackHandler(enabled = drawerState.isOpen || selectedItemIndex != 0) {
        if (drawerState.isOpen) {
            scope.launch { drawerState.close() }
        } else {
            val currentRoute = navigationItems[selectedItemIndex].route
            selectedItemIndex = 0.coerceAtMost(navigationItems.lastIndex)
            navController.navigate(navigationItems[selectedItemIndex].route) {
                popUpTo(route = currentRoute) { inclusive = true }
            }
        }
    }

    ModalNavigationDrawer(
        drawerState = drawerState,
        gesturesEnabled = true,
        drawerContent = {
            ModalDrawerSheet(
                drawerContainerColor = YagodkaDesignTokens.PlumSurface.copy(alpha = 0.96f),
                drawerContentColor = MaterialTheme.colorScheme.onSurface
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            Brush.linearGradient(
                                listOf(YagodkaDesignTokens.PlumBlack, YagodkaDesignTokens.PlumSurface, YagodkaDesignTokens.PlumElevated)
                            )
                        )
                        .padding(start = 18.dp, end = 14.dp, top = 26.dp, bottom = 18.dp),
                    verticalArrangement = Arrangement.spacedBy(7.dp)
                ) {
                    Surface(
                        modifier = Modifier.size(48.dp),
                        shape = RoundedCornerShape(17.dp),
                        color = YagodkaDesignTokens.Violet.copy(alpha = 0.88f)
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            Text("Я", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Black)
                        }
                    }
                    Spacer(Modifier.height(5.dp))
                    Text("YAGODKA NEXT", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = MaterialTheme.colorScheme.onSurface)
                    Text("ТВОЁ ПРОСТРАНСТВО VK", style = MaterialTheme.typography.labelSmall, color = YagodkaDesignTokens.Strawberry)
                }
                HorizontalDivider(color = YagodkaDesignTokens.Hairline.copy(alpha = 0.65f))
                Column(
                    modifier = Modifier.weight(1f).padding(horizontal = 8.dp, vertical = 8.dp).verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(4.dp)
                ) {
                    Text(
                        "РАЗДЕЛЫ",
                        modifier = Modifier.padding(start = 14.dp, top = 4.dp, bottom = 7.dp),
                        style = MaterialTheme.typography.labelSmall,
                        color = YagodkaDesignTokens.MutedText,
                        fontWeight = FontWeight.Bold
                    )
                    navigationItems.forEachIndexed { index, item ->
                        val sectionTitle = when (index) {
                            0 -> "СТАРТ"
                            1 -> "ОБЩЕНИЕ"
                            3 -> "ЛИЧНОЕ"
                            4 -> "ОБЗОР"
                            5 -> "МЕДИА"
                            6 -> "ИНСТРУМЕНТЫ"
                            else -> null
                        }
                        if (sectionTitle != null) {
                            Text(
                                sectionTitle,
                                modifier = Modifier.padding(start = 14.dp, top = 14.dp, bottom = 5.dp),
                                style = MaterialTheme.typography.labelSmall,
                                color = Color(0xFFBFAABD),
                                fontWeight = FontWeight.Bold
                            )
                        }
                        NavigationDrawerItem(
                            label = {
                                Text(
                                    text = stringResource(item.titleResId),
                                    fontWeight = if (selectedItemIndex == index) FontWeight.Bold else FontWeight.Medium
                                )
                            },
                            selected = selectedItemIndex == index,
                            onClick = {
                                scope.launch { drawerState.close() }
                                if (selectedItemIndex != index) {
                                    val currentRoute = navigationItems[selectedItemIndex].route
                                    selectedItemIndex = index
                                    navController.navigate(item.route) {
                                        popUpTo(route = currentRoute) { inclusive = true }
                                        launchSingleTop = true
                                    }
                                } else {
                                    tabReselected = tabReselected.toMutableMap().also {
                                        it[item.route] = true
                                    }
                                }
                            },
                            icon = {
                                Text(
                                    text = if (selectedItemIndex == index) "●" else "○",
                                    color = if (selectedItemIndex == index) YagodkaDesignTokens.VioletSoft else YagodkaDesignTokens.MutedText,
                                    style = MaterialTheme.typography.labelLarge
                                )
                            },
                            modifier = Modifier.fillMaxWidth(),
                            colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                                selectedContainerColor = YagodkaDesignTokens.Violet.copy(alpha = 0.18f),
                                selectedIconColor = YagodkaDesignTokens.VioletSoft,
                                selectedTextColor = MaterialTheme.colorScheme.onSurface,
                                unselectedIconColor = YagodkaDesignTokens.MutedText,
                                unselectedTextColor = YagodkaDesignTokens.MutedText
                            )
                        )
                    }
                }
                Spacer(Modifier.weight(1f))
                HorizontalDivider(color = Color(0xFF493348))
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 18.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Text("✦", color = YagodkaDesignTokens.Strawberry)
                    Text("Твоя Ягодка", color = YagodkaDesignTokens.MutedText, style = MaterialTheme.typography.labelMedium)
                }
            }
        }
    ) {
        Scaffold(
            bottomBar = {},
            containerColor = MaterialTheme.colorScheme.background
        ) { padding ->
            Box(modifier = Modifier.fillMaxSize()) {
                CompositionLocalProvider(
                    LocalHazeState provides hazeState,
                    LocalBottomPadding provides padding.calculateBottomPadding(),
                    LocalReselectedTab provides tabReselected,
                    LocalNavController provides navController
                ) {
                    NavHost(
                        navController = navController,
                        startDestination = MainGraph,
                        enterTransition = { fadeIn(animationSpec = tween(200)) },
                        exitTransition = { fadeOut(animationSpec = tween(200)) }
                    ) {
                        navigation<MainGraph>(
                            startDestination = navigationItems[selectedItemIndex].route,
                            enterTransition = { fadeIn(animationSpec = tween(200)) },
                            exitTransition = { fadeOut(animationSpec = tween(200)) }
                        ) {
                            composable<YagodkaHome> {
                                YagodkaHomeScreen(
                                    accountName = LocalUser.current?.fullName,
                                    onOpenFriends = {
                                        selectedItemIndex = 1
                                        navController.navigate(navigationItems[1].route) { launchSingleTop = true }
                                    },
                                    onOpenMessages = {
                                        selectedItemIndex = 2
                                        navController.navigate(navigationItems[2].route) { launchSingleTop = true }
                                    },
                                    onOpenProfile = {
                                        selectedItemIndex = 3
                                        navController.navigate(navigationItems[3].route) { launchSingleTop = true }
                                    }
                                )
                            }
                            composable<YagodkaMediaHub> {
                                YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked)
                            }
                            composable<YagodkaSystems> {
                                YagodkaSystemsScreen()
                            }
                        composable<YagodkaDiscoveryHub> {
                            YagodkaDiscoveryScreen()
                        }
                        friendsScreen(
                                activity = activity,
                                onError = onError,
                                onPhotoClicked = onPhotoClicked,
                                onMessageClicked = onMessageClicked,
                                onScrolledToTop = {
                                    tabReselected = tabReselected.toMutableMap().also { it[Friends] = false }
                                },
                            )
                            convosGraph(
                                handleNavigationIntent = { intent ->
                                    when (intent) {
                                        ConvoNavigationIntent.Back -> {}
                                        ConvoNavigationIntent.Archive -> {}
                                        ConvoNavigationIntent.CreateChat -> onNavigateToCreateChat()
                                        is ConvoNavigationIntent.MessagesHistory -> onNavigateToMessagesHistory(intent.convoId)
                                    }
                                },
                                activity = activity,
                            )
                            profileScreen(
                                activity = activity,
                                onSettingsButtonClicked = onSettingsButtonClicked,
                                onPhotoClicked = onPhotoClicked
                            )
                        }
                    }
                }

                Surface(
                    modifier = Modifier
                        .align(Alignment.CenterStart)
                        .padding(start = 4.dp),
                    shape = RoundedCornerShape(topEnd = 18.dp, bottomEnd = 18.dp),
                    color = Color(0xD9382437),
                    shadowElevation = 9.dp,
                    border = BorderStroke(1.dp, Color(0x80FFFFFF))
                ) {
                    IconButton(
                        onClick = { scope.launch { drawerState.open() } },
                        modifier = Modifier.size(44.dp)
                    ) {
                        Text(
                            text = "☰",
                            color = Color(0xFFFFB4C8),
                            style = MaterialTheme.typography.titleLarge
                        )
                    }
                }
            }
        }
    }
}
''', encoding="utf-8")

print("YAGODKA NEXT left navigation drawer installed; bottom navigation removed.")
