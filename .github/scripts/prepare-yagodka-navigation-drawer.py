#!/usr/bin/env python3
"""Install the four primary bottom tabs and a secondary YAGODKA NEXT navigation drawer."""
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
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.draw.blur
import androidx.compose.foundation.layout.offset
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.zIndex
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
import androidx.compose.material3.Icon
import androidx.compose.foundation.BorderStroke
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.NavigationDrawerItem
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.FabPosition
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
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.navigation
import androidx.navigation.compose.rememberNavController
import coil.compose.SubcomposeAsyncImage
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.hazeEffect
import dev.chrisbanes.haze.materials.ExperimentalHazeMaterialsApi
import dev.chrisbanes.haze.materials.HazeMaterials
import dev.meloda.fast.convos.model.ConvoNavigationIntent
import dev.meloda.fast.convos.navigation.ConvoGraph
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
import dev.meloda.fast.profile.navigation.Profile
import dev.meloda.fast.profile.navigation.profileScreen
import dev.meloda.fast.ui.theme.LocalBottomPadding
import dev.meloda.fast.ui.theme.LocalHazeState
import dev.meloda.fast.ui.theme.LocalNavController
import dev.meloda.fast.ui.theme.LocalReselectedTab
import dev.meloda.fast.ui.theme.LocalThemeConfig
import dev.meloda.fast.ui.theme.LocalUser
import dev.meloda.fast.common.ImmutableList
import dev.meloda.fast.network.service.newsfeed.NewsfeedService
import org.koin.compose.koinInject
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
    val homeIndex = navigationItems.indexOfFirst { it.route == YagodkaHome }
    val friendsIndex = navigationItems.indexOfFirst { it.route == Friends }
    val messagesIndex = navigationItems.indexOfFirst { it.route == ConvoGraph }
    val profileIndex = navigationItems.indexOfFirst { it.route == Profile }
    val currentUserId = LocalUser.current?.id
    val systemsIndex = navigationItems.indexOfFirst { it.route == YagodkaSystems }
    val bottomNavigationIndexes = remember(navigationItems) {
        listOf(homeIndex, systemsIndex, messagesIndex, friendsIndex, profileIndex)
            .filter { it in navigationItems.indices }
            .toSet()
    }
    check(homeIndex >= 0 && bottomNavigationIndexes.size == 5) {
        "VK navigation requires Home, Services, Messages, Friends and Profile tabs."
    }

    var selectedItemIndex by rememberSaveable { mutableIntStateOf(homeIndex) }
    val currentBackStackEntry by navController.currentBackStackEntryAsState()
    val isVoiceStudio = currentBackStackEntry?.destination?.route == "yagodka_voice_studio"
    var tabReselected by remember {
        mutableStateOf(navigationItems.associate { it.route to false })
    }

    BackHandler(enabled = drawerState.isOpen || isVoiceStudio || selectedItemIndex != homeIndex) {
        if (isVoiceStudio) {
            navController.popBackStack()
        } else if (drawerState.isOpen) {
            scope.launch { drawerState.close() }
        } else {
            selectedItemIndex = homeIndex
            navController.navigate(navigationItems[homeIndex].route) {
                popUpTo(navController.graph.findStartDestination().id) {
                    saveState = true
                }
                launchSingleTop = true
                restoreState = true
            }
        }
    }

    ModalNavigationDrawer(
        drawerState = drawerState,
        gesturesEnabled = !isVoiceStudio,
        drawerContent = {
            ModalDrawerSheet(
                modifier = Modifier.padding(vertical = 6.dp),
                drawerShape = RoundedCornerShape(topEnd = 28.dp, bottomEnd = 28.dp),
                drawerContainerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.98f),
                drawerContentColor = MaterialTheme.colorScheme.onSurface
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            Brush.linearGradient(
                                listOf(MaterialTheme.colorScheme.primaryContainer, MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.surface)
                            )
                        )
                        .padding(start = 18.dp, end = 14.dp, top = 18.dp, bottom = 13.dp),
                    verticalArrangement = Arrangement.spacedBy(5.dp)
                ) {
                    Surface(
                        modifier = Modifier.size(42.dp),
                        shape = RoundedCornerShape(17.dp),
                        color = MaterialTheme.colorScheme.primary
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            Text("Я", color = MaterialTheme.colorScheme.onPrimary, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Black)
                        }
                    }
                    Spacer(Modifier.height(2.dp))
                    Text("Ягодка NEXT", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = MaterialTheme.colorScheme.onSurface)
                    Text("ТВОЁ ПРОСТРАНСТВО VK", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)
                    Spacer(Modifier.height(10.dp))
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(11.dp)) {
                        Surface(
                            modifier = Modifier.size(42.dp),
                            shape = CircleShape,
                            color = MaterialTheme.colorScheme.primaryContainer,
                            border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.65f))
                        ) {
                            Box(contentAlignment = Alignment.Center) {
                                Text(
                                    LocalUser.current?.fullName?.firstOrNull()?.uppercase() ?: "Я",
                                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                                    style = MaterialTheme.typography.titleLarge,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }
                        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text(
                                LocalUser.current?.fullName?.takeIf { it.isNotBlank() } ?: "Профиль VK",
                                color = MaterialTheme.colorScheme.onSurface,
                                style = MaterialTheme.typography.titleSmall,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1
                            )
                            Text(
                                LocalUser.current?.id?.let { "VK ID · $it" } ?: "Аккаунт не подключён",
                                color = MaterialTheme.colorScheme.primary,
                                style = MaterialTheme.typography.labelSmall,
                                maxLines = 1
                            )
                        }
                    }
                }
                HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.55f))
                Column(
                    modifier = Modifier.weight(1f).padding(horizontal = 8.dp, vertical = 6.dp).verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(3.dp)
                ) {
                    Text(
                        "РАЗДЕЛЫ",
                        modifier = Modifier.padding(start = 14.dp, top = 4.dp, bottom = 7.dp),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        fontWeight = FontWeight.Bold
                    )
                    navigationItems.forEachIndexed { index, item ->
                        val sectionTitle = when (item.route) {
                            YagodkaHome -> "НАЧАЛО"
                            ConvoGraph -> "ОБЩЕНИЕ"
                            YagodkaDiscoveryHub -> "СОЦИАЛЬНОЕ"
                            Friends -> "КОНТАКТЫ"
                            Profile -> "АККАУНТ"
                            YagodkaMediaHub -> "МЕДИА"
                            YagodkaSystems -> "ИНСТРУМЕНТЫ"
                            else -> null
                        }
                        if (sectionTitle != null) {
                            Text(
                                sectionTitle,
                                modifier = Modifier.padding(start = 14.dp, top = 14.dp, bottom = 5.dp),
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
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
                                scope.launch {
                                    drawerState.close()
                                    if (selectedItemIndex != index) {
                                        selectedItemIndex = index
                                        navController.navigate(item.route) {
                                            popUpTo(navController.graph.findStartDestination().id) {
                                                saveState = true
                                            }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    } else {
                                        tabReselected = tabReselected.toMutableMap().also {
                                            it[item.route] = true
                                        }
                                    }
                                }
                            },
                            icon = {
                                Icon(
                                    painter = painterResource(
                                        id = if (selectedItemIndex == index) item.selectedIconResId else item.unselectedIconResId
                                    ),
                                    contentDescription = null,
                                    tint = if (selectedItemIndex == index) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            },
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(horizontal = 4.dp, vertical = 2.dp)
                                .clip(RoundedCornerShape(18.dp)),
                            colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                                selectedContainerColor = MaterialTheme.colorScheme.secondaryContainer,
                                selectedIconColor = MaterialTheme.colorScheme.primary,
                                selectedTextColor = MaterialTheme.colorScheme.onSecondaryContainer,
                                unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                                unselectedTextColor = MaterialTheme.colorScheme.onSurface
                            )
                        )
                    }
                    Text(
                        "НАСТРОЙКИ",
                        modifier = Modifier.padding(start = 14.dp, top = 14.dp, bottom = 5.dp),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        fontWeight = FontWeight.Bold
                    )
                    NavigationDrawerItem(
                        label = { Text("Все настройки", fontWeight = FontWeight.SemiBold) },
                        selected = false,
                        onClick = {
                            scope.launch {
                                drawerState.close()
                                onSettingsButtonClicked()
                            }
                        },
                        icon = {
                            Text("⚙", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.titleMedium)
                        },
                        modifier = Modifier.fillMaxWidth(),
                        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = MaterialTheme.colorScheme.secondaryContainer,
                            selectedTextColor = MaterialTheme.colorScheme.onSecondaryContainer,
                            unselectedTextColor = MaterialTheme.colorScheme.onSurface
                        )
                    )
                    Text(
                        "БЫСТРЫЙ ДОСТУП",
                        modifier = Modifier.padding(start = 14.dp, top = 14.dp, bottom = 5.dp),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        fontWeight = FontWeight.Bold
                    )
                    NavigationDrawerItem(
                        label = { Text("Voice Studio", fontWeight = FontWeight.SemiBold) },
                        selected = isVoiceStudio,
                        onClick = {
                            scope.launch {
                                drawerState.close()
                                navController.navigate("yagodka_voice_studio") { launchSingleTop = true }
                            }
                        },
                        icon = {
                            Text("♫", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.titleMedium)
                        },
                        modifier = Modifier.fillMaxWidth(),
                        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = MaterialTheme.colorScheme.secondaryContainer,
                            selectedTextColor = MaterialTheme.colorScheme.onSecondaryContainer,
                            unselectedTextColor = MaterialTheme.colorScheme.onSurface
                        )
                    )
                }
            }
        }
    ) {
        Scaffold(
            bottomBar = {
                if (!isVoiceStudio) Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Color(0xD9140A16))
                ) {
                    HorizontalDivider(
                        color = Color(0x1FFF8CDC),
                        thickness = 1.dp
                    )
                    NavigationBar(
                        modifier = Modifier.fillMaxWidth(),
                        containerColor = Color(0xD9140A16),
                        tonalElevation = 0.dp
                    ) {
                    bottomNavigationIndexes.sortedBy { index ->
                        when (navigationItems[index].route) {
                            YagodkaHome -> 0
                            YagodkaSystems -> 1
                            ConvoGraph -> 2
                            Friends -> 3
                            Profile -> 4
                            else -> 4
                        }
                    }.forEach { index ->
                        val item = navigationItems[index]
                        val label = when (item.route) {
                            YagodkaHome -> "Главная"
                            YagodkaSystems -> "Сервисы"
                            ConvoGraph -> "Сообщения"
                            Friends -> "Друзья"
                            Profile -> "Профиль"
                            else -> stringResource(item.titleResId)
                        }
                        NavigationBarItem(
                            selected = selectedItemIndex == index,
                            onClick = {
                                if (selectedItemIndex != index) {
                                    selectedItemIndex = index
                                    navController.navigate(item.route) {
                                        popUpTo(navController.graph.findStartDestination().id) {
                                            saveState = true
                                        }
                                        launchSingleTop = true
                                        restoreState = true
                                    }
                                } else {
                                    tabReselected = tabReselected.toMutableMap().also {
                                        it[item.route] = true
                                    }
                                }
                            },
                            icon = {
                                if (selectedItemIndex == index) {
                                    Box(
                                        modifier = Modifier
                                            .shadow(
                                                elevation = 14.dp,
                                                shape = RoundedCornerShape(999.dp),
                                                ambientColor = Color(0x73FF4DB8),
                                                spotColor = Color(0x73FF4DB8)
                                            )
                                            .background(
                                                Brush.linearGradient(
                                                    listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))
                                                ),
                                                RoundedCornerShape(999.dp)
                                            )
                                            .padding(horizontal = 12.dp, vertical = 6.dp)
                                    ) {
                                        Icon(
                                            painter = painterResource(id = item.selectedIconResId),
                                            contentDescription = null,
                                            tint = Color.White
                                        )
                                    }
                                } else {
                                    Icon(
                                        painter = painterResource(id = item.unselectedIconResId),
                                        contentDescription = null
                                    )
                                }
                            },
                            label = {
                                Text(
                                    label,
                                    maxLines = 1,
                                    style = MaterialTheme.typography.labelSmall,
                                    fontWeight = if (selectedItemIndex == index) FontWeight.Bold else FontWeight.Medium
                                )
                            },
                            alwaysShowLabel = true,
                            colors = androidx.compose.material3.NavigationBarItemDefaults.colors(
                                selectedIconColor = Color.White,
                                selectedTextColor = Color.White,
                                indicatorColor = Color(0x33FF4DB8),
                                unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                                unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        )
                    }
                    }
                }
            },
            floatingActionButton = {
                if (selectedItemIndex == messagesIndex) {
                    FloatingActionButton(
                        onClick = onNavigateToCreateChat,
                        modifier = Modifier
                            .size(56.dp)
                            .shadow(
                                18.dp,
                                CircleShape,
                                ambientColor = Color(0x73FF4DB8),
                                spotColor = Color(0x73FF4DB8)
                            )
                            .offset(y = (-16).dp),
                        shape = CircleShape,
                        containerColor = Color.Transparent,
                        contentColor = Color.White,
                        elevation = androidx.compose.material3.FloatingActionButtonDefaults.elevation(
                            defaultElevation = 12.dp,
                            pressedElevation = 16.dp
                        )
                    ) {
                        Box(
                            modifier = Modifier
                                .fillMaxSize()
                                .background(
                                    Brush.linearGradient(
                                        listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))
                                    ),
                                    CircleShape
                                ),
                            contentAlignment = Alignment.Center
                        ) {
                            Text(
                                text = "+",
                                style = MaterialTheme.typography.headlineMedium,
                                fontWeight = FontWeight.Bold,
                                color = Color.White
                            )
                        }
                    }
                }
            },
            floatingActionButtonPosition = FabPosition.Center,
            containerColor = MaterialTheme.colorScheme.background
        ) { padding ->
            Box(modifier = Modifier.fillMaxSize().background(Color(0xFF0E0810))) {
                // Edge-anchored, independent lighting layers. They have no pointer handlers and
                // occupy the full root bounds so blur/glow is not clipped by a short child container.
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .zIndex(-1f)
                        .drawWithCache {
                            val topGlow = Brush.radialGradient(
                                colors = listOf(Color(0x59BE288C), Color(0x33460F3C), Color.Transparent),
                                center = Offset(size.width * 0.5f, 0f),
                                radius = size.width * 0.92f
                            )
                            onDrawBehind { drawRect(topGlow) }
                        }
                )
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .zIndex(-1f)
                        .drawWithCache {
                            val bottomGlow = Brush.radialGradient(
                                colors = listOf(Color(0x26FF3CB4), Color.Transparent),
                                center = Offset(size.width * 0.5f, size.height),
                                radius = size.width * 0.72f
                            )
                            onDrawBehind { drawRect(bottomGlow) }
                        }
                        .blur(80.dp)
                )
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
                                    newsfeedService = koinInject<NewsfeedService>(),
                                    accountName = LocalUser.current?.fullName,
                                    accountId = LocalUser.current?.id,
                                    accountPhotoUrl = LocalUser.current?.photo200 ?: LocalUser.current?.photo100,
                                    onOpenFeed = { navController.navigate(YagodkaDiscoveryHub) { launchSingleTop = true } },
                                    onOpenCommunities = { navController.navigate(YagodkaDiscoveryHub) { launchSingleTop = true } },
                                    onOpenMusic = { navController.navigate("yagodka_music") { launchSingleTop = true } },
                                    onOpenMedia = { navController.navigate(YagodkaMediaHub) { launchSingleTop = true } },
                                    onOpenServices = { navController.navigate(YagodkaSystems) { launchSingleTop = true } },
                                    onOpenFriends = {
                                        selectedItemIndex = friendsIndex
                                        navController.navigate(navigationItems[friendsIndex].route) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenMessages = {
                                        selectedItemIndex = messagesIndex
                                        navController.navigate(navigationItems[messagesIndex].route) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenProfile = {
                                        selectedItemIndex = profileIndex
                                        navController.navigate(navigationItems[profileIndex].route) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenStory = onPhotoClicked
                                )
                            }
                            composable<YagodkaSystems> {
                            YagodkaSystemsScreen()
                        }
                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(onClose = { navController.popBackStack() })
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

                if (!isVoiceStudio) Surface(
                    modifier = Modifier
                        .align(Alignment.CenterStart)
                        .padding(start = 4.dp),
                    shape = RoundedCornerShape(topEnd = 18.dp, bottomEnd = 18.dp),
                    color = MaterialTheme.colorScheme.surface.copy(alpha = 0.96f),
                    shadowElevation = 9.dp,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.72f))
                ) {
                    IconButton(
                        onClick = { scope.launch { drawerState.open() } },
                        modifier = Modifier.size(44.dp)
                    ) {
                        Text(
                            text = "☰",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.titleLarge
                        )
                    }
                }
            }
        }
    }
}
''', encoding="utf-8")

print("YAGODKA NEXT navigation installed: Messages, Feed, Profile and Friends below; Home, Media, Systems and Settings in the drawer.")
