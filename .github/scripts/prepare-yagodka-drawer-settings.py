#!/usr/bin/env python3
"""Final YAGODKA NEXT drawer and Settings structure pass; keeps existing routes and intents."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
main_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
settings_path = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"

main = main_path.read_text(encoding="utf-8")
if "import androidx.compose.ui.unit.sp" not in main:
    main = main.replace("import androidx.compose.ui.unit.dp", "import androidx.compose.ui.unit.dp\nimport androidx.compose.ui.unit.sp", 1)
if "import androidx.compose.foundation.layout.width" not in main:
    main = main.replace("import androidx.compose.foundation.layout.height", "import androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.width", 1)
start = main.find("            ModalDrawerSheet(")
end_marker = "\n        }\n    ) {"
end = main.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Drawer replacement anchors not found in MainScreen.kt")

drawer = r'''            ModalDrawerSheet(
                modifier = Modifier.fillMaxWidth(0.85f).padding(vertical = 6.dp),
                drawerShape = RoundedCornerShape(topEnd = 24.dp, bottomEnd = 24.dp),
                drawerContainerColor = Color(0xFF100914),
                drawerContentColor = Color.White
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            Brush.verticalGradient(
                                listOf(Color(0xFF24112C), Color(0xFF160B1B), Color(0xFF100914))
                            )
                        )
                        .padding(horizontal = 16.dp, vertical = 17.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Box(
                            modifier = Modifier
                                .size(56.dp)
                                .shadow(12.dp, CircleShape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
                                .clip(CircleShape)
                                .background(Color(0x33FF4DB8)),
                            contentAlignment = Alignment.Center
                        ) {
                            SubcomposeAsyncImage(
                                model = LocalUser.current?.photo100,
                                contentDescription = "Аватар профиля",
                                modifier = Modifier.fillMaxSize()
                            )
                            if (LocalUser.current?.photo100.isNullOrBlank()) {
                                Text(
                                    LocalUser.current?.fullName?.firstOrNull()?.uppercase() ?: "Я",
                                    color = Color.White,
                                    fontSize = 21.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }
                        Column(
                            modifier = Modifier.weight(1f).padding(start = 12.dp),
                            verticalArrangement = Arrangement.spacedBy(3.dp)
                        ) {
                            Text(
                                LocalUser.current?.fullName?.takeIf { it.isNotBlank() } ?: "Профиль VK",
                                color = Color.White,
                                fontSize = 17.sp,
                                fontWeight = FontWeight.Bold,
                                maxLines = 1
                            )
                            Text(
                                "Статус не указан",
                                color = Color(0xFFB8A8C2),
                                fontSize = 13.sp,
                                maxLines = 1
                            )
                        }
                    }
                    Surface(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(18.dp),
                        color = Color(0x08FFFFFF),
                        border = BorderStroke(1.dp, Color(0x29FF8CDC))
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(vertical = 11.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            DrawerStatistic(Modifier.weight(1f), "♧", "—", "Друзья")
                            Box(Modifier.width(1.dp).height(42.dp).background(Color(0x26FFFFFF)))
                            DrawerStatistic(Modifier.weight(1f), "✓", "—", "Исходящие")
                            Box(Modifier.width(1.dp).height(42.dp).background(Color(0x26FFFFFF)))
                            DrawerStatistic(Modifier.weight(1f), "＋", "—", "Входящие")
                        }
                    }
                    Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                        Text(
                            "ТЕМА ОФОРМЛЕНИЯ",
                            color = Color(0xFFB8A8C2),
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        Surface(
                            shape = RoundedCornerShape(16.dp),
                            color = Color(0x14FF4DB8),
                            border = BorderStroke(1.5.dp, Brush.linearGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))))
                        ) {
                            Row(
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 9.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(9.dp)
                            ) {
                                Box(Modifier.size(18.dp).clip(CircleShape).background(Color(0xFFFF4DB8)), contentAlignment = Alignment.Center) {
                                    Box(Modifier.size(10.dp).clip(CircleShape).background(Color(0xFF7A2BD9)))
                                }
                                Text("YAGODKA NEXT", color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                                Spacer(Modifier.weight(1f))
                                Text("АКТИВНА", color = Color(0xFFFF8CDC), fontSize = 10.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }
                HorizontalDivider(color = Color(0x1FFFFFFF), thickness = 1.dp)
                Column(
                    modifier = Modifier.weight(1f).padding(horizontal = 9.dp, vertical = 7.dp).verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(2.dp)
                ) {
                    Text(
                        "РАЗДЕЛЫ",
                        modifier = Modifier.padding(start = 12.dp, top = 3.dp, bottom = 5.dp),
                        color = Color(0xFFB8A8C2),
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold
                    )
                    navigationItems.forEachIndexed { index, item ->
                        val drawerLabel = when (item.route) {
                            Profile -> "Профиль"
                            ConvoGraph -> "Мессенджер"
                            YagodkaSystems -> "Сервисы"
                            Friends -> "Друзья"
                            YagodkaHome -> "Главная"
                            else -> null
                        }
                        if (drawerLabel != null) {
                            NavigationDrawerItem(
                                label = {
                                    Text(
                                        drawerLabel,
                                        color = Color.White,
                                        fontSize = 15.sp,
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
                                                popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                                launchSingleTop = true
                                                restoreState = true
                                            }
                                        } else {
                                            tabReselected = tabReselected.toMutableMap().also { it[item.route] = true }
                                        }
                                    }
                                },
                                icon = {
                                    Icon(
                                        painter = painterResource(
                                            id = if (selectedItemIndex == index) item.selectedIconResId else item.unselectedIconResId
                                        ),
                                        contentDescription = null,
                                        tint = if (selectedItemIndex == index) Color(0xFFFF8CDC) else Color(0xFFB8A8C2)
                                    )
                                },
                                modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)),
                                colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                                    selectedContainerColor = Color(0x2EFF4DB8),
                                    selectedIconColor = Color(0xFFFF8CDC),
                                    selectedTextColor = Color.White,
                                    unselectedIconColor = Color(0xFFB8A8C2),
                                    unselectedTextColor = Color.White
                                )
                            )
                            HorizontalDivider(
                                modifier = Modifier.padding(start = 48.dp, end = 10.dp),
                                color = Color(0x0FFFFFFF),
                                thickness = 1.dp
                            )
                        }
                    }
                    NavigationDrawerItem(
                        label = { Text("Медиа", color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Medium) },
                        selected = false,
                        onClick = {
                            scope.launch {
                                drawerState.close()
                                navController.navigate(YagodkaMediaHub) { launchSingleTop = true }
                            }
                        },
                        icon = { Text("♫", color = Color(0xFFFF8CDC), fontSize = 20.sp) },
                        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)),
                        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = Color(0x2EFF4DB8),
                            selectedTextColor = Color.White,
                            unselectedTextColor = Color.White
                        )
                    )
                    NavigationDrawerItem(
                        label = { Text("Лента и рекомендации", color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Medium) },
                        selected = false,
                        onClick = {
                            scope.launch {
                                drawerState.close()
                                navController.navigate(YagodkaDiscoveryHub) { launchSingleTop = true }
                            }
                        },
                        icon = { Text("▤", color = Color(0xFFFF8CDC), fontSize = 20.sp) },
                        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)),
                        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = Color(0x2EFF4DB8),
                            selectedTextColor = Color.White,
                            unselectedTextColor = Color.White
                        )
                    )
                    NavigationDrawerItem(
                        label = { Text("Voice Studio", color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Medium) },
                        selected = isVoiceStudio,
                        onClick = {
                            scope.launch {
                                drawerState.close()
                                navController.navigate("yagodka_voice_studio") { launchSingleTop = true }
                            }
                        },
                        icon = { Text("♫", color = Color(0xFFFF8CDC), fontSize = 20.sp) },
                        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)),
                        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = Color(0x2EFF4DB8),
                            selectedTextColor = Color.White,
                            unselectedTextColor = Color.White
                        )
                    )
                    NavigationDrawerItem(
                        label = { Text("Настройки VK", color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Medium) },
                        selected = false,
                        onClick = {
                            scope.launch {
                                drawerState.close()
                                onSettingsButtonClicked()
                            }
                        },
                        icon = { Text("⚙", color = Color(0xFFFF8CDC), fontSize = 20.sp) },
                        modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)),
                        colors = androidx.compose.material3.NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = Color(0x2EFF4DB8),
                            selectedTextColor = Color.White,
                            unselectedTextColor = Color.White
                        )
                    )
                }
                HorizontalDivider(color = Color(0x1FFFFFFF), thickness = 1.dp)
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 13.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text("ⓘ", color = Color(0xFFFF8CDC), fontSize = 18.sp)
                    Text(
                        "Akane VK · akane132",
                        modifier = Modifier.weight(1f).padding(start = 10.dp),
                        color = Color(0xFFB8A8C2),
                        fontSize = 12.sp
                    )
                }
            }'''
main = main[:start] + drawer + main[end:]
if "private fun DrawerStatistic(" not in main:
    anchor = "\n@OptIn(ExperimentalHazeMaterialsApi::class)\n@Composable\nfun MainScreen("
    helper = r'''
@Composable
private fun DrawerStatistic(modifier: Modifier, icon: String, value: String, label: String) {
    Column(
        modifier = modifier.padding(horizontal = 3.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(2.dp)
    ) {
        Text(icon, color = Color(0xFFFF8CDC), fontSize = 16.sp, fontWeight = FontWeight.Bold)
        Text(value, color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Bold)
        Text(label, color = Color(0xFFB8A8C2), fontSize = 10.sp, maxLines = 1)
    }
}
'''
    if anchor not in main:
        raise SystemExit("MainScreen helper insertion anchor not found")
    main = main.replace(anchor, helper + anchor, 1)
main_path.write_text(main, encoding="utf-8")

settings = settings_path.read_text(encoding="utf-8")
# Normalize escaped import separators introduced by earlier generated patches.
settings = settings.replace("\\nimport ", "\nimport ")
if "import androidx.compose.ui.graphics.Brush" not in settings:
    settings = settings.replace("import androidx.compose.ui.graphics.Color", "import androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.graphics.Color", 1)
settings = settings.replace(
    '    var searchExpanded by rememberSaveable { mutableStateOf(false) }',
    '''    var searchExpanded by rememberSaveable { mutableStateOf(true) }
    var overflowExpanded by rememberSaveable { mutableStateOf(false) }'''
)
settings = settings.replace(
'''                actions = {
                    IconButton(onClick = { searchExpanded = !searchExpanded }) {
                        Text(
                            text = "⌕",
                            color = SettingsReferencePalette.PrimaryText,
                            fontSize = 29.sp,
                            lineHeight = 29.sp
                        )
                    }
                },''',
'''                actions = {
                    Box {
                        IconButton(onClick = { overflowExpanded = true }) {
                            Text("⋮", color = SettingsReferencePalette.PrimaryText, fontSize = 25.sp)
                        }
                        DropdownMenu(
                            expanded = overflowExpanded,
                            onDismissRequest = { overflowExpanded = false }
                        ) {
                            DropdownMenuItem(
                                text = { Text("Очистить поиск") },
                                onClick = {
                                    settingsSearch = ""
                                    overflowExpanded = false
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Закрыть меню") },
                                onClick = { overflowExpanded = false }
                            )
                        }
                    }
                },'''
)
settings = settings.replace(
'''            item {
                SettingsAccountCard(
                    name = accountName,
                    photoUrl = accountPhoto
                )
                VoiceStudioSettingsCard(
                    onOpen = { navController?.navigate("yagodka_voice_studio") }
                )
            }

            if (searchExpanded) {
                item {
                    SettingsSearchField(
                        value = settingsSearch,
                        onValueChange = { settingsSearch = it }
                    )
                }
            }''',
'''            item {
                SettingsSearchField(
                    value = settingsSearch,
                    onValueChange = { settingsSearch = it }
                )
            }'''
)
settings = settings.replace(
    'section.title?.title?.contains(query, ignoreCase = true) == true',
    'settingsSectionLabel(section).contains(query, ignoreCase = true)'
)
settings = settings.replace(
'''            if (openedSectionKey == null) {
                item {
                    SettingsAccountCard(
                        name = accountName,
                        photoUrl = accountPhoto
                    )
                }
            }''',
'''            // Account summary is intentionally omitted from the Settings page.'''
)
settings = settings.replace(
'''                SettingsAccountCard(
                    name = accountName,
                    photoUrl = accountPhoto
                )''',
'''                // Account summary is intentionally omitted from the Settings page.'''
)
settings = settings.replace(
'''                VoiceStudioSettingsCard(
                    onOpen = { navController?.navigate("yagodka_voice_studio") }
                )''',
'''                // Voice Studio remains available through its existing destination.'''
)
settings = settings.replace(
'title = section.title?.title ?: "Дополнительно",',
'title = settingsSectionLabel(section),'
)
settings = settings.replace(
'''            if (openedSectionKey == null) {
                items(items = visibleSections) { section ->
                    SettingsFolderRow(
                        title = section.title?.title ?: "Дополнительно",
                        description = "Открыть параметры раздела",
                        onClick = { openedSectionKey = section.title?.key }
                    )
                }
            } else {
                item {
                    if (openedSection != null) {
                        SettingsSectionCard(
                            items = openedSection.items,
                            onClick = onSettingsItemClicked,
                            onLongClick = onSettingsItemLongClicked,
                            onChanged = onSettingsItemValueChanged
                        )
                    } else {
                        Text("Раздел не найден", color = SettingsReferencePalette.SecondaryText)
                    }
                }
            }''',
'''            items(items = visibleSections) { section ->
                Text(
                    text = settingsSectionLabel(section),
                    modifier = Modifier.fillMaxWidth().padding(start = 20.dp, end = 16.dp, top = 18.dp, bottom = 8.dp),
                    color = SettingsReferencePalette.Accent,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold
                )
                SettingsSectionCard(
                    items = section.items,
                    onClick = onSettingsItemClicked,
                    onLongClick = onSettingsItemLongClicked,
                    onChanged = onSettingsItemValueChanged
                )
            }'''
)

settings = settings.replace('text = title.title,','text = settingsSectionLabel(section),')
settings = settings.replace(
'''import androidx.compose.material3.Switch
''',
'''import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
'''
)
settings = settings.replace(
'''import dev.meloda.fast.settings.presentation.item.ListItem''',
'''import dev.meloda.fast.settings.presentation.item.ListAlertDialog
import dev.meloda.fast.settings.presentation.item.ListItem'''
)
settings = settings.replace(
'''private fun settingsIconResource(item: UiItem.TitleText): Int {
    val value = "${item.key} ${item.title.orEmpty()} ${item.text.orEmpty()}".lowercase()''',
'''private fun settingsIconResource(item: UiItem.TitleText): Int =
    settingsIconResource(item.key, item.title, item.text)

private fun settingsIconResource(key: String, title: String?, text: String?): Int {
    val value = "$key ${title.orEmpty()} ${text.orEmpty()}".lowercase()'''
)
settings = settings.replace(
'''    when (item) {
        is UiItem.Title -> Unit
        is UiItem.TitleText -> SettingsNavigationRow(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) }
        )
        is UiItem.Switch -> SwitchItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.TextField -> TextFieldItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.List<*> -> ListItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
    }''',
'''    when (item) {
        is UiItem.Title -> Unit
        is UiItem.TitleText -> SettingsNavigationRow(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) }
        )
        is UiItem.Switch -> SettingsSwitchRow(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.TextField -> SettingsTextFieldRow(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.List<*> -> SettingsListRow(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
    }'''
)
settings = settings.replace(
'''@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun SettingsNavigationRow(''',
'''@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun SettingsSwitchRow(
    item: UiItem.Switch,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
    onChanged: (Boolean) -> Unit
) {
    if (!item.isVisible) return
    Row(
        modifier = Modifier.fillMaxWidth()
            .combinedClickable(
                enabled = item.isEnabled,
                onClick = { onClick(); onChanged(!item.isChecked) },
                onLongClick = onLongClick
            )
            .padding(horizontal = 18.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            painter = painterResource(id = settingsIconResource(item.key, item.title, item.text)),
            contentDescription = null,
            modifier = Modifier.size(23.dp),
            tint = SettingsReferencePalette.Accent
        )
        Spacer(Modifier.width(16.dp))
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            item.title?.let { Text(it, color = SettingsReferencePalette.PrimaryText, fontSize = 15.sp, fontWeight = FontWeight.Bold) }
            item.text?.takeIf { it.isNotBlank() }?.let { Text(it, color = SettingsReferencePalette.SecondaryText, fontSize = 12.sp, lineHeight = 16.sp) }
        }
        Switch(
            checked = item.isChecked,
            onCheckedChange = null,
            enabled = item.isEnabled,
            colors = SwitchDefaults.colors(
                checkedThumbColor = SettingsReferencePalette.PrimaryText,
                checkedTrackColor = SettingsReferencePalette.Accent.copy(alpha = 0.62f),
                uncheckedThumbColor = SettingsReferencePalette.SecondaryText,
                uncheckedTrackColor = Color(0x33FFFFFF)
            )
        )
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun SettingsTextFieldRow(
    item: UiItem.TextField,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
    onChanged: (String) -> Unit
) {
    if (!item.isVisible) return
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Icon(
            painter = painterResource(id = settingsIconResource(item.key, item.title, item.text)),
            contentDescription = null,
            modifier = Modifier.padding(start = 18.dp).size(23.dp),
            tint = SettingsReferencePalette.Accent
        )
        Spacer(Modifier.width(16.dp))
        Box(Modifier.weight(1f)) {
            TextFieldItem(
                item = item,
                modifier = Modifier.fillMaxWidth(),
                onClick = onClick,
                onLongClick = onLongClick,
                onChanged = onChanged
            )
        }
        Icon(
            painter = painterResource(id = R.drawable.ic_arrow_forward_round_24),
            contentDescription = null,
            modifier = Modifier.padding(end = 14.dp).size(22.dp),
            tint = SettingsReferencePalette.SecondaryText
        )
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun SettingsListRow(
    item: UiItem.List<*>,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
    onChanged: (Any?) -> Unit
) {
    if (!item.isVisible) return
    var showDialog by rememberSaveable { mutableStateOf(false) }
    Row(
        modifier = Modifier.fillMaxWidth()
            .combinedClickable(
                enabled = item.isEnabled,
                onClick = { onClick(); showDialog = true },
                onLongClick = onLongClick
            )
            .padding(horizontal = 18.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            painter = painterResource(id = settingsIconResource(item.key, item.title, item.text)),
            contentDescription = null,
            modifier = Modifier.size(23.dp),
            tint = SettingsReferencePalette.Accent
        )
        Spacer(Modifier.width(16.dp))
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            item.title?.let { Text(it, color = SettingsReferencePalette.PrimaryText, fontSize = 15.sp, fontWeight = FontWeight.Bold) }
            item.text?.takeIf { it.isNotBlank() }?.let { Text(it, color = SettingsReferencePalette.SecondaryText, fontSize = 12.sp, lineHeight = 16.sp) }
        }
        Icon(
            painter = painterResource(id = R.drawable.ic_arrow_forward_round_24),
            contentDescription = null,
            modifier = Modifier.size(22.dp),
            tint = SettingsReferencePalette.SecondaryText
        )
    }
    if (showDialog) {
        ListAlertDialog(
            item = item,
            onDismissAction = { showDialog = false },
            onConfirmButtonClicked = onChanged
        )
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun SettingsNavigationRow('''
)
settings = settings.replace('fontSize = 16.sp,\n                        fontWeight = FontWeight.SemiBold','fontSize = 13.sp,\n                        fontWeight = FontWeight.Bold')
settings = settings.replace('fontSize = 16.sp,\n                    fontWeight = FontWeight.SemiBold','fontSize = 15.sp,\n                    fontWeight = FontWeight.Bold')
settings = settings.replace('fontSize = 13.sp,\n                    lineHeight = 18.sp','fontSize = 12.sp,\n                    lineHeight = 16.sp')
settings = settings.replace(
'''        Column {
            items.forEachIndexed { index, item ->''',
'''        Column {
            Box(
                modifier = Modifier.fillMaxWidth().height(1.dp)
                    .background(Brush.horizontalGradient(listOf(Color.Transparent, Color(0x66FF8CDC), Color.Transparent)))
            )
            items.forEachIndexed { index, item ->'''
)
settings = settings.replace(
'''private fun groupSettings(items: List<UiItem>): List<SettingsSection> {''',
'''private fun settingsSectionLabel(section: SettingsSection): String {
    val identity = "${section.title?.key.orEmpty()} ${section.title?.title.orEmpty()}".lowercase()
    return when {
        "appearance" in identity || "оформ" in identity -> "Оформление"
        "activity" in identity || "актив" in identity -> "Приватность и уведомления"
        "general" in identity || "features" in identity || "общ" in identity || "функц" in identity -> "Сообщения"
        "experimental" in identity || "debug" in identity || "account" in identity || "экспер" in identity -> "Система"
        else -> section.title?.title ?: "Настройки"
    }
}

private fun groupSettings(items: List<UiItem>): List<SettingsSection> {'''
)
settings = settings.replace(
'''    return result
}

private fun settingsItemVisible''',
'''    val merged = result
        .filter { it.items.isNotEmpty() }
        .groupBy { settingsSectionLabel(it) }
        .map { (_, groups) -> SettingsSection(groups.first().title, groups.flatMap { it.items }) }
    return merged.sortedBy { section ->
        when (settingsSectionLabel(section)) {
            "Оформление" -> 0
            "Лента" -> 1
            "Сообщения" -> 2
            "Медиа" -> 3
            "Приватность и уведомления" -> 4
            "Система" -> 5
            else -> 6
        }
    }
}

private fun settingsItemVisible'''
)
if "var searchExpanded" not in settings or "overflowExpanded" not in settings:
    raise SystemExit("Settings root search or overflow menu state is missing")
required = ["Поиск настроек", "settingsSectionLabel(section)", "Оформление", "Приватность и уведомления"]
missing = [x for x in required if x not in settings + main]
if missing:
    raise SystemExit("Missing final drawer/settings contracts: " + ", ".join(missing))
if "\\nimport " in settings:
    raise SystemExit("SettingsScreen.kt still contains an escaped import separator")
settings_path.write_text(settings, encoding="utf-8")
print("YAGODKA NEXT final drawer/settings structure installed; only existing navigation routes and settings intents are used.")
