#!/usr/bin/env python3
"""Apply the approved YAGODKA NEXT 2.0 plum-black / violet palette app-wide.

Runs after every other design script, because prepare-yagodka.py injects a strawberry-pink
`scheme.copy(...)` block into AppTheme.kt that would otherwise win over any palette file.
The approved mockup is dark-only, so the brand dark theme is forced and Android dynamic colors
are bypassed (they would replace the brand palette on Android 12+).
"""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
theme_dir = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme"
MARKER = "YAGODKA NEXT 2.0 violet palette"


def read(path: Path) -> str:
    if not path.exists():
        raise RuntimeError(f"{path} was not found; cannot apply the violet theme.")
    return path.read_text(encoding="utf-8")


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if source.count(old) != 1:
        raise RuntimeError(f"Violet theme anchor not found exactly once: {label}")
    return source.replace(old, new, 1)


# ---------------------------------------------------------------- shared tokens
tokens_path = theme_dir / "YagodkaGlassTokens.kt"
tokens = read(tokens_path)
if "ForceBrandDarkTheme" not in tokens:
    tokens = replace_once(tokens, "object YagodkaGlassTokens {\n",
        "object YagodkaGlassTokens {\n"
        "    /** The approved YAGODKA NEXT 2.0 design is dark-only; keep the brand palette on every device. */\n"
        "    val ForceBrandDarkTheme: Boolean = true\n", "tokens object")
    tokens = re.sub(r"val Accent = Color\(0x[0-9A-Fa-f]{8}\)", "val Accent = Color(0xFF8E3BFF)", tokens, count=1)
    tokens = re.sub(r"val AccentSoft = Color\(0x[0-9A-Fa-f]{8}\)", "val AccentSoft = Color(0xFFB77CFF)\n    val AccentPink = Color(0xFFFF7BB5)\n    val PanelDark = Color(0xFF110C1C)\n    val CardDark = Color(0xFF1B1529)", tokens, count=1)
    tokens = re.sub(r"val GlassDark = Color\(0x[0-9A-Fa-f]{8}\)", "val GlassDark = Color(0xCC1A1230)", tokens, count=1)
    tokens = re.sub(r"val GlassStrokeDark = Color\(0x[0-9A-Fa-f]{8}\)", "val GlassStrokeDark = Color(0x55B77CFF)", tokens, count=1)
    tokens = tokens.replace("val CardRadius = 22.dp", "val CardRadius = 24.dp")
    tokens_path.write_text(tokens, encoding="utf-8")

# ---------------------------------------------------------------- legacy palette object
presets_path = theme_dir / "YagodkaThemePresets.kt"
presets = read(presets_path)
palette_old = re.search(r"object YagodkaPalette \{.*?\n\}", presets, re.S)
if not palette_old:
    raise RuntimeError("YagodkaPalette object not found")
presets = presets.replace(palette_old.group(0), '''object YagodkaPalette {
    val Accent = Color(0xFFA463FF)
    val AccentSoft = Color(0xFFC39BFF)
    val Muted = Color(0xFFB4A9C9)
    val Surface = Color(0xFF130E1F)
    val RailIndicator = Color(0xFF4A2398)
}''', 1)
presets_path.write_text(presets, encoding="utf-8")

# ---------------------------------------------------------------- AppTheme
app_theme_path = theme_dir / "AppTheme.kt"
app_theme = read(app_theme_path)
if MARKER not in app_theme:
    app_theme = replace_once(
        app_theme,
        "useDynamicColors && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {",
        "!YagodkaGlassTokens.ForceBrandDarkTheme && useDynamicColors && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {",
        "dynamic colors gate",
    )
    dark_block = re.compile(
        r"(        val yagodkaScheme = if \(useDarkTheme\) \{\n)            scheme\.copy\(\n.*?\n            \)\n(        \} else \{)",
        re.S,
    )
    if len(dark_block.findall(app_theme)) != 1:
        raise RuntimeError("AppTheme dark scheme block not found exactly once")
    violet = '''            // ''' + MARKER + ''': plum-black surfaces, violet accent, strawberry-pink highlights.
            scheme.copy(
                primary = Color(0xFFA463FF), onPrimary = Color(0xFF260A55),
                primaryContainer = Color(0xFF5B2AB8), onPrimaryContainer = Color(0xFFF4EEFF),
                inversePrimary = Color(0xFF6A2BD9),
                secondary = Color(0xFFC9B6F0), onSecondary = Color(0xFF2A1B47),
                secondaryContainer = Color(0xFF4A2398), onSecondaryContainer = Color(0xFFF4EEFF),
                tertiary = Color(0xFFFF7BB5), onTertiary = Color(0xFF45102B),
                tertiaryContainer = Color(0xFF5A1E48), onTertiaryContainer = Color(0xFFFFD9EA),
                background = Color(0xFF0C0813), onBackground = Color(0xFFF4EEFF),
                surface = Color(0xFF130E1F), onSurface = Color(0xFFF4EEFF),
                surfaceVariant = Color(0xFF241A38), onSurfaceVariant = Color(0xFFB9AECE),
                surfaceDim = Color(0xFF0C0813), surfaceBright = Color(0xFF30244A),
                surfaceContainerLowest = Color(0xFF09060F), surfaceContainerLow = Color(0xFF110C1C),
                surfaceContainer = Color(0xFF171024), surfaceContainerHigh = Color(0xFF1F1730),
                surfaceContainerHighest = Color(0xFF281E3D),
                outline = Color(0xFF7A6B99), outlineVariant = Color(0xFF3A2D57),
                scrim = Color(0xFF050009),
                inverseSurface = Color(0xFFF4EEFF), inverseOnSurface = Color(0xFF21182F)
            )
'''
    app_theme = dark_block.sub(lambda m: m.group(1) + violet + m.group(2), app_theme, count=1)
    app_theme_path.write_text(app_theme, encoding="utf-8")

# ---------------------------------------------------------------- force the dark switch at its source
extensions = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/util/Extensions.kt"
ext = read(extensions)
if "ForceBrandDarkTheme" not in ext:
    ext = replace_once(ext, "    return appForceDarkMode ||",
                       "    return YagodkaGlassTokens.ForceBrandDarkTheme || appForceDarkMode ||", "dark mode switch")
    first_import = re.search(r"^import .+$", ext, re.M)
    if not first_import:
        raise RuntimeError("Extensions.kt has no imports")
    ext = ext[:first_import.start()] + "import dev.meloda.fast.ui.theme.YagodkaGlassTokens\n" + ext[first_import.start():]
    extensions.write_text(ext, encoding="utf-8")

# Keep Settings honest: the approved dark violet brand palette is fixed for this UI pass.
# Hide controls that would promise a theme change but are intentionally overridden by this palette.
settings_vm_path = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt"
settings_vm = read(settings_vm_path)
appearance_pattern = re.compile(r"        val appearanceList = listOf\(\n.*?\n        \)", re.S)
appearance_replacement = """        val appearanceList = listOf(
            appearanceTitle,
            appearanceMultiline,
            appearanceUseSystemFont,
            appearanceLanguage
        )"""
appearance_match = appearance_pattern.search(settings_vm)
if not appearance_match:
    raise RuntimeError("Settings appearance list was not found.")
if any(control in appearance_match.group(0) for control in (
    "appearanceDarkTheme",
    "appearanceUseAmoledDarkTheme",
    "appearanceUseDynamicColors",
    "appearanceColorScheme"
)):
    settings_vm, replaced = appearance_pattern.subn(appearance_replacement, settings_vm, count=1)
    if replaced != 1:
        raise RuntimeError("Could not lock non-functional theme controls in Settings.")
settings_vm_path.write_text(settings_vm, encoding="utf-8")

appearance_title_pattern = re.compile(
    r'(val appearanceTitle = SettingsItem\\.Title\\(.*?title = )UiText\\.Resource\\(R\\.string\\.settings_appearance_title\\)',
    re.S
)
settings_vm, title_replaced = appearance_title_pattern.subn(
    r'\\1UiText.Simple("Внешний вид · фиолетовая тема")',
    settings_vm,
    count=1
)
if title_replaced != 1:
    raise RuntimeError("Could not label the fixed violet theme in Settings.")
settings_vm_path.write_text(settings_vm, encoding="utf-8")

print("YAGODKA NEXT 2.0 violet palette applied")
