#!/usr/bin/env python3
"""Apply the approved YAGODKA NEXT neon berry reference theme."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

palette = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/ClassicColorScheme.kt"
palette.parent.mkdir(parents=True, exist_ok=True)
palette.write_text(r'''package dev.meloda.fast.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

/** Approved YAGODKA NEXT reference: near-black plum, neon berry and orchid light. */
object ClassicColorScheme {
    val lightScheme = lightColorScheme(
        primary = Color(0xFFB52D83),
        onPrimary = Color(0xFFFFFFFF),
        primaryContainer = Color(0xFFFFD7EF),
        onPrimaryContainer = Color(0xFF3D082A),
        secondary = Color(0xFF8750A5),
        onSecondary = Color(0xFFFFFFFF),
        secondaryContainer = Color(0xFFF2D9FF),
        onSecondaryContainer = Color(0xFF2D123D),
        tertiary = Color(0xFF9D477F),
        onTertiary = Color(0xFFFFFFFF),
        tertiaryContainer = Color(0xFFFFD8ED),
        onTertiaryContainer = Color(0xFF3B0B2C),
        error = Color(0xFFBA1A1A),
        onError = Color(0xFFFFFFFF),
        errorContainer = Color(0xFFFFDAD6),
        onErrorContainer = Color(0xFF410002),
        background = Color(0xFFFFF6FC),
        onBackground = Color(0xFF241321),
        surface = Color(0xFFF9EDF7),
        onSurface = Color(0xFF241321),
        surfaceVariant = Color(0xFFF0DDEB),
        onSurfaceVariant = Color(0xFF554052),
        outline = Color(0xFF8D7189),
        outlineVariant = Color(0xFFD9BFD3),
        scrim = Color(0xFF000000),
        inverseSurface = Color(0xFF392536),
        inverseOnSurface = Color(0xFFFFECF7),
        inversePrimary = Color(0xFFFFB1DD),
        surfaceDim = Color(0xFFE9D9E5),
        surfaceBright = Color(0xFFFFF8FD),
        surfaceContainerLowest = Color(0xFFFFFFFF),
        surfaceContainerLow = Color(0xFFFFF0FA),
        surfaceContainer = Color(0xFFF8E6F3),
        surfaceContainerHigh = Color(0xFFF1DCEC),
        surfaceContainerHighest = Color(0xFFEAD2E5)
    )

    val darkScheme = darkColorScheme(
        primary = Color(0xFFFF63C4),
        onPrimary = Color(0xFF4A0031),
        primaryContainer = Color(0xFF7D1459),
        onPrimaryContainer = Color(0xFFFFD8EF),
        secondary = Color(0xFFC78BFF),
        onSecondary = Color(0xFF35104E),
        secondaryContainer = Color(0xFF583078),
        onSecondaryContainer = Color(0xFFF2DBFF),
        tertiary = Color(0xFFFF8BCB),
        onTertiary = Color(0xFF4C1035),
        tertiaryContainer = Color(0xFF70234F),
        onTertiaryContainer = Color(0xFFFFD8ED),
        error = Color(0xFFFFB4AB),
        onError = Color(0xFF690005),
        errorContainer = Color(0xFF93000A),
        onErrorContainer = Color(0xFFFFDAD6),
        background = Color(0xFF09050D),
        onBackground = Color(0xFFFFF1FA),
        surface = Color(0xFF160D1C),
        onSurface = Color(0xFFFFF1FA),
        surfaceVariant = Color(0xFF28152E),
        onSurfaceVariant = Color(0xFFE4C9E0),
        outline = Color(0xFF9C668E),
        outlineVariant = Color(0xFF55334F),
        scrim = Color(0xCC050208),
        inverseSurface = Color(0xFFFFF1FA),
        inverseOnSurface = Color(0xFF281626),
        inversePrimary = Color(0xFFB52D83),
        surfaceDim = Color(0xFF09050D),
        surfaceBright = Color(0xFF49304F),
        surfaceContainerLowest = Color(0xFF08040B),
        surfaceContainerLow = Color(0xFF160D1C),
        surfaceContainer = Color(0xFF1D1025),
        surfaceContainerHigh = Color(0xFF28152E),
        surfaceContainerHighest = Color(0xFF351D3B)
    )
}
''', encoding="utf-8")

# The approved mockup is dark by default, but the user's explicit theme choice remains changeable.
keys = root / "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt"
source = keys.read_text(encoding="utf-8")
old = "const val DEFAULT_VALUE_APPEARANCE_DARK_MODE = AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM"
new = "const val DEFAULT_VALUE_APPEARANCE_DARK_MODE = AppCompatDelegate.MODE_NIGHT_YES"
if old in source:
    source = source.replace(old, new, 1)
elif new not in source:
    raise RuntimeError("Could not locate the default appearance mode setting")
keys.write_text(source, encoding="utf-8")

# Stronger blackberry/plum backdrop with a restrained neon-pink center glow.
root_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
source = root_screen.read_text(encoding="utf-8")
replacements = {
    "Color(0xFF17111F)": "Color(0xFF08040C)",
    "Color(0xFF38243D)": "Color(0xFF25102B)",
    "Color(0xFF542B45)": "Color(0xFF4B123C)",
    "Color(0xFF211827)": "Color(0xFF120A19)",
}
for old, new in replacements.items():
    source = source.replace(old, new)
root_screen.write_text(source, encoding="utf-8")

# Keep shared reusable glass tokens aligned with the mockup's neon berry accents.
tokens = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaGlassTokens.kt"
if tokens.exists():
    source = tokens.read_text(encoding="utf-8")
    source = source.replace("Color(0xFFB85D88)", "Color(0xFFFF63C4)")
    source = source.replace("Color(0xFFF1B6D1)", "Color(0xFFC78BFF)")
    source = source.replace("Color(0xCC241B2D)", "Color(0xCC160D1C)")
    tokens.write_text(source, encoding="utf-8")

print("Approved YAGODKA NEXT neon berry theme installed; dark mode is the default.")
