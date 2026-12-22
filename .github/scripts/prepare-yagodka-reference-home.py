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
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    HomeQuickTile(Modifier.weight(1f), "✉", "Сообщения", onOpenMessages)
                    HomeQuickTile(Modifier.weight(1f), "★", "Лента", onOpenFeed)
                    HomeQuickTile(Modifier.weight(1f), "♙", "Друзья", onOpenFriends)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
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
    'text = "Ягодка NEXT ♡",',
    "Home welcome banner title"
)
patch(
    home,
    'text = "Быстро переходи к диалогам, друзьям и своей странице. Главная использует данные аккаунта и не показывает выдуманную активность.",',
    'text = "Твоё пространство для общения, историй и музыки.",',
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
                modifier = Modifier
                    .fillMaxWidth()
                    .shadow(18.dp, RoundedCornerShape(24.dp), ambientColor = Color(0x66FF4DB8), spotColor = Color(0x55B03AE0)),
                color = Color.Transparent,
                shape = RoundedCornerShape(24.dp),
                border = androidx.compose.foundation.BorderStroke(
                    1.dp,
                    Color(0x29FF8CDC)
                ),
                shadowElevation = 0.dp
            ) {
                androidx.compose.foundation.layout.Box(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(24.dp))
                        .background(
                            Brush.linearGradient(
                                listOf(Color(0xFF5B1FA8), Color(0xFF8A2BE2), Color(0xFFC03AB8))
                            )
                        )
                ) {
                    mediaItems.firstOrNull()?.previewUrl?.let { imageUrl ->
                        AsyncImage(
                            model = imageUrl,
                            contentDescription = null,
                            modifier = Modifier
                                .align(androidx.compose.ui.Alignment.CenterEnd)
                                .padding(10.dp)
                                .size(width = 136.dp, height = 176.dp)
                                .clip(RoundedCornerShape(18.dp)),
                            contentScale = ContentScale.Crop
                        )
                    } ?: Box(
                        modifier = Modifier
                            .align(androidx.compose.ui.Alignment.CenterEnd)
                            .padding(10.dp)
                            .size(width = 136.dp, height = 176.dp)
                            .clip(RoundedCornerShape(18.dp))
                            .background(Color.White.copy(alpha = 0.06f))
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
close_count = home_source.count(close_anchor)
if close_count == 1:
    home_source = home_source.replace(close_anchor, close_replacement, 1)
else:
    # The canonical Home generator has several valid text/style variants.
    # Locate the final banner caption, then add the extra Box scope introduced
    # by the live-media hero without depending on its exact formatting.
    caption_marker = 'text = "Твоё пространство для общения, историй и музыки."'
    if home_source.count(caption_marker) != 1:
        raise RuntimeError(
            "Home banner subtitle anchor is missing or ambiguous: "
            f"{home_source.count(caption_marker)}"
        )
    caption_start = home_source.index(caption_marker)
    caption_end = home_source.find(")", caption_start)
    if caption_end < 0:
        raise RuntimeError("Home banner subtitle Text call is not closed")
    column_close = home_source.find("}", caption_end)
    if column_close < 0:
        raise RuntimeError("Home banner text Column closing brace is missing")
    # Surface -> Box -> Column adds one nesting level. Close the new Box
    # immediately after the existing text Column.
    home_source = (
        home_source[:column_close + 1]
        + "\n                }"
        + home_source[column_close + 1:]
    )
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
icon_imports = (
    "import androidx.compose.foundation.BorderStroke\n",
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.layout.Box\n",
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.draw.shadow\n",
    "import androidx.compose.foundation.shape.CircleShape\n",
    "import androidx.compose.ui.graphics.Brush\n",
    "import androidx.compose.foundation.Canvas\n",
    "import androidx.compose.foundation.layout.size\n",
    "import androidx.compose.ui.geometry.CornerRadius\n",
    "import androidx.compose.ui.geometry.Offset\n",
    "import androidx.compose.ui.geometry.Size\n",
    "import androidx.compose.ui.graphics.Path\n",
    "import androidx.compose.ui.graphics.StrokeCap\n",
    "import androidx.compose.ui.graphics.drawscope.Stroke\n",
)
package_match = re.search(r"(?m)^package[ \t]+[A-Za-z0-9_.]+[ \t]*$", home_source)
if package_match is None:
    raise RuntimeError("Home screen package declaration missing")
package_end = package_match.end()
for import_line in icon_imports:
    if import_line.strip() not in home_source:
        home_source = home_source[:package_end] + "\n" + import_line + home_source[package_end:]
        package_end += len(import_line) + 1
tile = """
@Composable
private fun HomeQuickTileIcon(marker: String) {
    val accent = MaterialTheme.colorScheme.primary
    val secondary = MaterialTheme.colorScheme.secondary
    Canvas(modifier = Modifier.size(28.dp).shadow(12.dp, CircleShape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))) {
        val w = size.width
        val h = size.height
        val stroke = 2.2.dp.toPx()
        val outline = Stroke(width = stroke, cap = StrokeCap.Round)
        drawCircle(
            color = secondary.copy(alpha = 0.12f),
            radius = w * 0.49f,
            center = Offset(w * 0.5f, h * 0.5f)
        )
        when (marker) {
            "✉" -> {
                drawRoundRect(accent, Offset(w * 0.12f, h * 0.22f), Size(w * 0.76f, h * 0.56f), CornerRadius(w * 0.08f), style = outline)
                drawLine(accent, Offset(w * 0.16f, h * 0.28f), Offset(w * 0.5f, h * 0.53f), stroke, StrokeCap.Round)
                drawLine(accent, Offset(w * 0.84f, h * 0.28f), Offset(w * 0.5f, h * 0.53f), stroke, StrokeCap.Round)
            }
            "★" -> {
                drawRoundRect(accent, Offset(w * 0.18f, h * 0.14f), Size(w * 0.64f, h * 0.72f), CornerRadius(w * 0.09f), style = outline)
                for (line in 0..2) {
                    val y = h * (0.36f + line * 0.17f)
                    drawLine(accent, Offset(w * 0.32f, y), Offset(w * 0.68f, y), stroke, StrokeCap.Round)
                }
            }
            "♙" -> {
                drawCircle(accent, radius = w * 0.14f, center = Offset(w * 0.5f, h * 0.30f), style = outline)
                drawArc(accent, 180f, 180f, false, Offset(w * 0.15f, h * 0.44f), Size(w * 0.7f, h * 0.5f), style = outline)
            }
            "♧" -> {
                drawLine(accent, Offset(w * 0.5f, h * 0.32f), Offset(w * 0.28f, h * 0.70f), stroke, StrokeCap.Round)
                drawLine(accent, Offset(w * 0.5f, h * 0.32f), Offset(w * 0.72f, h * 0.70f), stroke, StrokeCap.Round)
                drawLine(accent, Offset(w * 0.28f, h * 0.70f), Offset(w * 0.72f, h * 0.70f), stroke, StrokeCap.Round)
                drawCircle(accent, radius = w * 0.12f, center = Offset(w * 0.5f, h * 0.22f), style = outline)
                drawCircle(accent, radius = w * 0.12f, center = Offset(w * 0.22f, h * 0.70f), style = outline)
                drawCircle(accent, radius = w * 0.12f, center = Offset(w * 0.78f, h * 0.70f), style = outline)
            }
            "♫" -> {
                drawLine(accent, Offset(w * 0.62f, h * 0.18f), Offset(w * 0.62f, h * 0.67f), stroke, StrokeCap.Round)
                drawLine(accent, Offset(w * 0.62f, h * 0.18f), Offset(w * 0.87f, h * 0.13f), stroke, StrokeCap.Round)
                drawCircle(accent, radius = w * 0.12f, center = Offset(w * 0.43f, h * 0.73f))
                drawCircle(secondary, radius = w * 0.12f, center = Offset(w * 0.68f, h * 0.67f))
            }
            else -> {
                drawRoundRect(accent, Offset(w * 0.10f, h * 0.18f), Size(w * 0.80f, h * 0.64f), CornerRadius(w * 0.10f), style = outline)
                val play = Path().apply {
                    moveTo(w * 0.42f, h * 0.34f)
                    lineTo(w * 0.42f, h * 0.66f)
                    lineTo(w * 0.68f, h * 0.5f)
                    close()
                }
                drawPath(play, accent)
            }
        }
    }
}

@Composable
private fun HomeQuickTile(
    modifier: Modifier,
    marker: String,
    title: String,
    onClick: () -> Unit
) {
    Card(
        modifier = modifier
            .height(108.dp)
            .shadow(14.dp, RoundedCornerShape(18.dp), ambientColor = Color(0x55FF4DB8), spotColor = Color(0x40B03AE0)),
        onClick = onClick,
        shape = RoundedCornerShape(18.dp),
        border = BorderStroke(
            1.dp,
            Color(0x29FF8CDC)
        ),
        colors = CardDefaults.cardColors(
            containerColor = Color.White.copy(alpha = 0.035f)
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 8.dp)
    ) {
        Column(
            modifier = Modifier.fillMaxSize().padding(horizontal = 5.dp, vertical = 10.dp),
            horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            HomeQuickTileIcon(marker)
            Spacer(modifier = Modifier.height(6.dp))
            Text(
                text = title,
                color = MaterialTheme.colorScheme.onSurface,
                fontSize = 12.sp,
                fontWeight = FontWeight.SemiBold,
                letterSpacing = 0.1.sp,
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

# Some pinned snapshots already contain HomeQuickTile, but with the older
# text-glyph implementation. Install the dedicated vector icon helper too.
home_source = home_path.read_text(encoding="utf-8")
if "private fun HomeQuickTileIcon(" not in home_source:
    icon_helper = tile.split("@Composable\nprivate fun HomeQuickTile(")[0]
    tile_anchor = "@Composable\nprivate fun HomeQuickTile("
    if home_source.count(tile_anchor) != 1:
        raise RuntimeError("Existing HomeQuickTile declaration missing for icon helper")
    home_source = home_source.replace(tile_anchor, icon_helper + tile_anchor, 1)
    home_path.write_text(home_source, encoding="utf-8")



# Always replace the legacy HomeQuickTile implementation as well. Some pinned
# source snapshots already define HomeQuickTile, so adding only the icon helper
# leaves the old glyph/card UI in place and fails the approved reference.
home_source = home_path.read_text(encoding="utf-8")
tile_function = tile[tile.index("@Composable\nprivate fun HomeQuickTile("):]
tile_anchor = "@Composable\nprivate fun HomeQuickTile("
action_anchor = "@Composable\nprivate fun HomeActionCard("
tile_start = home_source.find(tile_anchor)
if tile_start < 0:
    raise RuntimeError("Could not locate the existing HomeQuickTile declaration for reference replacement")
# Find the end of this function by balancing its body braces. Do not use the
# next @Composable as a boundary: private data classes and parser functions
# may follow HomeQuickTile and must remain in the generated source file.
body_start = home_source.find("{", tile_start + len(tile_anchor))
if body_start < 0:
    raise RuntimeError("HomeQuickTile function body is missing")

depth = 0
in_string = False
in_char = False
escaped = False
line_comment = False
block_comment = False
tile_end = -1
position = body_start
while position < len(home_source):
    char = home_source[position]
    following = home_source[position + 1] if position + 1 < len(home_source) else ""
    if line_comment:
        if char == "\\n":
            line_comment = False
    elif block_comment:
        if char == "*" and following == "/":
            block_comment = False
            position += 1
    elif in_string or in_char:
        if escaped:
            escaped = False
        elif char == "\\\\":
            escaped = True
        elif in_string and char == '"':
            in_string = False
        elif in_char and char == "'":
            in_char = False
    elif char == "/" and following == "/":
        line_comment = True
        position += 1
    elif char == "/" and following == "*":
        block_comment = True
        position += 1
    elif char == '"':
        in_string = True
    elif char == "'":
        in_char = True
    elif char == "{":
        depth += 1
    elif char == "}":
        depth -= 1
        if depth == 0:
            tile_end = position + 1
            break
    position += 1

if tile_end < 0:
    raise RuntimeError("Could not find the matching end of HomeQuickTile")
home_source = home_source[:tile_start] + tile_function + home_source[tile_end:]
home_path.write_text(home_source, encoding="utf-8")

# The canonical Home screen is intentionally split from the VK data layer.
# This stage replaces only the HomeQuickTile composable; VK models and parsers
# are owned by the earlier app-level generator and are not declared in this file.
if "private fun HomeQuickTileIcon(" not in home_source:
    raise RuntimeError("Home vector icon helper missing after reference replacement")
if "private fun HomeQuickTile(" not in home_source:
    raise RuntimeError("Home quick tile missing after reference replacement")

# The canonical Home file also contains the live VK models and parsers appended
# by the earlier app-level generator. Keep them intact when replacing the tile.
required_live_symbols = (
    "private data class HomeFeedItem(",
    "private data class HomeCommunity(",
    "private data class HomeSearchResult(",
    "private data class HomeNotification(",
    "private data class HomeStory(",
    "private data class HomeMediaItem(",
    "private fun parseHomeFeed(",
    "private fun parseHomeCommunities(",
    "private fun parseHomeSearchResults(",
    "private fun parseHomeNotifications(",
    "private fun parseHomeStories(",
    "private fun parseHomeMedia("
)
missing_live_symbols = [symbol for symbol in required_live_symbols if symbol not in home_source]
if missing_live_symbols:
    raise RuntimeError(
        "Home reference replacement removed live VK declarations: "
        + ", ".join(missing_live_symbols)
    )

# Discovery and Media Hub initialTab parameters are installed earlier by
# prepare-yagodka-profile-navigation.py. Keep this stage focused on Home routing.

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
main_path = root / main
main_source = main_path.read_text(encoding="utf-8")

# Patch only the ordinary icon inside the first bottom NavigationBarItem.
# The profile avatar fallback is the first matching expression in that item;
# the regular tab icon is the second. NavigationRail is outside this block.
main_path = root / main
main_source = main_path.read_text(encoding="utf-8")
bottom_items_scope = main_source.find("visibleBottomIndexes.forEachIndexed { visibleIndex, index ->")
if bottom_items_scope < 0:
    raise RuntimeError("Could not locate contextual bottom-navigation item scope")
nav_item_start = main_source.find("NavigationBarItem(", bottom_items_scope)
if nav_item_start < 0:
    raise RuntimeError("Could not locate NavigationBarItem inside contextual bottom navigation")

# Find the matching closing parenthesis structurally. Earlier generators may
# legitimately change NavigationBarItem arguments, so a specific argument such
# as alwaysShowLabel is not a stable boundary.
open_paren = main_source.find("(", nav_item_start)
if open_paren < 0:
    raise RuntimeError("Could not locate NavigationBarItem opening parenthesis")

depth = 0
in_string = False
escaped = False
nav_item_end = -1
for position in range(open_paren, len(main_source)):
    char = main_source[position]
    if in_string:
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == '"':
            in_string = False
        continue
    if char == '"':
        in_string = True
    elif char == "(":
        depth += 1
    elif char == ")":
        depth -= 1
        if depth == 0:
            nav_item_end = position + 1
            break

if nav_item_end < 0:
    raise RuntimeError("Could not find matching end of bottom NavigationBarItem")

nav_item_source = main_source[nav_item_start:nav_item_end]
selected_anchor = "selected = selectedItemIndex == index"
if nav_item_source.count(selected_anchor) != 1:
    raise RuntimeError("Could not locate selected state in contextual bottom-navigation item")
nav_item_source = nav_item_source.replace(
    selected_anchor,
    "selected = if (isDiscoveryContext && visibleIndex in 1..2) visibleIndex == discoveryStartTab + 1 else selectedItemIndex == index",
    1
)
click_pattern = re.compile(
    r"onClick\s*=\s*\{\s*if\s*\(selectedItemIndex\s*!=\s*index\)\s*\{",
    re.MULTILINE
)
click_replacement = """onClick = {
                            if (isDiscoveryContext && visibleIndex in 1..2) {
                                val targetTab = visibleIndex - 1
                                if (discoveryStartTab != targetTab) {
                                    discoveryStartTab = targetTab
                                } else {
                                    tabReselected = tabReselected.toMutableMap().also {
                                        it[YagodkaDiscoveryHub] = true
                                    }
                                }
                            } else if (selectedItemIndex != index) {"""
nav_item_source, click_count = click_pattern.subn(click_replacement, nav_item_source, count=1)
if click_count != 1:
    raise RuntimeError("Could not locate click action in contextual bottom-navigation item")
icon_expression = re.compile(
    r"id\s*=\s*if\s*\(selectedItemIndex\s*==\s*index\)\s*"
    r"item\.selectedIconResId\s*else\s*item\.unselectedIconResId",
    re.MULTILINE
)
# Earlier profile generators may keep, replace or remove the avatar fallback.
# The ordinary tab icon is consistently the last matching icon expression
# inside this NavigationBarItem, so select it without depending on avatar UI.
icon_matches = list(icon_expression.finditer(nav_item_source))
if icon_matches:
    # The pinned app and newer visual generators may express the tab icon
    # through different Compose APIs. When the legacy painterResource form is
    # present, keep its selected/unselected assets in sync with Discovery.
    # Otherwise NavigationBarItem's selected state remains authoritative and
    # the existing icon expression is left untouched.
    icon_match = icon_matches[-1]
    icon_replacement = (
        "id = if (isDiscoveryContext && visibleIndex == 2) {\n"
        "                                            item.selectedIconResId\n"
        "                                        } else if (selectedItemIndex == index) {\n"
        "                                            item.selectedIconResId\n"
        "                                        } else {\n"
        "                                            item.unselectedIconResId\n"
        "                                        }"
    )
    nav_item_source = (
        nav_item_source[:icon_match.start()]
        + icon_replacement
        + nav_item_source[icon_match.end():]
    )
main_source = (
    main_source[:nav_item_start]
    + nav_item_source
    + main_source[nav_item_end:]
)
# The replacement changes the block length. Refresh its end offset before
# applying the scoped label-style edit below; otherwise the second splice
# truncates the NavigationBarItem and corrupts the generated Kotlin source.
nav_item_end = nav_item_start + len(nav_item_source)
main_path.write_text(main_source, encoding="utf-8")

label_weight_old = "                                    fontWeight = if (selectedItemIndex == index) FontWeight.Bold else FontWeight.Medium"
label_weight_new = "                                    fontWeight = if ((isDiscoveryContext && visibleIndex in 1..2 && visibleIndex == discoveryStartTab + 1) || (!isDiscoveryContext && selectedItemIndex == index)) FontWeight.Bold else FontWeight.Medium"
# Scope the label-weight edit to the exact NavigationBarItem already located
# inside visibleBottomIndexes.forEachIndexed. A global first-match replacement
# can hit a different navigation surface and leak loop-local variables.
if nav_item_source.count(label_weight_old) != 1:
    raise RuntimeError(
        "Contextual bottom NavigationBarItem: expected one label-weight anchor, "
        f"found {nav_item_source.count(label_weight_old)}"
    )
nav_item_source = nav_item_source.replace(label_weight_old, label_weight_new, 1)
main_source = (
    main_source[:nav_item_start]
    + nav_item_source
    + main_source[nav_item_end:]
)
main_path.write_text(main_source, encoding="utf-8")

print("YAGODKA NEXT Home now matches the six-shortcut reference grid and opens the correct VK sections.")
