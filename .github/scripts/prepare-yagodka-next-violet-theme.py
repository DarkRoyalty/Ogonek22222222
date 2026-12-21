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
    tokens = re.sub(r"val Accent = Color\(0x[0-9A-Fa-f]{8}\)", "val Accent = Color(0xFFB238F5)", tokens, count=1)
    tokens = re.sub(r"val AccentSoft = Color\(0x[0-9A-Fa-f]{8}\)", "val AccentSoft = Color(0xFFE3A6FF)\n    val AccentPink = Color(0xFFFF4DB8)\n    val GlowPink = Color(0xFFFF2EAA)\n    val GlowViolet = Color(0xFF8A35FF)\n    val GlowMagenta = Color(0xFFFF5BBE)\n    val NeonStroke = Color(0xCCB84BFF)\n    val PanelDark = Color(0xF20C0717)\n    val CardDark = Color(0xD91B102B)", tokens, count=1)
    tokens = re.sub(r"val GlassDark = Color\(0x[0-9A-Fa-f]{8}\)", "val GlassDark = Color(0xD91B102B)", tokens, count=1)
    tokens = re.sub(r"val GlassStrokeDark = Color\(0x[0-9A-Fa-f]{8}\)", "val GlassStrokeDark = Color(0x998D39B4)", tokens, count=1)
    tokens = tokens.replace("val CardRadius = 22.dp", "val CardRadius = 24.dp")
    tokens_path.write_text(tokens, encoding="utf-8")

# ---------------------------------------------------------------- legacy palette object
presets_path = theme_dir / "YagodkaThemePresets.kt"
presets = read(presets_path)
palette_old = re.search(r"object YagodkaPalette \{.*?\n\}", presets, re.S)
if not palette_old:
    raise RuntimeError("YagodkaPalette object not found")
presets = presets.replace(palette_old.group(0), '''object YagodkaPalette {
    val Accent = Color(0xFFFF35B8)
    val AccentSoft = Color(0xFFE3A6FF)
    val Muted = Color(0xFFC9B8DA)
    val Surface = Color(0xFF10091B)
    val RailIndicator = Color(0xFF6724A8)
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
                primary = Color(0xFFB238F5), onPrimary = Color(0xFFFFFFFF),
                primaryContainer = Color(0xFF6320A0), onPrimaryContainer = Color(0xFFF6DDFF),
                inversePrimary = Color(0xFFFF58B8),
                secondary = Color(0xFFFF4DB8), onSecondary = Color(0xFF350A2B),
                secondaryContainer = Color(0xFF4C1C53), onSecondaryContainer = Color(0xFFFFE1F4),
                tertiary = Color(0xFFFF5BBE), onTertiary = Color(0xFF3B0C2C),
                tertiaryContainer = Color(0xFF4A236A), onTertiaryContainer = Color(0xFFF5DCFF),
                background = Color(0xFF08050E), onBackground = Color(0xFFFFF5FF),
                surface = Color(0xFF140B1D), onSurface = Color(0xFFFFF5FF),
                surfaceVariant = Color(0xFF24152F), onSurfaceVariant = Color(0xFFE0D0EF),
                surfaceDim = Color(0xFF08050E), surfaceBright = Color(0xFF38234C),
                surfaceContainerLowest = Color(0xFF07040D), surfaceContainerLow = Color(0xFF10091A),
                surfaceContainer = Color(0xFF180F25), surfaceContainerHigh = Color(0xFF211431),
                surfaceContainerHighest = Color(0xFF2B1A3F),
                outline = Color(0xFFC84BFF), outlineVariant = Color(0x998D39B4),
                scrim = Color(0xFF030107),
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
