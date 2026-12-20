#!/usr/bin/env python3
"""Bring Home quick access and discovery entry points in line with the approved YAGODKA reference."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: {label}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


home = "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
patch(
    home,
    """    onOpenProfile: () -> Unit,
    onOpenStory: (String) -> Unit
) {""",
    """    onOpenProfile: () -> Unit,
    onOpenFeed: () -> Unit,
    onOpenCommunities: () -> Unit,
    onOpenMusic: () -> Unit,
    onOpenMedia: () -> Unit,
    onOpenServices: () -> Unit,
    onOpenStory: (String) -> Unit
) {""",
    "Home quick-access callbacks"
)

# The reference uses a compact 3x2 launcher grid, not three wide descriptive rows.
old_quick_access = """        item {
            Text(
                text = "БЫСТРЫЙ ДОСТУП",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
        }

        item {
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                HomeActionCard(
                    modifier = Modifier.weight(1f),
                    marker = "✉",
                    title = "Диалоги",
                    description = "Личные сообщения и беседы",
                    onClick = onOpenMessages
                )
                HomeActionCard(
                    modifier = Modifier.weight(1f),
                    marker = "♡",
                    title = "Друзья",
                    description = "Контакты и список друзей",
                    onClick = onOpenFriends
                )
            }
        }

        item {
            HomeActionCard(
                modifier = Modifier.fillMaxWidth(),
                marker = "◎",
                title = "Моя страница",
                description = "Профиль, информация и настройки аккаунта",
                onClick = onOpenProfile
            )
        }
"""
new_quick_access = """        item {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
            ) {
                Text(
                    text = "БЫСТРЫЙ ДОСТУП",
                    color = YagodkaMuted,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.2.sp,
                    modifier = Modifier.weight(1f)
                )
                Text(
                    text = "Все ›",
                    color = YagodkaAccent,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.clickable(onClick = onOpenServices)
                )
            }
        }

        item {
            Column(verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    HomeQuickTile(Modifier.weight(1f), "✉", "Сообщения", onOpenMessages)
                    HomeQuickTile(Modifier.weight(1f), "★", "Лента", onOpenFeed)
                    HomeQuickTile(Modifier.weight(1f), "♙", "Друзья", onOpenFriends)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    HomeQuickTile(Modifier.weight(1f), "♧", "Сообщества", onOpenCommunities)
                    HomeQuickTile(Modifier.weight(1f), "♫", "Музыка", onOpenMusic)
                    HomeQuickTile(Modifier.weight(1f), "▶", "Медиа", onOpenMedia)
                }
            }
        }
"""
patch(home, old_quick_access, new_quick_access, "six-tile Home quick-access grid")

# Keep the real VK account name, but use the reference welcome wording and remove duplicate hero actions.
patch(
    home,
    'text = "ТВОЁ ПРОСТРАНСТВО",',
    'text = "ДОБРО ПОЖАЛОВАТЬ",',
    "Home welcome banner eyebrow"
)
patch(
    home,
    'text = "Всё важное —' + chr(92) + 'nна расстоянии касания",',
    'text = "в YAGODKA NEXT ♡",',
    "Home welcome banner title"
)
patch(
    home,
    'text = "Быстро переходи к диалогам, друзьям и своей странице. Главная использует данные аккаунта и не показывает выдуманную активность.",',
    'text = "Твоя новая VK. Тут красиво. ♡",',
    "Home welcome banner subtitle"
)
patch(
    home,
    """            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = MaterialTheme.colorScheme.primaryContainer,
                shape = RoundedCornerShape(26.dp)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
""",
    """            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = MaterialTheme.colorScheme.primaryContainer,
                shape = RoundedCornerShape(26.dp)
            ) {
                androidx.compose.foundation.layout.Box(Modifier.fillMaxWidth()) {
                    mediaItems.firstOrNull()?.previewUrl?.let { imageUrl ->
                        AsyncImage(
                            model = imageUrl,
                            contentDescription = null,
                            modifier = Modifier
                                .align(androidx.compose.ui.Alignment.CenterEnd)
                                .padding(10.dp)
                                .size(width = 136.dp, height = 176.dp)
                                .clip(RoundedCornerShape(20.dp)),
                            contentScale = ContentScale.Crop
                        )
                    } ?: Text(
                        "🍓",
                        modifier = Modifier.align(androidx.compose.ui.Alignment.CenterEnd).padding(end = 24.dp),
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                        fontSize = 54.sp
                    )
                    Column(
                        modifier = Modifier.fillMaxWidth(0.72f).padding(20.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
""",
    "Home banner live VK image"
)

hero_actions = """                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        YagodkaPrimaryButton(
                            text = "Сообщения",
                            onClick = onOpenMessages
                        )
                        YagodkaSecondaryButton(
                            text = "Друзья",
                            onClick = onOpenFriends
                        )
                    }
"""
# If shared buttons are present, remove them from the hero; the grid now owns these actions.
home_path = root / home
home_source = home_path.read_text(encoding="utf-8")
if hero_actions in home_source:
    home_source = home_source.replace(hero_actions, "", 1)
else:
    legacy_actions = """                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Button(onClick = onOpenMessages) { Text("Сообщения") }
                        OutlinedButton(onClick = onOpenFriends) { Text("Друзья") }
                    }
"""
    if legacy_actions in home_source:
        home_source = home_source.replace(legacy_actions, "", 1)
    elif "HomeQuickTile(" not in home_source:
        raise RuntimeError("Home hero action row anchor missing")
home_path.write_text(home_source, encoding="utf-8")

# The live-image Box wraps the banner text Column, so close both scopes.
close_anchor = """                    Text(
                        text = "Твоя новая VK. Тут красиво. ♡",
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
            }
        }
"""
close_replacement = """                    Text(
                        text = "Твоя новая VK. Тут красиво. ♡",
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
                }
            }
        }
"""
if home_source.count(close_anchor) != 1:
    raise RuntimeError("Home banner closing scope anchor missing")
home_source = home_source.replace(close_anchor, close_replacement, 1)
home_path.write_text(home_source, encoding="utf-8")

patch(
    home,
    'text = "ТВОЙ АККАУНТ",',
    'text = "НЕДАВНЯЯ АКТИВНОСТЬ",',
    "Home recent activity heading"
)
patch(
    home,
    """                    Text(
                        text = displayName,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = if (isConnected) "Аккаунт VK подключён" else "Гостевой режим · подключи VK, чтобы работать со своими данными",
                        color = YagodkaMuted,
                        style = MaterialTheme.typography.bodySmall
                    )
                    OutlinedButton(onClick = onOpenProfile) {
                        Text("Открыть профиль")
                    }
""",
    """                    notificationItems.firstOrNull()?.let { activity ->
                        Text(
                            text = activity.title,
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            text = activity.subtitle,
                            color = YagodkaMuted,
                            style = MaterialTheme.typography.bodySmall
                        )
                    } ?: Text(
                        text = if (isConnected) "Новых событий пока нет" else "Подключи VK, чтобы видеть недавнюю активность",
                        color = YagodkaMuted,
                        style = MaterialTheme.typography.bodySmall
                    )
""",
    "Home live recent activity card"
)

# A compact square tile matching the reference's six rounded shortcuts.
home_source = home_path.read_text(encoding="utf-8")
tile = """
@Composable
private fun HomeQuickTile(
    modifier: Modifier,
    marker: String,
    title: String,
    onClick: () -> Unit
) {
    Card(
        modifier = modifier.height(104.dp),
        onClick = onClick,
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(
            modifier = Modifier.fillMaxSize().padding(horizontal = 5.dp, vertical = 10.dp),
            horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                text = marker,
                color = YagodkaAccent,
                fontSize = 25.sp,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(6.dp))
            Text(
                text = title,
                color = MaterialTheme.colorScheme.onSurface,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1
            )
        }
    }
}

"""
if "private fun HomeQuickTile(" not in home_source:
    anchor = "@Composable\nprivate fun HomeActionCard("
    if home_source.count(anchor) != 1:
        raise RuntimeError("Home quick tile helper insertion anchor missing")
    home_source = home_source.replace(anchor, tile + anchor, 1)
    home_path.write_text(home_source, encoding="utf-8")


# Allow the two discovery subtabs and Media Hub tabs to be opened directly from Home.
patch(
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "fun YagodkaDiscoveryScreen() {",
    "fun YagodkaDiscoveryScreen(initialTab: Int = 0) {",
    "Discovery initial tab parameter"
)
patch(
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "    var tab by remember { mutableIntStateOf(0) }",
    "    var tab by remember(initialTab) { mutableIntStateOf(initialTab.coerceIn(0, 3)) }",
    "Discovery initial tab state"
)
patch(
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt",
    "fun YagodkaMediaHubScreen(onPhotoClicked: (String) -> Unit) {",
    "fun YagodkaMediaHubScreen(onPhotoClicked: (String) -> Unit, initialTab: Int = 0) {",
    "Media Hub initial tab parameter"
)
patch(
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt",
    "    var selectedTab by remember { mutableIntStateOf(0) }",
    "    var selectedTab by remember(initialTab) { mutableIntStateOf(initialTab.coerceIn(0, 3)) }",
    "Media Hub initial tab state"
)

main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
patch(
    main,
    "    val systemsIndex = navigationItems.indexOfFirst { it.route == YagodkaSystems }\n",
    "    val systemsIndex = navigationItems.indexOfFirst { it.route == YagodkaSystems }\n"
    "    val discoveryIndex = navigationItems.indexOfFirst { it.route == YagodkaDiscoveryHub }\n"
    "    val mediaIndex = navigationItems.indexOfFirst { it.route == YagodkaMediaHub }\n",
    "Home navigation destination indexes"
)
patch(
    main,
    "    var selectedItemIndex by rememberSaveable { mutableIntStateOf(homeIndex) }\n",
    "    var selectedItemIndex by rememberSaveable { mutableIntStateOf(homeIndex) }\n"
    "    var discoveryStartTab by rememberSaveable { mutableIntStateOf(0) }\n"
    "    var mediaStartTab by rememberSaveable { mutableIntStateOf(0) }\n",
    "Home navigation start-tab state"
)
patch(
    main,
    "                            YagodkaDiscoveryScreen()\n",
    "                            YagodkaDiscoveryScreen(initialTab = discoveryStartTab)\n",
    "Discovery route initial tab binding"
)
patch(
    main,
    "                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked)\n",
    "                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = mediaStartTab)\n",
    "Media Hub route initial tab binding"
)
patch(
    main,
    "                                    onOpenStory = onPhotoClicked\n",
    """                                    onOpenFeed = {
                                        discoveryStartTab = 0
                                        selectedItemIndex = discoveryIndex
                                        navController.navigate(YagodkaDiscoveryHub) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenCommunities = {
                                        discoveryStartTab = 1
                                        selectedItemIndex = discoveryIndex
                                        navController.navigate(YagodkaDiscoveryHub) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenMusic = {
                                        mediaStartTab = 2
                                        selectedItemIndex = mediaIndex
                                        navController.navigate(YagodkaMediaHub) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenMedia = {
                                        mediaStartTab = 0
                                        selectedItemIndex = mediaIndex
                                        navController.navigate(YagodkaMediaHub) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenServices = {
                                        selectedItemIndex = systemsIndex
                                        navController.navigate(YagodkaSystems) {
                                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                            launchSingleTop = true
                                            restoreState = true
                                        }
                                    },
                                    onOpenStory = onPhotoClicked
""",
    "Home quick-access navigation callbacks"
)


# Feed and Communities replace Services/Messages in the bottom bar while Discovery is open.
patch(
    main,
    """                    bottomNavigationIndexes.sortedBy { index ->
                        when (navigationItems[index].route) {
                            YagodkaHome -> 0
                            YagodkaSystems -> 1
                            ConvoGraph -> 2
                            Profile -> 3
                            else -> 4
                        }
                    }.forEach { index ->
""",
    """                    val isDiscoveryContext = selectedItemIndex == discoveryIndex
                    val visibleBottomIndexes = if (isDiscoveryContext) {
                        listOf(homeIndex, discoveryIndex, discoveryIndex, profileIndex)
                    } else {
                        bottomNavigationIndexes.sortedBy { index ->
                            when (navigationItems[index].route) {
                                YagodkaHome -> 0
                                YagodkaSystems -> 1
                                ConvoGraph -> 2
                                Profile -> 3
                                else -> 4
                            }
                        }
                    }
                    visibleBottomIndexes.forEachIndexed { visibleIndex, index ->
""",
    "contextual bottom navigation destinations"
)
patch(
    main,
    """                        val label = when (item.route) {
                            YagodkaHome -> "Главная"
                            YagodkaSystems -> "Сервисы"
                            ConvoGraph -> "Сообщения"
                            Profile -> "Профиль"
                            else -> stringResource(item.titleResId)
                        }
""",
    """                        val isSelected = if (isDiscoveryContext) {
                            when (visibleIndex) {
                                1 -> discoveryStartTab == 0
                                2 -> discoveryStartTab == 1
                                else -> selectedItemIndex == index
                            }
                        } else {
                            selectedItemIndex == index
                        }
                        val label = if (isDiscoveryContext) {
                            when (visibleIndex) {
                                0 -> "Главная"
                                1 -> "Лента"
                                2 -> "Сообщества"
                                else -> "Профиль"
                            }
                        } else {
                            when (item.route) {
                                YagodkaHome -> "Главная"
                                YagodkaSystems -> "Сервисы"
                                ConvoGraph -> "Сообщения"
                                Profile -> "Профиль"
                                else -> stringResource(item.titleResId)
                            }
                        }
""",
    "contextual bottom navigation labels"
)
patch(
    main,
    """                        NavigationBarItem(\n                            selected = selectedItemIndex == index,""",
    """                        NavigationBarItem(\n                            selected = isSelected,""",
    "contextual bottom navigation selection"
)
patch(
    main,
    """                            onClick = {
                                if (selectedItemIndex != index) {
""",
    """                            onClick = {
                                if (isDiscoveryContext && visibleIndex in 1..2) {
                                    val targetTab = visibleIndex - 1
                                    if (discoveryStartTab != targetTab) {
                                        discoveryStartTab = targetTab
                                    } else {
                                        tabReselected = tabReselected.toMutableMap().also {
                                            it[YagodkaDiscoveryHub] = true
                                        }
                                    }
                                } else if (selectedItemIndex != index) {
""",
    "contextual bottom navigation actions"
)
main_path = root / main
main_source = main_path.read_text(encoding="utf-8")

# The adaptive NavigationRail is appended after the bottom bar, and the profile
# placeholder uses the same icon expression. Select the middle matching icon block:
# profile placeholder (first), ordinary bottom navigation (second), navigation rail (last).
icon_pattern = re.compile(
    r"(?m)^([ \t]*)Icon\(\n"
    r"[ \t]*painter = painterResource\(\n"
    r"[ \t]*id = if \(selectedItemIndex == index\) item\.selectedIconResId\n"
    r"[ \t]*else item\.unselectedIconResId\n"
    r"[ \t]*\),\n"
    r"[ \t]*contentDescription = null\n"
    r"[ \t]*\)"
)
icon_matches = list(icon_pattern.finditer(main_source))
if len(icon_matches) < 2:
    raise RuntimeError(
        f"Expected profile and bottom navigation icon anchors, found {len(icon_matches)}"
    )
icon_match = icon_matches[1]
indent = re.match(r"[ \t]*", icon_match.group(0)).group(0)
icon_replacement = (
    f"{indent}Icon(\n"
    f"{indent}    painter = painterResource(\n"
    f"{indent}        id = if (isDiscoveryContext && visibleIndex == 2) {{\n"
    f"{indent}            item.selectedIconResId\n"
    f"{indent}        }} else if (isSelected) {{\n"
    f"{indent}            item.selectedIconResId\n"
    f"{indent}        }} else {{\n"
    f"{indent}            item.unselectedIconResId\n"
    f"{indent}        }}\n"
    f"{indent}    ),\n"
    f"{indent}    contentDescription = null\n"
    f"{indent})"
)
main_source = (
    main_source[:icon_match.start()]
    + icon_replacement
    + main_source[icon_match.end():]
)
main_path.write_text(main_source, encoding="utf-8")

patch(
    main,
    "                                    fontWeight = if (selectedItemIndex == index) FontWeight.Bold else FontWeight.Medium",
    "                                    fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Medium",
    "contextual bottom navigation label weight"
)

print("YAGODKA NEXT Home now matches the six-shortcut reference grid and opens the correct VK sections.")
