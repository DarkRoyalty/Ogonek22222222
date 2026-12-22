#!/usr/bin/env python3
"""Finish the YAGODKA NEXT Home feed, service catalog, drawer and settings routing."""
from pathlib import Path
import re
import shutil
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative):
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Required generated source is missing: {relative}")
    return path.read_text(encoding="utf-8")


def write(relative, source):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


def replace_once(source, old, new, label):
    count = source.count(old)
    if count == 0 and new in source:
        return source
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)


def ensure_import(source, line, anchor):
    if line not in source:
        if source.count(anchor) != 1:
            raise RuntimeError(f"Import anchor missing for {line.strip()}")
        source = source.replace(anchor, anchor + line, 1)
    return source


def matching_brace(source, opening):
    depth = 0
    in_string = False
    in_char = False
    escaped = False
    line_comment = False
    block_comment = False
    i = opening
    while i < len(source):
        ch = source[i]
        nxt = source[i + 1] if i + 1 < len(source) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
        elif block_comment:
            if ch == "*" and nxt == "/":
                block_comment = False
                i += 1
        elif in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif in_char:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == "'":
                in_char = False
        elif ch == "/" and nxt == "/":
            line_comment = True
            i += 1
        elif ch == "/" and nxt == "*":
            block_comment = True
            i += 1
        elif ch == '"':
            in_string = True
        elif ch == "'":
            in_char = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise RuntimeError("Unbalanced Kotlin block while applying Home layout")


def remove_item_containing(source, marker):
    at = source.find(marker)
    if at < 0:
        return source
    start = source.rfind("        item {", 0, at)
    if start < 0:
        raise RuntimeError(f"Could not find LazyColumn item for {marker!r}")
    opening = source.find("{", start)
    end = matching_brace(source, opening)
    return source[:start] + source[end + 1:]


def extract_item_containing(source, marker):
    at = source.find(marker)
    if at < 0:
        return source, None
    start = source.rfind("        item {", 0, at)
    if start < 0:
        raise RuntimeError(f"Could not find LazyColumn item for {marker!r}")
    opening = source.find("{", start)
    end = matching_brace(source, opening)
    return source[:start] + source[end + 1:], source[start:end + 1]


# Keep the existing Systems Hub implementation as the local tools/system screen.
systems_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
tools_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt"
tools_source = read(systems_path)
tools_source = tools_source.replace("fun YagodkaSystemsScreen()", "fun YagodkaToolsScreen()", 1)
tools_source = tools_source.replace('Text("Сервисы", style = MaterialTheme.typography.headlineMedium', 'Text("Инструменты Ягодка NEXT", style = MaterialTheme.typography.headlineMedium', 1)
for moved_or_unsupported in ("Поиск и сканер", "Разделы VK", "VK Pay", "Мини-приложения", "Медиатека VK"):
    tools_source = remove_item_containing(tools_source, moved_or_unsupported)
write(tools_path, tools_source)

# Services now contains only destinations with real in-app handlers.
services = r'''package dev.meloda.fast.presentation

import androidx.compose.foundation.background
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import dev.meloda.fast.friends.navigation.Friends
import dev.meloda.fast.ui.theme.LocalNavController
import dev.meloda.fast.ui.theme.LocalUser
import dev.meloda.fast.navigation.YagodkaDiscoveryHub

private val ServicesText = Color(0xFFF9F2F8)
private val ServicesMuted = Color(0xFFC9B8C7)

private data class YagodkaServiceTile(
    val title: String,
    val marker: String,
    val start: Color,
    val end: Color,
    val onClick: (() -> Unit)? = null,
    val round: Boolean = false
)

@Composable
fun YagodkaSystemsScreen(
    onOpenSettings: () -> Unit = {}
) {
    val navController = LocalNavController.current
    val user = LocalUser.current
    val tiles = listOf(
        YagodkaServiceTile("Друзья", "♟", Color(0xFFFF654D), Color(0xFFE63C55), {
            navController?.navigate(Friends)
        }),
        YagodkaServiceTile("Сообщества", "♙", Color(0xFFFFA43B), Color(0xFFE87524), {
            navController?.navigate(YagodkaDiscoveryHub)
        }),
        YagodkaServiceTile("Музыка", "♫", Color(0xFFFF58B8), Color(0xFF873CEB), {
            navController?.navigate("yagodka_music")
        }),
        YagodkaServiceTile("Видео", "▶", Color(0xFFFF4B58), Color(0xFF416BEE), {
            navController?.navigate("yagodka_video_studio")
        }),
        YagodkaServiceTile("Настройки", "⚙", Color(0xFF718AAE), Color(0xFF465D7E), onOpenSettings),
        YagodkaServiceTile("Ещё", "›", Color(0xFF302637), Color(0xFF1C1521), null, round = true)
    )

    Column(
        modifier = Modifier.fillMaxSize()
            .background(
                Brush.radialGradient(
                    colors = listOf(Color(0x553E1735), Color(0xFF0E0810), Color(0xFF0E0810)),
                    radius = 1050f
                )
            )
            .statusBarsPadding()
            .padding(horizontal = 16.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(top = 10.dp, bottom = 24.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(11.dp)
        ) {
            Surface(
                modifier = Modifier.size(36.dp),
                shape = CircleShape,
                color = Color(0xFF342033)
            ) {
                if (!user?.photo200.isNullOrBlank() || !user?.photo100.isNullOrBlank()) {
                    AsyncImage(
                        model = user?.photo200?.takeIf { it.isNotBlank() } ?: user?.photo100,
                        contentDescription = "Аватар профиля",
                        modifier = Modifier.fillMaxSize().clip(CircleShape)
                    )
                } else {
                    Box(contentAlignment = Alignment.Center) {
                        Text(
                            user?.fullName?.firstOrNull()?.uppercase() ?: "Я",
                            color = Color.White,
                            fontWeight = FontWeight.Bold,
                            fontSize = 15.sp
                        )
                    }
                }
            }
            Text(
                "Меню",
                modifier = Modifier.weight(1f),
                color = Color.White,
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
            Text("ⓘ", color = ServicesMuted, fontSize = 22.sp, fontWeight = FontWeight.Medium)
            Text("⋯", color = ServicesText, fontSize = 25.sp, modifier = Modifier.padding(start = 8.dp))
        }

        LazyVerticalGrid(
            columns = GridCells.Fixed(4),
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(top = 4.dp, bottom = 24.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalArrangement = Arrangement.spacedBy(22.dp)
        ) {
            items(tiles) { tile ->
                Column(
                    modifier = Modifier.fillMaxWidth()
                        .clickable(enabled = tile.onClick != null) { tile.onClick?.invoke() },
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Box(
                        modifier = Modifier.size(68.dp)
                            .clip(if (tile.round) CircleShape else RoundedCornerShape(19.dp))
                            .background(Brush.linearGradient(listOf(tile.start, tile.end))),
                        contentAlignment = Alignment.Center
                    ) {
                        Text(
                            tile.marker,
                            color = Color.White,
                            fontSize = if (tile.round) 31.sp else 30.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                    Text(
                        tile.title,
                        color = ServicesText,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Medium,
                        maxLines = 1
                    )
                }
            }
        }
    }
}
'''

write(systems_path, services)

# MainScreen: register tools, Music and the existing local Video Studio destinations.
main_path = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main = read(main_path)
voice_route = '''                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(onClose = { navController.popBackStack() })
                        }'''
if voice_route in main and 'composable("yagodka_tools")' not in main:
    main = main.replace(voice_route, voice_route + '''
                        composable("yagodka_tools") {
                            YagodkaToolsScreen()
                        }
                        composable("yagodka_music") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 2)
                        }
                        composable("yagodka_video_studio") {
                            YagodkaVideoStudioScreen()
                        }''', 1)
elif 'composable("yagodka_tools")' not in main:
    raise RuntimeError("MainScreen route insertion anchor for Yagodka tools was not found")

old_services_call = '''                            YagodkaSystemsScreen()'''
new_services_call = '''                            YagodkaSystemsScreen(
                                onOpenSettings = onSettingsButtonClicked
                            )'''
main = replace_once(main, old_services_call, new_services_call, "Services screen callbacks")

# Do not duplicate Home/Friends in the secondary drawer; the five bottom tabs own them.
main = main.replace('''                            Friends -> "Друзья"
                            YagodkaHome -> "Главная"''', '''                            Friends -> null
                            YagodkaHome -> null''')

drawer_start = main.find('''                    NavigationDrawerItem(
                        label = { Text("Медиа"''')
drawer_end = main.find('''                }
                HorizontalDivider(color = Color(0x1FFFFFFF)''', drawer_start)
if drawer_start < 0 or drawer_end < 0:
    raise RuntimeError("Secondary drawer replacement anchors were not found")
drawer_items = r'''                    YagodkaDrawerAction("Уведомления", "◉") {
                        scope.launch {
                            drawerState.close()
                            discoveryStartTab = 2
                            navController.navigate(YagodkaDiscoveryHub) { launchSingleTop = true }
                        }
                    }
                    YagodkaDrawerAction("Музыка", "♫") {
                        scope.launch {
                            drawerState.close()
                            navController.navigate("yagodka_music") { launchSingleTop = true }
                        }
                    }
                    YagodkaDrawerAction("Видео", "▶") {
                        scope.launch {
                            drawerState.close()
                            navController.navigate("yagodka_video_studio") { launchSingleTop = true }
                        }
                    }
                    YagodkaDrawerAction("Избранное", "☆") {
                        scope.launch {
                            drawerState.close()
                            navController.navigate("yagodka_tools") { launchSingleTop = true }
                        }
                    }
                    YagodkaDrawerAction("QR-инструменты", "▦") {
                        scope.launch {
                            drawerState.close()
                            navController.navigate("yagodka_tools") { launchSingleTop = true }
                        }
                    }
                    YagodkaDrawerAction("Разделы VK", "▤") {
                        scope.launch {
                            drawerState.close()
                            discoveryStartTab = 1
                            navController.navigate(YagodkaDiscoveryHub) { launchSingleTop = true }
                        }
                    }
                    YagodkaDrawerAction("Настройки Ягодка NEXT", "⚙") {
                        scope.launch {
                            drawerState.close()
                            onSettingsButtonClicked()
                        }
                    }
'''
main = main[:drawer_start] + drawer_items + main[drawer_end:]

if "private fun YagodkaDrawerAction(" not in main:
    anchor = "@OptIn(ExperimentalHazeMaterialsApi::class)\n@Composable\nfun MainScreen("
    helper = r'''
@Composable
private fun YagodkaDrawerAction(title: String, marker: String, onClick: () -> Unit) {
    NavigationDrawerItem(
        label = { Text(title, color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Medium) },
        selected = false,
        onClick = onClick,
        icon = { Text(marker, color = Color(0xFFFF8CDC), fontSize = 20.sp) },
        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)),
        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
            selectedContainerColor = Color(0x2EFF4DB8),
            selectedTextColor = Color.White,
            unselectedTextColor = Color.White
        )
    )
}

'''
    if anchor not in main:
        raise RuntimeError("MainScreen drawer helper insertion anchor missing")
    main = main.replace(anchor, helper + anchor, 1)

main = main.replace("Akane VK · akane132", "Ягодка NEXT · Твоё пространство")
main = main.replace('''                    Text(
                        "Ягодка NEXT · Твоё пространство",
                        modifier = Modifier.weight(1f).padding(start = 10.dp),
                        color = Color(0xFFB8A8C2),
                        fontSize = 12.sp
                    )''', '''                    Text(
                        "Ягодка NEXT · Твоё пространство",
                        modifier = Modifier.weight(1f).padding(start = 10.dp),
                        color = Color(0xFFB8A8C2),
                        fontSize = 12.sp
                    )
                    Text(
                        "✎",
                        modifier = Modifier.clickable(onClick = onSettingsButtonClicked).padding(horizontal = 8.dp),
                        color = Color(0xFFFF8CDC),
                        fontSize = 18.sp
                    )''')
main = ensure_import(main, "import androidx.compose.foundation.clickable\n", "import androidx.compose.foundation.background\n")
write(main_path, main)

# Add moved tools to the matching Settings groups, only when an equivalent row is absent.
settings_path = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
settings = read(settings_path)
settings_insert_parts = []
if 'Text("Органайзер бесед")' not in settings and '"Органайзер бесед"' not in settings:
    settings_insert_parts.append("""            item {
                YagodkaSettingsToolsGroup("Сообщения", listOf("Органайзер бесед")) {
                    navController?.navigate("yagodka_tools")
                }
            }
""")
if 'Text("Приватность")' not in settings and 'listOf("Приватность")' not in settings:
    settings_insert_parts.append("""            item {
                YagodkaSettingsToolsGroup("Приватность и уведомления", listOf("Приватность")) {
                    navController?.navigate("yagodka_tools")
                }
            }
""")
system_rows = []
if '"Хранилище и загрузки"' not in settings:
    system_rows.append("Хранилище и загрузки")
if '"Резервная копия"' not in settings:
    system_rows.append("Резервная копия")
if system_rows:
    system_labels = ", ".join('"' + label + '"' for label in system_rows)
    settings_insert_parts.append("""            item {
                YagodkaSettingsToolsGroup("Система", listOf(__ROWS__)) {
                    navController?.navigate("yagodka_tools")
                }
            }
""".replace("__ROWS__", system_labels))
settings_insert = "".join(settings_insert_parts)
if settings_insert:
    anchor = settings.find("if (visibleSections.isEmpty())")
    if anchor < 0:
        spacer_anchor = settings.find("Spacer(modifier = Modifier.navigationBarsPadding())")
        if spacer_anchor >= 0:
            anchor = settings.rfind("            item {", 0, spacer_anchor)
        else:
            visible_items = settings.find("items(items = visibleSections)")
            if visible_items >= 0:
                lambda_marker = settings.find("{ section ->", visible_items)
                block_open = settings.find("{", lambda_marker)
                anchor = matching_brace(settings, block_open) + 1
            else:
                lazy_start = settings.find("LazyColumn(")
                lazy_open = settings.find("{", lazy_start)
                if lazy_start < 0 or lazy_open < 0:
                    raise RuntimeError("Settings LazyColumn insertion anchor was not found")
                anchor = lazy_open + 1
    settings = settings[:anchor] + settings_insert + settings[anchor:]
if "private fun YagodkaSettingsToolsGroup(" not in settings:
    settings += r'''

@OptIn(androidx.compose.foundation.ExperimentalFoundationApi::class)
@Composable
private fun YagodkaSettingsToolsGroup(title: String, rows: List<String>, onClick: () -> Unit) {
    Column(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Text(title, modifier = Modifier.padding(start = 4.dp), color = SettingsReferencePalette.Accent,
            fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(18.dp),
            color = SettingsReferencePalette.Card,
            border = BorderStroke(1.dp, Color(0x29FF8CDC))
        ) {
            Column {
                rows.forEachIndexed { index, label ->
                    Row(
                        modifier = Modifier.fillMaxWidth().combinedClickable(onClick = onClick)
                            .padding(horizontal = 16.dp, vertical = 14.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(label, modifier = Modifier.weight(1f), color = SettingsReferencePalette.PrimaryText,
                            fontSize = 14.sp, fontWeight = FontWeight.Medium)
                        Text("›", color = SettingsReferencePalette.Accent, fontSize = 22.sp)
                    }
                    if (index != rows.lastIndex) HorizontalDivider(color = SettingsReferencePalette.Divider)
                }
            }
        }
    }
}
'''
write(settings_path, settings)

# Media Hub child jobs are tied to the screen lifecycle and explicitly cancelled on disposal.
media_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
media = read(media_path)
old_scope = "    val scope = rememberCoroutineScope()"
new_scope = '''    val compositionScope = rememberCoroutineScope()
    val mediaJob = remember(compositionScope) {
        kotlinx.coroutines.SupervisorJob(compositionScope.coroutineContext[kotlinx.coroutines.Job])
    }
    val scope = remember(compositionScope, mediaJob) {
        kotlinx.coroutines.CoroutineScope(compositionScope.coroutineContext + mediaJob)
    }
    androidx.compose.runtime.DisposableEffect(mediaJob) {
        onDispose { mediaJob.cancel() }
    }'''
if old_scope in media:
    media = replace_once(media, old_scope, new_scope, "Media Hub lifecycle scope")

if "import androidx.compose.foundation.layout.statusBarsPadding\n" not in media:
    media = ensure_import(media, "import androidx.compose.foundation.layout.statusBarsPadding\n", "import androidx.compose.foundation.layout.padding\n")
media = media.replace("Column(Modifier.fillMaxSize()) {", "Column(Modifier.fillMaxSize().statusBarsPadding().padding(top = 28.dp)) {", 1)
if "import androidx.compose.runtime.DisposableEffect\n" not in media:
    media = ensure_import(media, "import androidx.compose.runtime.DisposableEffect\n", "import androidx.compose.runtime.Composable\n")
if "import androidx.compose.runtime.rememberCoroutineScope\n" not in media:
    media = ensure_import(media, "import androidx.compose.runtime.rememberCoroutineScope\n", "import androidx.compose.runtime.remember\n")
write(media_path, media)

# Remove stale Akane branding from generated app sources and repository generators.
repo_root = Path(__file__).resolve().parents[2]
brand_roots = (root / "app", root / "feature", root / "core", repo_root / ".github" / "scripts", repo_root / ".github" / "workflows")
for base in brand_roots:
    if not base.exists():
        continue
    for file in base.rglob("*"):
        if not file.is_file() or file.suffix.lower() not in {".kt", ".xml", ".py", ".kts", ".md", ".yml", ".yaml"}:
            continue
        try:
            value = file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        updated = value.replace("Akane VK", "Ягодка NEXT").replace("AKANE VK", "YAGODKA NEXT")
        if updated != value:
            file.write_text(updated, encoding="utf-8")



# Build VK-style post cards from fields already returned by newsfeed.get.
home_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home = read("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt")
# Keep the floating menu clear of status bars and the Home greeting.
home_top_anchor = "contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp)"
home_top_replacement = "contentPadding = PaddingValues(start = 18.dp, top = 42.dp, end = 18.dp, bottom = 18.dp)"
if home_top_anchor in home:
    home = replace_once(home, home_top_anchor, home_top_replacement, "Home top inset")
# The account identity is already shown in the greeting and live-avatar banner.
home = remove_item_containing(home, "ТВОЙ АККАУНТ")

# Stories use the same YAGODKA gradient ring as profile avatars.
story_modifier_old = """                                modifier = Modifier
                                    .size(62.dp)
                                    .clip(CircleShape),"""
story_modifier_new = """                                modifier = Modifier
                                    .size(60.dp)
                                    .shadow(12.dp, CircleShape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73B03AE0))
                                    .border(2.5.dp, Brush.sweepGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9), Color(0xFFFF4DB8))), CircleShape)
                                    .padding(2.5.dp)
                                    .clip(CircleShape),"""
if story_modifier_old in home:
    home = replace_once(home, story_modifier_old, story_modifier_new, "Home story gradient ring")

# Move the real VK story strip directly below the Home welcome/header and before the feed.
home, stories_item = extract_item_containing(home, 'text = "ИСТОРИИ"')
if stories_item is not None:
    stories_item = stories_item.replace('text = "ИСТОРИИ"', 'text = "Истории"')
    feed_header = home.find('text = "ЛЕНТА VK"')
    if feed_header < 0:
        raise RuntimeError("Home VK feed header was not found for story placement")
    feed_header_start = home.rfind("        item {", 0, feed_header)
    home = home[:feed_header_start] + stories_item + "\n\n" + home[feed_header_start:]


home = ensure_import(home, "import android.text.format.DateUtils\n", "package dev.meloda.yagodka.home\n")
home = ensure_import(home, "import androidx.compose.foundation.border\n", "import androidx.compose.foundation.clickable\n")
home = ensure_import(home, "import androidx.compose.foundation.layout.aspectRatio\n", "import androidx.compose.foundation.layout.Arrangement\n")
home = ensure_import(home, "import androidx.compose.ui.draw.shadow\n", "import androidx.compose.ui.draw.clip\n")

model_pattern = re.compile(r"private data class HomeFeedItem\(.*?\n\)\n\nprivate data class HomeCommunity", re.S)
model_replacement = """private data class HomeFeedItem(
    val key: String,
    val author: String,
    val authorAvatarUrl: String?,
    val text: String,
    val publishedAt: Long?,
    val imageUrls: List<String>,
    val likes: Long,
    val comments: Long,
    val reposts: Long,
    val views: Long
)

private data class HomeCommunity"""
home, model_count = model_pattern.subn(model_replacement, home, count=1)
if model_count != 1:
    raise RuntimeError("HomeFeedItem model was not found for the VK post-card upgrade")

parser_pattern = re.compile(r"private fun parseHomeFeed\(payload: Map<String, Any\?>\): List<HomeFeedItem> \{.*?\n\}\n\nprivate fun parseHomeCommunities", re.S)
parser_replacement = r'''private fun parseHomeFeed(payload: Map<String, Any?>): List<HomeFeedItem> {
    val profiles = (payload["profiles"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { profile ->
            val id = (profile["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val name = listOfNotNull(profile["first_name"] as? String, profile["last_name"] as? String)
                .joinToString(" ").ifBlank { "Пользователь VK" }
            id to (name to (profile["photo_100"] as? String))
        }.toMap()

    val groups = (payload["groups"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { group ->
            val id = (group["id"] as? Number)?.toLong() ?: return@mapNotNull null
            (-id) to ((group["name"] as? String ?: "Сообщество VK") to (group["photo_100"] as? String))
        }.toMap()

    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { item ->
            val sourceId = (item["source_id"] as? Number)?.toLong() ?: return@mapNotNull null
            val postId = (item["post_id"] as? Number)?.toLong()
                ?: (item["id"] as? Number)?.toLong()
                ?: return@mapNotNull null
            val author = if (sourceId < 0L) groups[sourceId] else profiles[sourceId]
            val attachments = (item["attachments"] as? List<*>).orEmpty()
            val images = attachments.mapNotNull { raw ->
                val attachment = raw as? Map<*, *> ?: return@mapNotNull null
                val photo = attachment["photo"] as? Map<*, *> ?: return@mapNotNull null
                (photo["sizes"] as? List<*>).orEmpty()
                    .mapNotNull { it as? Map<*, *> }
                    .maxByOrNull { (it["width"] as? Number)?.toInt() ?: 0 }
                    ?.get("url") as? String
            }.distinct().take(9)
            val metric: (String) -> Long = { key ->
                ((item[key] as? Map<*, *>)?.get("count") as? Number)?.toLong() ?: 0L
            }
            HomeFeedItem(
                key = sourceId.toString() + "_" + postId,
                author = author?.first ?: if (sourceId < 0L) "Сообщество VK" else "Пользователь VK",
                authorAvatarUrl = author?.second,
                text = item["text"] as? String ?: "",
                publishedAt = (item["date"] as? Number)?.toLong(),
                imageUrls = images,
                likes = metric("likes"),
                comments = metric("comments"),
                reposts = metric("reposts"),
                views = metric("views")
            )
        }
}

private fun parseHomeCommunities'''
home, parser_count = parser_pattern.subn(parser_replacement, home, count=1)
if parser_count != 1:
    raise RuntimeError("Home feed parser was not found for the VK post-card upgrade")

feed_pattern = re.compile(r"        items\(feedItems, key = \{ it\.key \}\) \{ post ->.*?\n        \}\n", re.S)
home, feed_count = feed_pattern.subn("""        items(feedItems, key = { it.key }) { post ->
            HomePostCard(post)
        }
""", home, count=1)
if feed_count != 1:
    raise RuntimeError("Home feed card list was not found")

# The catalog and join handlers already exist in NewsfeedService and are reused unchanged.
if "var recommendedAuthors by remember" not in home:
    state_anchor = "    var myGroups by remember { mutableStateOf<List<HomeCommunity>>(emptyList()) }"
    state_insert = state_anchor + """
    var recommendedAuthors by remember { mutableStateOf<List<HomeAuthorRecommendation>>(emptyList()) }
    var hideRecommendedAuthors by remember { mutableStateOf(false) }
    var joiningAuthorId by remember { mutableStateOf<Long?>(null) }"""
    home = replace_once(home, state_anchor, state_insert, "Home recommendation state")

recommendation_load_anchor = "        myGroups = groupsAttempt.getOrDefault(emptyList())"
recommendation_load_insert = recommendation_load_anchor + """

        val recommendationsAttempt = runCatching {
            newsfeedService.getCommunityCatalogInfo(
                mapOf("extended" to "1", "subcategories" to "1")
            ).successOrElse { failure ->
                throw IllegalStateException(failure.toString())
            }.requireResponse()
        }
        recommendedAuthors = parseHomeAuthorRecommendations(
            recommendationsAttempt.getOrDefault(emptyMap())
        )"""
if recommendation_load_anchor in home and "parseHomeAuthorRecommendations(" not in home:
    home = home.replace(recommendation_load_anchor, recommendation_load_insert, 1)

join_effect = """    LaunchedEffect(joiningAuthorId) {
        val targetId = joiningAuthorId ?: return@LaunchedEffect
        runCatching {
            newsfeedService.joinCommunity(mapOf("group_id" to targetId.toString()))
                .successOrElse { failure -> throw IllegalStateException(failure.toString()) }
                .requireResponse()
        }.onSuccess {
            recommendedAuthors = recommendedAuthors.map { item ->
                if (item.id == targetId) item.copy(isMember = true) else item
            }
        }
        joiningAuthorId = null
    }

"""
if "LaunchedEffect(joiningAuthorId)" not in home:
    lazy_column_start = home.find("    LazyColumn(")
    if lazy_column_start < 0:
        raise RuntimeError("Home recommendation LazyColumn insertion point could not be found")
    home = home[:lazy_column_start] + join_effect + home[lazy_column_start:]

# Replace any old joined-communities shelf and place recommendations immediately after VK posts.
recommendation_block = r'''        if (recommendedAuthors.isNotEmpty() && !hideRecommendedAuthors) {
            item {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
                ) {
                    Text("Авторы для вас", color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.Bold,
                        modifier = Modifier.weight(1f))
                    Text("×", color = YagodkaMuted, fontSize = 22.sp,
                        modifier = Modifier.clickable { hideRecommendedAuthors = true })
                }
            }
            item {
                LazyRow(
                    contentPadding = PaddingValues(horizontal = 16.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    items(recommendedAuthors, key = { it.id }) { author ->
                        Card(
                            modifier = Modifier.width(206.dp),
                            shape = RoundedCornerShape(18.dp),
                            colors = CardDefaults.cardColors(containerColor = Color(0x08FFFFFF)),
                            border = BorderStroke(1.dp, Color(0x29FF8CDC))
                        ) {
                            Column(
                                modifier = Modifier.padding(13.dp),
                                verticalArrangement = Arrangement.spacedBy(7.dp)
                            ) {
                                if (!author.photoUrl.isNullOrBlank()) {
                                    AsyncImage(
                                        model = author.photoUrl,
                                        contentDescription = author.name,
                                        modifier = Modifier.size(76.dp).clip(RoundedCornerShape(16.dp)),
                                        contentScale = ContentScale.Crop
                                    )
                                } else {
                                    Box(
                                        modifier = Modifier.size(76.dp).clip(RoundedCornerShape(16.dp))
                                            .background(Color(0x22FF4DB8)),
                                        contentAlignment = androidx.compose.ui.Alignment.Center
                                    ) {
                                        Text(author.name.firstOrNull()?.uppercase() ?: "VK",
                                            color = Color.White, fontSize = 23.sp, fontWeight = FontWeight.Bold)
                                    }
                                }
                                Text(author.name, color = Color.White, fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold, maxLines = 1)
                                Text(author.subtitle, color = YagodkaMuted, fontSize = 12.sp, maxLines = 2)
                                Text(author.membersLabel, color = YagodkaMuted, fontSize = 11.sp)
                                Button(
                                    onClick = { joiningAuthorId = author.id },
                                    enabled = !author.isMember && joiningAuthorId == null,
                                    modifier = Modifier.fillMaxWidth(),
                                    shape = RoundedCornerShape(14.dp)
                                ) {
                                    Text(if (author.isMember) "Вы подписаны" else "Подписаться")
                                }
                            }
                        }
                    }
                }
            }
        }

'''
if "Авторы для вас" not in home:
    community_marker = 'text = "МОИ СООБЩЕСТВА"'
    if community_marker in home:
        home = remove_item_containing(home, community_marker)
        home = remove_item_containing(home, "Список сообществ пока пуст")
        my_groups_start = home.find("items(myGroups, key = { it.id })")
        if my_groups_start >= 0:
            lambda_marker = home.find("{ community ->", my_groups_start)
            if lambda_marker >= 0:
                block_open = home.find("{", lambda_marker)
                block_end = matching_brace(home, block_open)
                home = home[:my_groups_start] + home[block_end + 1:]
    feed_items_start = home.find("items(feedItems, key = { it.key }) { post ->")
    if feed_items_start < 0:
        raise RuntimeError("Home feed item list was not found for author recommendations")
    lambda_marker = home.find("{ post ->", feed_items_start)
    block_open = home.find("{", lambda_marker)
    block_end = matching_brace(home, block_open)
    insert_at = block_end + 1
    home = home[:insert_at] + "\n\n" + recommendation_block + home[insert_at:]

# Add the catalog model/parser before the existing communities parser.
if "private data class HomeAuthorRecommendation(" not in home:
    author_helpers = r'''

private data class HomeAuthorRecommendation(
    val id: Long,
    val name: String,
    val subtitle: String,
    val photoUrl: String?,
    val membersLabel: String,
    val isMember: Boolean
)

private fun parseHomeAuthorRecommendations(payload: Map<String, Any?>): List<HomeAuthorRecommendation> {
    return (payload["categories"] as? List<*>).orEmpty()
        .flatMap { rawCategory ->
            val category = rawCategory as? Map<*, *> ?: return@flatMap emptyList()
            val categoryName = category["name"] as? String ?: "Сообщество VK"
            (category["page_previews"] as? List<*>).orEmpty().mapNotNull { rawItem ->
                val item = rawItem as? Map<*, *> ?: return@mapNotNull null
                val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
                val name = (item["name"] as? String).orEmpty().ifBlank { "Сообщество VK" }
                val activity = (item["activity"] as? String).orEmpty().ifBlank { categoryName }
                val members = (item["members_count"] as? Number)?.toLong()
                HomeAuthorRecommendation(
                    id = id,
                    name = name,
                    subtitle = activity,
                    photoUrl = item["photo_100"] as? String,
                    membersLabel = members?.let { it.toString() + " участников" } ?: "Сообщество VK",
                    isMember = ((item["is_member"] as? Number)?.toInt() == 1)
                )
            }
        }.distinctBy { it.id }.take(12)
}
'''
    anchor = "private fun parseHomeCommunities("
    if home.count(anchor) != 1:
        raise RuntimeError("Home communities parser insertion anchor missing")
    home = home.replace(anchor, author_helpers + "\n" + anchor, 1)

post_helper = r'''

@Composable
private fun HomePostCard(post: HomeFeedItem) {
    val timeLabel = post.publishedAt?.let {
        DateUtils.getRelativeTimeSpanString(it * 1000L).toString()
    } ?: "VK"
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        color = Color(0x08FFFFFF),
        border = BorderStroke(1.dp, Color(0x29FF8CDC))
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(9.dp)
        ) {
            Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Box(
                    modifier = Modifier.size(40.dp).clip(CircleShape).background(Color(0x22FF4DB8)),
                    contentAlignment = androidx.compose.ui.Alignment.Center
                ) {
                    if (!post.authorAvatarUrl.isNullOrBlank()) {
                        AsyncImage(model = post.authorAvatarUrl, contentDescription = post.author,
                            modifier = Modifier.fillMaxSize().clip(CircleShape), contentScale = ContentScale.Crop)
                    } else {
                        Text(post.author.firstOrNull()?.uppercase() ?: "VK", color = Color.White,
                            fontSize = 16.sp, fontWeight = FontWeight.Bold)
                    }
                }
                Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(1.dp)) {
                    Text(post.author, color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.Bold,
                        maxLines = 1)
                    Text(timeLabel, color = YagodkaMuted, fontSize = 11.sp)
                }
                Text("⋯", color = YagodkaMuted, fontSize = 21.sp)
            }
            if (post.text.isNotBlank()) {
                Text(post.text, color = Color.White, fontSize = 14.sp, lineHeight = 19.sp)
            }
            if (post.imageUrls.size == 1) {
                AsyncImage(
                    model = post.imageUrls.first(),
                    contentDescription = null,
                    modifier = Modifier.fillMaxWidth().height(220.dp).clip(RoundedCornerShape(16.dp)),
                    contentScale = ContentScale.Crop
                )
            } else if (post.imageUrls.size > 1) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    post.imageUrls.take(9).chunked(3).forEach { rowImages ->
                        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            rowImages.forEach { imageUrl ->
                                AsyncImage(
                                    model = imageUrl,
                                    contentDescription = null,
                                    modifier = Modifier.weight(1f).aspectRatio(1f).clip(RoundedCornerShape(12.dp)),
                                    contentScale = ContentScale.Crop
                                )
                            }
                            repeat(3 - rowImages.size) { Spacer(Modifier.weight(1f).aspectRatio(1f)) }
                        }
                    }
                }
            }
            Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("♡ " + post.likes, color = Color(0xFFFF8CDC), fontSize = 12.sp)
                Text("○ " + post.comments, color = YagodkaMuted, fontSize = 12.sp)
                Text("↗ " + post.reposts, color = YagodkaMuted, fontSize = 12.sp)
                Text("▢", color = YagodkaMuted, fontSize = 14.sp)
                Spacer(Modifier.weight(1f))
                Text("◉ " + post.views, color = YagodkaMuted, fontSize = 11.sp)
            }
        }
    }
}

@Composable
private fun HomePostSkeleton() {
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        color = Color(0x08FFFFFF),
        border = BorderStroke(1.dp, Color(0x18FF8CDC))
    ) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Box(Modifier.size(40.dp).clip(CircleShape).background(Color(0x20FFFFFF)))
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Box(Modifier.fillMaxWidth(0.42f).height(10.dp).clip(RoundedCornerShape(8.dp)).background(Color(0x20FFFFFF)))
                    Box(Modifier.fillMaxWidth(0.24f).height(7.dp).clip(RoundedCornerShape(8.dp)).background(Color(0x14FFFFFF)))
                }
            }
            Box(Modifier.fillMaxWidth().height(12.dp).clip(RoundedCornerShape(8.dp)).background(Color(0x16FFFFFF)))
            Box(Modifier.fillMaxWidth(0.72f).height(12.dp).clip(RoundedCornerShape(8.dp)).background(Color(0x16FFFFFF)))
            Box(Modifier.fillMaxWidth().height(150.dp).clip(RoundedCornerShape(14.dp)).background(Color(0x12FFFFFF)))
        }
    }
}
'''
if "private fun HomePostCard(" not in home:
    home += post_helper

# Replace the feed spinner with neutral skeleton cards; no placeholder posts are fabricated.
loading_pattern = re.compile(r"        if \(feedLoading\) \{\n            item \{\n                Row\(.*?CircularProgressIndicator\(\).*?\n            \}\n        \}\n", re.S)
home, loading_count = loading_pattern.subn("        if (feedLoading) {\n            items(2) { HomePostSkeleton() }\n        }\n", home, count=1)
if loading_count == 0 and "HomePostSkeleton()" not in home:
    raise RuntimeError("Home feed loading placeholder could not be converted to skeleton cards")

write("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", home)

# Guard the final composition so future generator edits cannot silently restore removed sections.
home = read("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt")
for forbidden in ("БЫСТРЫЙ ДОСТУП", "HomeQuickTile(Modifier", "НЕДАВНЯЯ АКТИВНОСТЬ"):
    if forbidden in home:
        raise RuntimeError(f"Home still contains a removed section: {forbidden}")
if "accountPhotoUrl" not in home:
    raise RuntimeError("Home is not bound to the current VK profile avatar")
if "HomePostCard(post)" not in home:
    raise RuntimeError("Home VK feed post card was not installed")
main = read(main_path)
for forbidden in ('Text("Медиа"', "Akane VK", "Медиа ·"):
    if forbidden in main:
        raise RuntimeError(f"Drawer still contains a removed/legacy item: {forbidden}")
services = read(systems_path)
for forbidden in (
    "VK Pay", "Мини-приложения", "Медиатека VK", "Органайзер бесед",
    "Резервное копирование", "Игры", "Шаги", "Маркет", "Тренировки",
    "Избранное", "QR", "Приватность", "Память", "Разделы VK"
):
    if forbidden in services:
        raise RuntimeError(f"Services still contains a moved/forbidden item: {forbidden}")
for required in (
    'GridCells.Fixed(4)', 'Text("Меню"', 'statusBarsPadding()',
    'LocalUser.current', '"Друзья"', '"Сообщества"', '"Музыка"',
    '"Видео"', '"Настройки"', '"Ещё"', 'YagodkaDiscoveryHub',
    '"yagodka_music"', '"yagodka_video_studio"', 'onOpenSettings'
):
    if required not in services:
        raise RuntimeError(f"Services tile grid is missing required element: {required}")
# Stickers and Bookmarks are deliberately not rendered: this build has no
# dedicated in-app destination handler for either service.
if '"Стикеры"' in services or '"Закладки"' in services:
    raise RuntimeError("A service without an existing destination handler was exposed")

print("YAGODKA NEXT Home feed, live avatar, four-column Services grid, drawer, settings links and Media Hub lifecycle installed.")
