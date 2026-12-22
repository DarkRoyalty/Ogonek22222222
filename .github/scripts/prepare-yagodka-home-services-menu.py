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


# Keep the existing Systems Hub implementation as the local tools/system screen.
systems_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
tools_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt"
tools_source = read(systems_path)
tools_source = tools_source.replace("fun YagodkaSystemsScreen()", "fun YagodkaToolsScreen()", 1)
tools_source = tools_source.replace('Text("Сервисы", style = MaterialTheme.typography.headlineMedium', 'Text("Инструменты Ягодка NEXT", style = MaterialTheme.typography.headlineMedium', 1)
write(tools_path, tools_source)

# Services now contains only destinations with real in-app handlers.
services = r'''package dev.meloda.fast.presentation

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.runtime.Composable
import dev.meloda.fast.navigation.YagodkaDiscoveryHub
import dev.meloda.fast.ui.theme.LocalNavController

private val ServicesAccent = Color(0xFFFF4DB8)
private val ServicesMuted = Color(0xFFB8A8C2)

@Composable
fun YagodkaSystemsScreen(
    onOpenSearch: () -> Unit = {},
    onOpenTools: () -> Unit = {}
) {
    val navController = LocalNavController.current
    LazyColumn(
        modifier = Modifier.fillMaxSize().background(Color(0xFF0E0810)),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 18.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("YAGODKA NEXT", color = ServicesAccent, fontSize = 11.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.8.sp)
                Text("Сервисы", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Только разделы с действующими переходами внутри приложения.", color = ServicesMuted, style = MaterialTheme.typography.bodySmall)
            }
        }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                Surface(
                    modifier = Modifier.weight(1f).height(54.dp).clickable(onClick = onOpenSearch),
                    shape = RoundedCornerShape(17.dp),
                    color = Color(0x08FFFFFF),
                    border = BorderStroke(1.dp, Color(0x29FF8CDC))
                ) {
                    Row(Modifier.fillMaxSize().padding(horizontal = 14.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text("⌕", color = ServicesAccent, fontSize = 23.sp)
                        Text("Поиск по VK", color = ServicesMuted, modifier = Modifier.padding(start = 10.dp))
                    }
                }
                Surface(
                    modifier = Modifier.size(54.dp).clickable(onClick = onOpenTools),
                    shape = RoundedCornerShape(17.dp),
                    color = Color(0x08FFFFFF),
                    border = BorderStroke(1.dp, Color(0x29FF8CDC))
                ) {
                    androidx.compose.foundation.layout.Box(contentAlignment = Alignment.Center) {
                        Text("▦", color = ServicesAccent, fontSize = 22.sp)
                    }
                }
            }
        }
        item {
            ServiceDestinationCard("Сообщества", "Группы и страницы VK", "♙") {
                navController?.navigate(YagodkaDiscoveryHub)
            }
        }
        item {
            ServiceDestinationCard("Музыка", "Аудиозаписи и очередь воспроизведения", "♫") {
                navController?.navigate("yagodka_music")
            }
        }
    }
}

@Composable
private fun ServiceDestinationCard(title: String, subtitle: String, marker: String, onClick: () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0x08FFFFFF)),
        border = BorderStroke(1.dp, Color(0x29FF8CDC))
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(16.dp),
            horizontalArrangement = Arrangement.spacedBy(14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Surface(shape = RoundedCornerShape(14.dp), color = Color(0x22FF4DB8)) {
                Text(marker, modifier = Modifier.padding(12.dp), color = ServicesAccent, fontSize = 22.sp)
            }
            Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(title, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                Text(subtitle, color = ServicesMuted, fontSize = 12.sp)
            }
            Text("›", color = ServicesAccent, fontSize = 25.sp)
        }
    }
}
'''
services = services.replace("import androidx.compose.foundation.layout.Arrangement", "import androidx.compose.foundation.background\nimport androidx.compose.foundation.layout.Arrangement")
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
                                onOpenSearch = {
                                    discoveryStartTab = 3
                                    navController.navigate(YagodkaDiscoveryHub) { launchSingleTop = true }
                                },
                                onOpenTools = { navController.navigate("yagodka_tools") { launchSingleTop = true } }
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

# Add the moved local tools to Settings without inventing new backend actions.
settings_path = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
settings = read(settings_path)
settings_anchor = '''            if (visibleSections.isEmpty()) {'''
settings_insert = r'''            if (screenState.settings.none { settingsItemMatches(it, "органайзер") }) {
                item {
                    YagodkaSettingsToolsGroup("Сообщения", listOf("Органайзер бесед")) {
                        navController?.navigate("yagodka_tools")
                    }
                }
            }
            if (screenState.settings.none { settingsItemMatches(it, "приватность") }) {
                item {
                    YagodkaSettingsToolsGroup("Приватность и уведомления", listOf("Приватность")) {
                        navController?.navigate("yagodka_tools")
                    }
                }
            }
            if (screenState.settings.none { settingsItemMatches(it, "хранилище") }) {
                item {
                    YagodkaSettingsToolsGroup("Система", listOf("Хранилище и загрузки", "Резервная копия")) {
                        navController?.navigate("yagodka_tools")
                    }
                }
            }

'''
if settings.count(settings_anchor) == 1 and "YagodkaSettingsToolsGroup(" not in settings:
    settings = settings.replace(settings_anchor, settings_insert + settings_anchor, 1)
if "private fun YagodkaSettingsToolsGroup(" not in settings:
    settings += r'''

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
if "import androidx.compose.runtime.DisposableEffect\n" not in media:
    media = ensure_import(media, "import androidx.compose.runtime.DisposableEffect\n", "import androidx.compose.runtime.Composable\n")
if "import androidx.compose.runtime.rememberCoroutineScope\n" not in media:
    media = ensure_import(media, "import androidx.compose.runtime.rememberCoroutineScope\n", "import androidx.compose.runtime.remember\n")
write(media_path, media)

# Remove stale Akane branding from generated app sources and repository generators.
for base in (root / "app", root / "feature", root / "core", root / ".github/scripts"):
    if not base.exists():
        continue
    for file in base.rglob("*"):
        if not file.is_file() or file.suffix.lower() not in {".kt", ".xml", ".py", ".kts", ".md"}:
            continue
        try:
            value = file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        updated = value.replace("Akane VK", "Ягодка NEXT").replace("AKANE VK", "YAGODKA NEXT")
        if updated != value:
            file.write_text(updated, encoding="utf-8")

# Guard the final composition so future generator edits cannot silently restore removed sections.
home = read("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt")
for forbidden in ("БЫСТРЫЙ ДОСТУП", "HomeQuickTile(", "НЕДАВНЯЯ АКТИВНОСТЬ"):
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
for forbidden in ("VK Pay", "Мини-приложения", "Медиатека VK", "Органайзер бесед", "Резервное копирование"):
    if forbidden in services:
        raise RuntimeError(f"Services still contains a moved item: {forbidden}")

print("YAGODKA NEXT Home feed, live avatar, services, drawer, settings links and Media Hub lifecycle installed.")
