#!/usr/bin/env python3
"""Apply the YAGODKA NEXT Neon Glass / Compact / Smooth design-system baseline."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

palette = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/ClassicColorScheme.kt"
palette.parent.mkdir(parents=True, exist_ok=True)
palette.write_text(r'''package dev.meloda.fast.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

/** YAGODKA NEXT Glass palette: berry accents over translucent plum surfaces. */
object ClassicColorScheme {
    val lightScheme = lightColorScheme(
        primary = Color(0xFF8F3D68), onPrimary = Color(0xFFFFFFFF),
        primaryContainer = Color(0xFFF6D8E7), onPrimaryContainer = Color(0xFF351327),
        secondary = Color(0xFF70546C), onSecondary = Color(0xFFFFFFFF),
        secondaryContainer = Color(0xFFEEDDEA), onSecondaryContainer = Color(0xFF2C1B2B),
        tertiary = Color(0xFF795C83), onTertiary = Color(0xFFFFFFFF),
        tertiaryContainer = Color(0xFFEEDCF4), onTertiaryContainer = Color(0xFF2E1B37),
        error = Color(0xFFBA1A1A), onError = Color(0xFFFFFFFF),
        errorContainer = Color(0xFFFFDAD6), onErrorContainer = Color(0xFF410002),
        background = Color(0xFFF7F1F8), onBackground = Color(0xFF241B28),
        surface = Color(0xE8FCF9FC), onSurface = Color(0xFF241B28),
        surfaceVariant = Color(0xDDECE2EF), onSurfaceVariant = Color(0xFF514454),
        outline = Color(0xFF8B788D), outlineVariant = Color(0x80A68FA7),
        scrim = Color(0x660D0710), inverseSurface = Color(0xFF352A39),
        inverseOnSurface = Color(0xFFF8EDF8), inversePrimary = Color(0xFFF1B6D1),
        surfaceDim = Color(0xFFE5DCE8), surfaceBright = Color(0xFFFFFAFF),
        surfaceContainerLowest = Color(0xFFFFFFFF), surfaceContainerLow = Color(0xFFF8F0FA),
        surfaceContainer = Color(0xFFEFE5F2), surfaceContainerHigh = Color(0xFFE8DDED),
        surfaceContainerHighest = Color(0xFFDFD3E5)
    )
    val darkScheme = darkColorScheme(
        primary = Color(0xFFF0B0CF), onPrimary = Color(0xFF4F1C3A),
        primaryContainer = Color(0xFF713451), onPrimaryContainer = Color(0xFFFFD9EA),
        secondary = Color(0xFFD8BBD3), onSecondary = Color(0xFF3D2B3D),
        secondaryContainer = Color(0xFF584156), onSecondaryContainer = Color(0xFFF3DDED),
        tertiary = Color(0xFFD9B8E5), onTertiary = Color(0xFF42294D),
        tertiaryContainer = Color(0xFF5A3D65), onTertiaryContainer = Color(0xFFF5DDFD),
        error = Color(0xFFFFB4AB), onError = Color(0xFF690005),
        errorContainer = Color(0xFF93000A), onErrorContainer = Color(0xFFFFDAD6),
        background = Color(0xFF151019), onBackground = Color(0xFFF2E9F3),
        surface = Color(0xE6221928), onSurface = Color(0xFFF2E9F3),
        surfaceVariant = Color(0xCC392D40), onSurfaceVariant = Color(0xFFD6C5D9),
        outline = Color(0xFF9C879F), outlineVariant = Color(0x665F4C66),
        scrim = Color(0x99090010), inverseSurface = Color(0xFFF2E9F3),
        inverseOnSurface = Color(0xFF34283A), inversePrimary = Color(0xFF8F3D68),
        surfaceDim = Color(0xFF151019), surfaceBright = Color(0xFF403346),
        surfaceContainerLowest = Color(0xFF100B13), surfaceContainerLow = Color(0xFF211925),
        surfaceContainer = Color(0xFF271F2D), surfaceContainerHigh = Color(0xFF332A39),
        surfaceContainerHighest = Color(0xFF3E3445)
    )
}
''', encoding="utf-8")

# Preserve the Glass treatment when the user changes the color preset.
presets = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt"
if presets.exists():
    source = presets.read_text(encoding="utf-8")
    source = re.sub(
        r"(surface\s*=\s*)Color\(0xFF([0-9A-Fa-f]{6})\)",
        r"\1Color(0xE6\2)",
        source
    )
    source = re.sub(
        r"(surfaceVariant\s*=\s*)Color\(0xFF([0-9A-Fa-f]{6})\)",
        r"\1Color(0xCC\2)",
        source
    )
    source = source.replace("surface = Color.White", "surface = Color(0xE6FFFFFF)")
    presets.write_text(source, encoding="utf-8")

tokens = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaGlassTokens.kt"
tokens.write_text(r'''package dev.meloda.fast.ui.theme

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

/** Shared visual constants for the selected Glass / Compact / Smooth profile. */
object YagodkaGlassTokens {
    val Accent = Color(0xFFB85D88)
    val AccentSoft = Color(0xFFF1B6D1)
    val GlassLight = Color(0xBFFFFFFF)
    val GlassDark = Color(0xCC241B2D)
    val GlassStrokeLight = Color(0x80FFFFFF)
    val GlassStrokeDark = Color(0x40F4DDF2)
    val ScreenHorizontal = 14.dp
    val ScreenVertical = 12.dp
    val SectionSpacing = 12.dp
    val CardPadding = 14.dp
    val CardRadius = 22.dp
    const val MotionFastMillis = 180
    const val MotionStandardMillis = 320
    const val MotionSlowMillis = 440
}
''', encoding="utf-8")

glass = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaGlassSurface.kt"
glass.parent.mkdir(parents=True, exist_ok=True)
glass.write_text(r'''package dev.meloda.fast.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/** Reusable translucent glass panel with a fine outline and restrained elevation. */
@Composable
fun YagodkaGlassSurface(
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(22.dp),
    contentPadding: PaddingValues = PaddingValues(14.dp),
    tonalElevation: Dp = 0.dp,
    shadowElevation: Dp = 8.dp,
    content: @Composable ColumnScope.() -> Unit
) {
    Surface(
        modifier = modifier,
        shape = shape,
        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f),
        contentColor = MaterialTheme.colorScheme.onSurface,
        tonalElevation = tonalElevation,
        shadowElevation = shadowElevation,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.48f))
    ) {
        Column(Modifier.padding(contentPadding), content = content)
    }
}
''', encoding="utf-8")

# Compact, translucent Home cards. Existing real VK actions and destinations remain unchanged.
home = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
if home.exists():
    source = home.read_text(encoding="utf-8")
    source = source.replace("contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp),",
                            "contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp),")
    source = source.replace("verticalArrangement = Arrangement.spacedBy(18.dp)",
                            "verticalArrangement = Arrangement.spacedBy(12.dp)")
    source = source.replace("modifier = Modifier.padding(horizontal = 22.dp, vertical = 23.dp),",
                            "modifier = Modifier.padding(horizontal = 18.dp, vertical = 18.dp),")
    source = source.replace("color = MaterialTheme.colorScheme.surface,\n                shape = RoundedCornerShape(20.dp)",
                            "color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),\n                shape = RoundedCornerShape(20.dp)")
    if "import androidx.compose.foundation.BorderStroke" not in source:
        source = source.replace("import androidx.compose.foundation.background\n",
                                "import androidx.compose.foundation.background\nimport androidx.compose.foundation.BorderStroke\n")
    source = source.replace(
        "shape = RoundedCornerShape(23.dp),\n        colors = CardDefaults.cardColors(\n            containerColor = MaterialTheme.colorScheme.surfaceVariant\n        ),\n        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)",
        "shape = RoundedCornerShape(23.dp),\n        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.48f)),\n        colors = CardDefaults.cardColors(\n            containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.76f)\n        ),\n        elevation = CardDefaults.cardElevation(defaultElevation = 8.dp)"
    )
    home.write_text(source, encoding="utf-8")

# Compact is the persisted default; Smooth uses the combined slide/fade transition at 320 ms.
settings_keys = root / "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt"
if settings_keys.exists():
    source = settings_keys.read_text(encoding="utf-8")
    source = source.replace(
        "const val DEFAULT_YAGODKA_INTERFACE_SCALE = 1.0f",
        "const val DEFAULT_YAGODKA_INTERFACE_SCALE = 0.95f"
    ).replace(
        "const val DEFAULT_YAGODKA_ANIMATION_DURATION = 200",
        "const val DEFAULT_YAGODKA_ANIMATION_DURATION = 320"
    )
    settings_keys.write_text(source, encoding="utf-8")

# Keep the drawer connected to the persisted animation engine rather than hard-coding motion.
main = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
if main.exists():
    source = main.read_text(encoding="utf-8")
    if "import androidx.lifecycle.compose.collectAsStateWithLifecycle" not in source:
        source = source.replace(
            "import androidx.compose.runtime.Composable\n",
            "import androidx.compose.runtime.Composable\n"
            "import androidx.lifecycle.compose.collectAsStateWithLifecycle\n"
            "import dev.meloda.fast.datastore.UserSettings\n"
            "import org.koin.compose.koinInject\n"
        )
    source = source.replace(
        "    val theme = LocalThemeConfig.current\n",
        "    val theme = LocalThemeConfig.current\n"
        "    val userSettings: UserSettings = koinInject()\n"
        "    val yagodkaAnimationsEnabled by userSettings.yagodkaAnimationsEnabled.collectAsStateWithLifecycle()\n"
        "    val yagodkaAnimationStyle by userSettings.yagodkaAnimationStyle.collectAsStateWithLifecycle()\n"
        "    val yagodkaAnimationDuration by userSettings.yagodkaAnimationDuration.collectAsStateWithLifecycle()\n"
    )
    source = source.replace(
        "enterTransition = { fadeIn(animationSpec = tween(200)) },",
        "enterTransition = { yagodkaEnterTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) },"
    ).replace(
        "exitTransition = { fadeOut(animationSpec = tween(200)) }",
        "exitTransition = { yagodkaExitTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) }"
    )
    source = source.replace("drawerContainerColor = Color(0xFF211725),",
                            "drawerContainerColor = Color(0xE6211725),")
    source = source.replace(".padding(horizontal = 10.dp, vertical = 12.dp).verticalScroll",
                            ".padding(horizontal = 8.dp, vertical = 8.dp).verticalScroll")
    main.write_text(source, encoding="utf-8")

# Apply the translucent glass treatment to the branded VK sign-in and 2FA panels.
login = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt"
if login.exists():
    source = login.read_text(encoding="utf-8")
    if "import androidx.compose.foundation.BorderStroke" not in source:
        source = source.replace(
            "import androidx.compose.foundation.background\n",
            "import androidx.compose.foundation.background\nimport androidx.compose.foundation.BorderStroke\n"
        )
    source = source.replace(
        "color = MaterialTheme.colorScheme.surface,\n                    tonalElevation = 5.dp",
        "color = MaterialTheme.colorScheme.surface.copy(alpha = 0.80f),\n                    tonalElevation = 1.dp,\n                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.52f))"
    )
    source = source.replace(
        ".background(MaterialTheme.colorScheme.surface, RoundedCornerShape(26.dp))",
        ".background(MaterialTheme.colorScheme.surface.copy(alpha = 0.80f), RoundedCornerShape(26.dp))"
    )
    login.write_text(source, encoding="utf-8")

# Harmonize existing VK cards and panels across the already-installed screens.
# The content and action handlers are untouched; only surface treatment changes.
for folder in (root / "app", root / "feature", root / "features"):
    if not folder.exists():
        continue
    for kotlin_file in folder.rglob("*.kt"):
        source = kotlin_file.read_text(encoding="utf-8")
        updated = source.replace(
            "containerColor = MaterialTheme.colorScheme.surfaceVariant",
            "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.76f)"
        ).replace(
            "color = MaterialTheme.colorScheme.surfaceVariant",
            "color = MaterialTheme.colorScheme.surface.copy(alpha = 0.76f)"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.surface,",
            "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f),"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.background,",
            "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f),"
        ).replace(
            "color = MaterialTheme.colorScheme.surface,",
            "color = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f),"
        ).replace(
            "color = MaterialTheme.colorScheme.background,",
            "color = MaterialTheme.colorScheme.background.copy(alpha = 0.84f),"
        ).replace(
            "CardDefaults.cardElevation(defaultElevation = 1.dp)",
            "CardDefaults.cardElevation(defaultElevation = 5.dp)"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.background,",
            "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f),"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.surface,",
            "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f),"
        ).replace(
            "verticalArrangement = Arrangement.spacedBy(16.dp)",
            "verticalArrangement = Arrangement.spacedBy(12.dp)"
        ).replace(
            "verticalArrangement = Arrangement.spacedBy(18.dp)",
            "verticalArrangement = Arrangement.spacedBy(12.dp)"
        ).replace(
            "contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp)",
            "contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp)"
        ).replace(
            "contentPadding = PaddingValues(18.dp)",
            "contentPadding = PaddingValues(14.dp)"
        )
        if updated != source:
            kotlin_file.write_text(updated, encoding="utf-8")

# Apply the glass backdrop behind every destination. Screen scaffolds and cards are
# translucent so the same backdrop is visible throughout the app, not only on Home.
main = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
if main.exists():
    source = main.read_text(encoding="utf-8")
    if "import androidx.compose.foundation.Canvas\\n" not in source:
        source = source.replace(
            "import androidx.compose.foundation.background\\n",
            "import androidx.compose.foundation.background\\nimport androidx.compose.foundation.Canvas\\n",
            1
        )
    if "import androidx.compose.ui.geometry.Offset\\n" not in source:
        source = source.replace(
            "import androidx.compose.ui.graphics.Brush\\n",
            "import androidx.compose.ui.geometry.Offset\\nimport androidx.compose.ui.graphics.Brush\\n",
            1
        )
    source = source.replace(
        "Box(modifier = Modifier.fillMaxSize()) {",
        """Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(
                        Brush.linearGradient(
                            listOf(
                                Color(0xFF08050E),
                                Color(0xFF1B0B29),
                                Color(0xFF10091A),
                                Color(0xFF1A0B22)
                            )
                        )
                    )
            ) {
                Canvas(modifier = Modifier.fillMaxSize()) {
                    drawCircle(
                        brush = Brush.radialGradient(
                            colors = listOf(Color(0x77FF2EAA), Color.Transparent),
                            center = Offset(size.width * 0.18f, size.height * 0.14f),
                            radius = size.width * 0.76f
                        ),
                        radius = size.width * 0.76f,
                        center = Offset(size.width * 0.18f, size.height * 0.14f)
                    )
                    drawCircle(
                        brush = Brush.radialGradient(
                            colors = listOf(Color(0x668A35FF), Color.Transparent),
                            center = Offset(size.width * 0.94f, size.height * 0.56f),
                            radius = size.width * 0.70f
                        ),
                        radius = size.width * 0.70f,
                        center = Offset(size.width * 0.94f, size.height * 0.56f)
                    )
                    drawCircle(
                        brush = Brush.radialGradient(
                            colors = listOf(Color(0x33FF5BBE), Color.Transparent),
                            center = Offset(size.width * 0.52f, size.height * 0.98f),
                            radius = size.width * 0.62f
                        ),
                        radius = size.width * 0.62f,
                        center = Offset(size.width * 0.52f, size.height * 0.98f)
                    )
                }
            }""",
        1
    )
    source = source.replace(
        "containerColor = MaterialTheme.colorScheme.background",
        "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f)"
    )
    main.write_text(source, encoding="utf-8")

# Reuse the same compact spacing and glass elevation in screens created by
# earlier feature installers; do not replace their VK state or action handlers.
for folder in (root / "app", root / "feature", root / "features"):
    if not folder.exists():
        continue
    for kotlin_file in folder.rglob("*.kt"):
        source = kotlin_file.read_text(encoding="utf-8")
        updated = source.replace(
            "contentPadding = PaddingValues(horizontal = 20.dp, vertical = 20.dp)",
            "contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp)"
        ).replace(
            "verticalArrangement = Arrangement.spacedBy(20.dp)",
            "verticalArrangement = Arrangement.spacedBy(12.dp)"
        ).replace(
            "horizontal = 20.dp, vertical = 18.dp",
            "horizontal = 14.dp, vertical = 12.dp"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.surfaceVariant",
            "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)"
        ).replace(
            "CardDefaults.cardElevation(defaultElevation = 1.dp)",
            "CardDefaults.cardElevation(defaultElevation = 5.dp)"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.background,",
            "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f),"
        )
        if updated != source:
            kotlin_file.write_text(updated, encoding="utf-8")


# Add a consistent hairline glass outline to Material 3 cards in every screen module.
# Parse balanced Card(...) calls so nested shapes/colors lambdas are not truncated.
def card_call_end(source: str, opening: int) -> int:
    depth = 0
    quote = None
    escaped = False
    line_comment = False
    block_comment = False
    index = opening
    while index < len(source):
        char = source[index]
        nxt = source[index + 1] if index + 1 < len(source) else ""
        if line_comment:
            if char == "\n":
                line_comment = False
        elif block_comment:
            if char == "*" and nxt == "/":
                block_comment = False
                index += 1
        elif quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
        elif char == "/" and nxt == "/":
            line_comment = True
            index += 1
        elif char == "/" and nxt == "*":
            block_comment = True
            index += 1
        elif char in ('"', "'"):
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return -1

for folder in (root / "app", root / "feature", root / "features"):
    if not folder.exists():
        continue
    for kotlin_file in folder.rglob("*.kt"):
        source = kotlin_file.read_text(encoding="utf-8")
        if "import androidx.compose.material3.Card" not in source:
            continue
        if "MaterialTheme.colorScheme.outlineVariant" not in source and "MaterialTheme" not in source:
            continue
        matches = list(re.finditer(r"\bCard\s*\(", source))
        changed = False
        for match in reversed(matches):
            opening = source.find("(", match.start(), match.end())
            closing = card_call_end(source, opening)
            if closing < 0:
                continue
            params = source[opening + 1:closing]
            if "border =" in params:
                continue
            border_arg = "border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.46f))"
            colors_match = re.search(r"(?m)^(\s*)colors\s*=", params)
            if colors_match:
                insertion = opening + 1 + colors_match.start()
                indent = colors_match.group(1)
                addition = indent + border_arg + ",\n"
                source = source[:insertion] + addition + source[insertion:]
            else:
                insertion = closing
                before = source[opening + 1:closing].rstrip()
                separator = ", " if before and not before.endswith(",") else " "
                source = source[:insertion] + separator + border_arg + source[insertion:]
            changed = True
        if changed:
            if "import androidx.compose.foundation.BorderStroke\n" not in source:
                package_line = re.search(r"(?m)^package [^\n]+\n", source)
                if package_line:
                    source = source[:package_line.end()] + "\nimport androidx.compose.foundation.BorderStroke\n" + source[package_line.end():]
            if "import androidx.compose.ui.unit.dp\n" not in source:
                package_line = re.search(r"(?m)^package [^\n]+\n", source)
                if package_line:
                    source = source[:package_line.end()] + "import androidx.compose.ui.unit.dp\n" + source[package_line.end():]
            kotlin_file.write_text(source, encoding="utf-8")

print("YAGODKA NEXT Neon Glass / Compact / Smooth design-system baseline installed.")
