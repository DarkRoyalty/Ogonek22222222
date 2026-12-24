#!/usr/bin/env python3
"""Install the YAGODKA NEXT appearance editor using existing settings contracts."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def edit(path, transform, label):
    p = root / path
    if not p.exists():
        raise SystemExit(f"{label}: missing {p}")
    old = p.read_text(encoding="utf-8")
    new = transform(old)
    if new == old:
        raise SystemExit(f"{label}: no change; source anchor may have drifted")
    p.write_text(new, encoding="utf-8")

base = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/"
keys = "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt"
app_settings = "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt"
user_settings = "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt"
root_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"

def add_key(s):
    anchor = '    const val KEY_COLOR_SCHEME = "appearance_color_scheme"'
    if "KEY_YAGODKA_THEME_SCREEN" not in s:
        if s.count(anchor) != 1: raise SystemExit("SettingsKeys color scheme anchor missing")
        s = s.replace(anchor, anchor + '\n    const val KEY_YAGODKA_THEME_SCREEN = "yagodka_theme_screen"', 1)
    return s
edit(keys, add_key, "SettingsKeys")

def add_app_setting(s):
    anchor = '''        var useSystemFont: Boolean
            get() = get(
                SettingsKeys.KEY_USE_SYSTEM_FONT,
                SettingsKeys.DEFAULT_USE_SYSTEM_FONT
            )
            set(value) = put(SettingsKeys.KEY_USE_SYSTEM_FONT, value)'''
    add = anchor + '''

        var colorScheme: Int
            get() = get(SettingsKeys.KEY_COLOR_SCHEME, SettingsKeys.DEFAULT_COLOR_SCHEME)
            set(value) = put(SettingsKeys.KEY_COLOR_SCHEME, value)'''
    if "var colorScheme: Int" in s: return s
    if s.count(anchor) != 1: raise SystemExit("AppSettings Appearance anchor missing")
    return s.replace(anchor, add, 1)
edit(app_settings, add_app_setting, "AppSettings")

def add_user_settings(s):
    s = s.replace(
        "    val enableAnimations: StateFlow<Boolean>\n",
        "    val enableAnimations: StateFlow<Boolean>\n    val colorScheme: StateFlow<Int>\n",
        1
    ) if "val colorScheme: StateFlow<Int>" not in s else s
    s = s.replace(
        "    fun onUseSystemFontChanged(use: Boolean)\n",
        "    fun onUseSystemFontChanged(use: Boolean)\n    fun onEnableAnimationsChanged(enable: Boolean)\n    fun onColorSchemeChanged(scheme: Int)\n",
        1
    ) if "fun onColorSchemeChanged" not in s else s
    s = s.replace(
        "    override val enableAnimations = MutableStateFlow(AppSettings.Experimental.moreAnimations)\n",
        "    override val enableAnimations = MutableStateFlow(AppSettings.Experimental.moreAnimations)\n    override val colorScheme = MutableStateFlow(AppSettings.Appearance.colorScheme)\n",
        1
    ) if "override val colorScheme" not in s else s
    anchor = '''    override fun onUseSystemFontChanged(use: Boolean) {
        useSystemFont.value = use
    }'''
    add = anchor + '''

    override fun onEnableAnimationsChanged(enable: Boolean) {
        AppSettings.Experimental.moreAnimations = enable
        enableAnimations.value = enable
    }

    override fun onColorSchemeChanged(scheme: Int) {
        AppSettings.Appearance.colorScheme = scheme
        colorScheme.value = scheme
    }'''
    if "override fun onColorSchemeChanged" not in s:
        if s.count(anchor) != 1: raise SystemExit("UserSettings setter anchor missing")
        s = s.replace(anchor, add, 1)
    return s
edit(user_settings, add_user_settings, "UserSettings")

def patch_vm(s):
    # The grouped-settings generator keeps the existing when(key) handler and
    # the upstream font branch is not a stable insertion point. Insert directly
    # before the stable debug-category branch instead.
    marker = '''            SettingsKeys.KEY_SHOW_DEBUG_CATEGORY -> {'''
    additions = '''            SettingsKeys.KEY_MORE_ANIMATIONS -> {
                userSettings.onEnableAnimationsChanged(newValue as? Boolean ?: false)
            }

            SettingsKeys.KEY_COLOR_SCHEME -> {
                userSettings.onColorSchemeChanged(newValue as? Int ?: SettingsKeys.DEFAULT_COLOR_SCHEME)
            }

'''
    missing = []
    if "SettingsKeys.KEY_MORE_ANIMATIONS ->" not in s:
        missing.append("SettingsKeys.KEY_MORE_ANIMATIONS")
    if "SettingsKeys.KEY_COLOR_SCHEME ->" not in s:
        missing.append("SettingsKeys.KEY_COLOR_SCHEME")
    if not missing:
        return s
    if s.count(marker) != 1:
        raise SystemExit("SettingsViewModel stable settings-handler anchor missing")
    return s.replace(marker, additions + marker, 1)

edit(base + "SettingsViewModel.kt", patch_vm, "SettingsViewModel")

def patch_root(s):
    has_selected_scheme_state = (
        "val selectedColorScheme by userSettings.selectedColorScheme.collectAsStateWithLifecycle()" in s
        or "val selectedColorScheme by userSettings.colorScheme.collectAsStateWithLifecycle()" in s
    )
    if not has_selected_scheme_state:
        anchor = "    val dynamicColors by userSettings.enableDynamicColors.collectAsStateWithLifecycle()"
        if s.count(anchor) != 1: raise SystemExit("RootScreen theme state anchor missing")
        s = s.replace(anchor, anchor + "\n    val selectedColorScheme by userSettings.selectedColorScheme.collectAsStateWithLifecycle()", 1)
    s = s.replace("selectedColorScheme = 0,", "selectedColorScheme = selectedColorScheme,", 1)
    s = s.replace(
        "        useSystemFont\n    ) {",
        "        useSystemFont,\n        enableAnimations\n    ) {",
        1
    )
    return s
if (root / root_screen).is_file():
    edit(root_screen, patch_root, "RootScreen")
else:
    print("Skipping legacy RootScreen theme wiring; current YAGODKA navigation owns theme state.")

def patch_theme_screen(s):
    imports = [
        "import androidx.compose.material3.AlertDialog",
        "import androidx.compose.material3.RadioButton",
        "import androidx.compose.material3.TextButton",
        "import androidx.compose.material3.Switch",
        "import androidx.compose.runtime.mutableIntStateOf",
        "import androidx.compose.ui.graphics.Color",
        "import androidx.compose.foundation.layout.Column",
        "import androidx.compose.foundation.layout.Row",
        "import androidx.compose.foundation.layout.Arrangement",
        "import androidx.compose.ui.Alignment",
        "import dev.meloda.fast.datastore.AppSettings",
        "import dev.meloda.fast.datastore.SettingsKeys",
        "import androidx.appcompat.app.AppCompatDelegate",
    ]
    first = re.search(r"^import .+$", s, re.M)
    if not first: raise SystemExit("SettingsScreen imports not found")
    for imp in imports:
        if imp not in s:
            s = s[:first.start()] + imp + "\\n" + s[first.start():]
            first = re.search(r"^import .+$", s, re.M)

    callback = '''    val onSettingsItemClicked: (String) -> Unit = { key ->
        handleIntent(SettingsIntent.ItemClick(key))
    }'''
    replacement = '''    var showThemeEditor by rememberSaveable { mutableStateOf(false) }
    val onSettingsItemClicked: (String) -> Unit = { key ->
        if (key == SettingsKeys.KEY_YAGODKA_THEME_SCREEN) showThemeEditor = true
        else handleIntent(SettingsIntent.ItemClick(key))
    }'''
    if "var showThemeEditor" not in s:
        if s.count(callback) != 1: raise SystemExit("SettingsScreen item-click callback anchor missing")
        s = s.replace(callback, replacement, 1)

    dialog_anchor = '''    Scaffold(
        modifier = Modifier.fillMaxSize(),'''
    dialog = '''    if (showThemeEditor) {
        YagodkaThemeEditor(
            onDismiss = { showThemeEditor = false },
            onApply = { values ->
                values.forEach { (key, value) ->
                    handleIntent(SettingsIntent.ItemValueChanged(key, value))
                }
                showThemeEditor = false
            }
        )
    }

    Scaffold(
        modifier = Modifier.fillMaxSize(),'''
    if "if (showThemeEditor)" not in s:
        if s.count(dialog_anchor) != 1: raise SystemExit("SettingsScreen Scaffold insertion anchor missing")
        s = s.replace(dialog_anchor, dialog, 1)

    section_anchor = "            items(items = visibleSections) { section ->"
    entry = '''            item {
                Surface(
                    onClick = { onSettingsItemClicked(SettingsKeys.KEY_YAGODKA_THEME_SCREEN) },
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 7.dp),
                    shape = RoundedCornerShape(16.dp),
                    color = SettingsReferencePalette.Card,
                    border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.35f))
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text("ТЕМА ОФОРМЛЕНИЯ", color = SettingsReferencePalette.Accent,
                                fontSize = 11.sp, fontWeight = FontWeight.Bold)
                            Text("Цвета, режим, шрифт и эффекты",
                                color = SettingsReferencePalette.PrimaryText, fontSize = 14.sp)
                        }
                        Text("→", color = SettingsReferencePalette.Accent, fontSize = 20.sp)
                    }
                }
            }

''' + section_anchor
    if "ТЕМА ОФОРМЛЕНИЯ" not in s:
        if s.count(section_anchor) != 1: raise SystemExit("SettingsScreen sections insertion anchor missing")
        s = s.replace(section_anchor, entry, 1)

    component = r'''

@Composable
private fun YagodkaThemeEditor(
    onDismiss: () -> Unit,
    onApply: (List<Pair<String, Any?>>) -> Unit
) {
    var mode by rememberSaveable { mutableIntStateOf(AppSettings.Appearance.darkMode.value) }
    var amoled by rememberSaveable { mutableStateOf(AppSettings.Appearance.enableAmoledDark) }
    var dynamic by rememberSaveable { mutableStateOf(AppSettings.Appearance.enableDynamicColors) }
    var scheme by rememberSaveable { mutableIntStateOf(AppSettings.Appearance.colorScheme) }
    var systemFont by rememberSaveable { mutableStateOf(AppSettings.Appearance.useSystemFont) }
    var blur by rememberSaveable { mutableStateOf(AppSettings.Experimental.useBlur) }
    var animations by rememberSaveable { mutableStateOf(AppSettings.Experimental.moreAnimations) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Тема оформления") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Text("Режим темы", color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.SemiBold)
                listOf(
                    AppCompatDelegate.MODE_NIGHT_NO to "Светлая",
                    AppCompatDelegate.MODE_NIGHT_YES to "Тёмная",
                    AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM to "Системная"
                ).forEach { (value, label) ->
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        RadioButton(selected = mode == value, onClick = { mode = value })
                        Text(label, color = MaterialTheme.colorScheme.onSurface)
                    }
                }
                HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                Text("Вариант оформления", color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.SemiBold)
                listOf(0 to "YAGODKA NEXT", 1 to "Классический").forEach { (value, label) ->
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        RadioButton(selected = scheme == value, onClick = { scheme = value })
                        Text(label, color = MaterialTheme.colorScheme.onSurface)
                    }
                }
                ThemeEditorSwitch("AMOLED-чёрный", amoled) { amoled = it }
                ThemeEditorSwitch("Динамические цвета Android 12+", dynamic) { dynamic = it }
                ThemeEditorSwitch("Системный шрифт", systemFont) { systemFont = it }
                ThemeEditorSwitch("Размытие интерфейса", blur) { blur = it }
                ThemeEditorSwitch("Дополнительные анимации", animations) { animations = it }
                Surface(
                    shape = RoundedCornerShape(14.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
                ) {
                    Column(Modifier.fillMaxWidth().padding(12.dp)) {
                        Text("Предпросмотр", color = MaterialTheme.colorScheme.onSurface,
                            fontWeight = FontWeight.SemiBold)
                        Spacer(Modifier.height(7.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalAlignment = Alignment.CenterVertically) {
                            Box(Modifier.size(24.dp).clip(CircleShape)
                                .background(if (scheme == 0) Color(0xFFFF4DB8) else MaterialTheme.colorScheme.primary))
                            Box(Modifier.size(24.dp).clip(CircleShape)
                                .background(MaterialTheme.colorScheme.secondary))
                            Box(Modifier.size(24.dp).clip(CircleShape)
                                .background(MaterialTheme.colorScheme.tertiary))
                            Text("YAGODKA NEXT", color = MaterialTheme.colorScheme.onSurface)
                        }
                        Text("Карточка · текст · акцент", color = MaterialTheme.colorScheme.onSurfaceVariant,
                            fontSize = 12.sp)
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = {
                onApply(listOf(
                    SettingsKeys.KEY_APPEARANCE_DARK_MODE to mode,
                    SettingsKeys.KEY_APPEARANCE_AMOLED_THEME to amoled,
                    SettingsKeys.KEY_USE_DYNAMIC_COLORS to dynamic,
                    SettingsKeys.KEY_COLOR_SCHEME to scheme,
                    SettingsKeys.KEY_USE_SYSTEM_FONT to systemFont,
                    SettingsKeys.KEY_USE_BLUR to blur,
                    SettingsKeys.KEY_MORE_ANIMATIONS to animations
                ))
            }) { Text("Применить") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Отмена") } },
        containerColor = MaterialTheme.colorScheme.surface,
        titleContentColor = MaterialTheme.colorScheme.onSurface,
        textContentColor = MaterialTheme.colorScheme.onSurface
    )
}

@Composable
private fun ThemeEditorSwitch(
    title: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(title, color = MaterialTheme.colorScheme.onSurface, fontSize = 13.sp,
            modifier = Modifier.weight(1f))
        Switch(checked = checked, onCheckedChange = onCheckedChange)
    }
}
'''
    if "private fun YagodkaThemeEditor" not in s:
        s += component
    return s
edit(base + "presentation/SettingsScreen.kt", patch_theme_screen, "SettingsScreen")

def unforce_dark(s):
    s = s.replace("YagodkaGlassTokens.ForceBrandDarkTheme || appForceDarkMode ||", "appForceDarkMode ||")
    return s
edit("core/ui/src/main/kotlin/dev/meloda/fast/ui/util/Extensions.kt", unforce_dark, "Theme mode")

print("YAGODKA NEXT appearance editor installed.")
