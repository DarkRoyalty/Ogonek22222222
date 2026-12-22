#!/usr/bin/env python3
"""Apply the approved YAGODKA NEXT Neon UI system app-wide.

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
MARKER = "YAGODKA NEXT NEON UI palette"


def read(path: Path) -> str:
    if not path.exists():
        raise RuntimeError(f"{path} was not found; cannot apply the Neon UI theme.")
    return path.read_text(encoding="utf-8")


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if source.count(old) != 1:
        raise RuntimeError(f"Neon UI theme anchor not found exactly once: {label}")
    return source.replace(old, new, 1)


# ---------------------------------------------------------------- shared tokens
tokens_path = theme_dir / "YagodkaGlassTokens.kt"
tokens = read(tokens_path)
if "ForceBrandDarkTheme" not in tokens:
    tokens = replace_once(tokens, "object YagodkaGlassTokens {\n",
        "object YagodkaGlassTokens {\n"
        "    /** The approved YAGODKA NEXT 2.0 design is dark-only; keep the brand palette on every device. */\n"
        "    val ForceBrandDarkTheme: Boolean = true\n", "tokens object")
    tokens = re.sub(r"val Accent = Color\(0x[0-9A-Fa-f]{8}\)", "val Accent = Color(0xFFE843C5)", tokens, count=1)
    tokens = re.sub(r"val AccentSoft = Color\(0x[0-9A-Fa-f]{8}\)", "val AccentSoft = Color(0xFFB8B3C4)\n    val AccentPink = Color(0xFFE843C5)\n    val GlowPink = Color(0xFFC1359B)\n    val GlowViolet = Color(0xFF9B2FAE)\n    val GlowMagenta = Color(0xFFE02FC9)\n    val NeonStroke = Color(0x666E6A78)\n    val PanelDark = Color(0xF21A1520)\n    val CardDark = Color(0xD91E1B24)", tokens, count=1)
    tokens = re.sub(r"val GlassDark = Color\(0x[0-9A-Fa-f]{8}\)", "val GlassDark = Color(0xD91E1B24)", tokens, count=1)
    tokens = re.sub(r"val GlassStrokeDark = Color\(0x[0-9A-Fa-f]{8}\)", "val GlassStrokeDark = Color(0x336E6A78)", tokens, count=1)
    tokens = tokens.replace("val CardRadius = 22.dp", "val CardRadius = 24.dp")
    tokens_path.write_text(tokens, encoding="utf-8")


# Re-apply the approved palette on every run, including when the marker already exists.
tokens = re.sub(r"val Accent = Color\\(0x[0-9A-Fa-f]{8}\\)", "val Accent = Color(0xFFFF4DB8)", tokens, count=1)
tokens = re.sub(r"val AccentSoft = Color\\(0x[0-9A-Fa-f]{8}\\)", "val AccentSoft = Color(0xFFB8A8C2)", tokens, count=1)
tokens = re.sub(r"val AccentPink = Color\\(0x[0-9A-Fa-f]{8}\\)", "val AccentPink = Color(0xFFFF4DB8)", tokens, count=1)
tokens = re.sub(r"val GlowPink = Color\\(0x[0-9A-Fa-f]{8}\\)", "val GlowPink = Color(0xFFFF4DB8)", tokens, count=1)
tokens = re.sub(r"val GlowViolet = Color\\(0x[0-9A-Fa-f]{8}\\)", "val GlowViolet = Color(0xFFB03AE0)", tokens, count=1)
tokens = re.sub(r"val GlowMagenta = Color\\(0x[0-9A-Fa-f]{8}\\)", "val GlowMagenta = Color(0xFF7A2BD9)", tokens, count=1)
tokens = re.sub(r"val NeonStroke = Color\\(0x[0-9A-Fa-f]{8}\\)", "val NeonStroke = Color(0x29FF8CDC)", tokens, count=1)
tokens = re.sub(r"val PanelDark = Color\\(0x[0-9A-Fa-f]{8}\\)", "val PanelDark = Color(0x080E0810)", tokens, count=1)
tokens = re.sub(r"val CardDark = Color\\(0x[0-9A-Fa-f]{8}\\)", "val CardDark = Color(0x08FFFFFF)", tokens, count=1)
tokens = re.sub(r"val GlassDark = Color\\(0x[0-9A-Fa-f]{8}\\)", "val GlassDark = Color(0x08FFFFFF)", tokens, count=1)
tokens = re.sub(r"val GlassStrokeDark = Color\\(0x[0-9A-Fa-f]{8}\\)", "val GlassStrokeDark = Color(0x29FF8CDC)", tokens, count=1)
tokens = tokens.replace("val CardRadius = 22.dp", "val CardRadius = 24.dp")
tokens_path.write_text(tokens, encoding="utf-8")

# ---------------------------------------------------------------- legacy palette object
presets_path = theme_dir / "YagodkaThemePresets.kt"
presets = read(presets_path)
palette_old = re.search(r"object YagodkaPalette \{.*?\n\}", presets, re.S)
if not palette_old:
    raise RuntimeError("YagodkaPalette object not found")
presets = presets.replace(palette_old.group(0), '''object YagodkaPalette {
    val Accent = Color(0xFFFF4DB8)
    val AccentSoft = Color(0xFFB8A8C2)
    val Muted = Color(0xFF7A6A85)
    val Surface = Color(0xFF0E0810)
    val RailIndicator = Color(0xFFB03AE0)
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
    violet = '''            // ''' + MARKER + ''': near-black plum surfaces, electric pink/violet glow, cyan edge highlights.
            scheme.copy(
                primary = Color(0xFFE843C5), onPrimary = Color(0xFFFFFFFF),
                primaryContainer = Color(0xFF6D245D), onPrimaryContainer = Color(0xFFFFE5F7),
                inversePrimary = Color(0xFFFF70D5),
                secondary = Color(0xFF9B2FAE), onSecondary = Color(0xFFFFFFFF),
                secondaryContainer = Color(0xFF48234F), onSecondaryContainer = Color(0xFFF8DDFB),
                tertiary = Color(0xFFC1359B), onTertiary = Color(0xFFFFFFFF),
                tertiaryContainer = Color(0xFF51213F), onTertiaryContainer = Color(0xFFFFE2F5),
                background = Color(0xFF121016), onBackground = Color(0xFFFFFFFF),
                surface = Color(0xFF1A1520), onSurface = Color(0xFFFFFFFF),
                surfaceVariant = Color(0xFF23202A), onSurfaceVariant = Color(0xFFB8B3C4),
                surfaceDim = Color(0xFF121016), surfaceBright = Color(0xFF3B2A40),
                surfaceContainerLowest = Color(0xFF121016), surfaceContainerLow = Color(0xFF1A1520),
                surfaceContainer = Color(0xFF1E1B24), surfaceContainerHigh = Color(0xFF23202A),
                surfaceContainerHighest = Color(0xFF2A2632),
                outline = Color(0xFFE843C5), outlineVariant = Color(0x666E6A78),
                scrim = Color(0xFF09070D),
                inverseSurface = Color(0xFFF7ECFF), inverseOnSurface = Color(0xFF21152D)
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

# Keep Settings honest: the approved dark Neon UI brand palette is fixed for this UI pass.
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
    r'title = UiText\.Resource\(R\.string\.settings_appearance_title\)'
)
settings_vm, title_replaced = appearance_title_pattern.subn(
    'title = UiText.Simple("Внешний вид · Neon UI")',
    settings_vm,
    count=1
)
if title_replaced == 1:
    settings_vm_path.write_text(settings_vm, encoding="utf-8")
else:
    print("Settings appearance title uses a different upstream representation; keeping the existing label.")

print("YAGODKA NEXT purple-pink Neon UI palette applied")
