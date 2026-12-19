#!/usr/bin/env python3
"""Apply the shared YAGODKA NEXT berry/plum Material 3 visual system."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/ClassicColorScheme.kt"
path.write_text(r'''package dev.meloda.fast.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

/**
 * Shared YAGODKA NEXT palette.
 * Dynamic colors remain available when the user explicitly enables them;
 * this palette is the app's stable branded baseline.
 */
object ClassicColorScheme {
    val lightScheme = lightColorScheme(
        primary = Color(0xFF963D65),
        onPrimary = Color(0xFFFFFFFF),
        primaryContainer = Color(0xFFF8D9E6),
        onPrimaryContainer = Color(0xFF3B1025),
        secondary = Color(0xFF795365),
        onSecondary = Color(0xFFFFFFFF),
        secondaryContainer = Color(0xFFF2DCE6),
        onSecondaryContainer = Color(0xFF2D1723),
        tertiary = Color(0xFF875A79),
        onTertiary = Color(0xFFFFFFFF),
        tertiaryContainer = Color(0xFFF5D9EA),
        onTertiaryContainer = Color(0xFF35152D),
        error = Color(0xFFBA1A1A),
        onError = Color(0xFFFFFFFF),
        errorContainer = Color(0xFFFFDAD6),
        onErrorContainer = Color(0xFF410002),
        background = Color(0xFFFFF8FB),
        onBackground = Color(0xFF21171D),
        surface = Color(0xFFFFF8FB),
        onSurface = Color(0xFF21171D),
        surfaceVariant = Color(0xFFF1E4EB),
        onSurfaceVariant = Color(0xFF51434B),
        outline = Color(0xFF82717A),
        outlineVariant = Color(0xFFD5C4CD),
        scrim = Color(0xFF000000),
        inverseSurface = Color(0xFF362A31),
        inverseOnSurface = Color(0xFFFFECF3),
        inversePrimary = Color(0xFFF1B0CA),
        surfaceDim = Color(0xFFE6D9E0),
        surfaceBright = Color(0xFFFFF8FB),
        surfaceContainerLowest = Color(0xFFFFFFFF),
        surfaceContainerLow = Color(0xFFFFF0F6),
        surfaceContainer = Color(0xFFF9EAF1),
        surfaceContainerHigh = Color(0xFFF3E2EA),
        surfaceContainerHighest = Color(0xFFEDDAE4)
    )

    val darkScheme = darkColorScheme(
        primary = Color(0xFFF0A9C6),
        onPrimary = Color(0xFF511B35),
        primaryContainer = Color(0xFF71344F),
        onPrimaryContainer = Color(0xFFFFD9E7),
        secondary = Color(0xFFD9B7C7),
        onSecondary = Color(0xFF402A35),
        secondaryContainer = Color(0xFF59404D),
        onSecondaryContainer = Color(0xFFF4DCE7),
        tertiary = Color(0xFFE2B5D4),
        onTertiary = Color(0xFF48263F),
        tertiaryContainer = Color(0xFF613B57),
        onTertiaryContainer = Color(0xFFFFD8EF),
        error = Color(0xFFFFB4AB),
        onError = Color(0xFF690005),
        errorContainer = Color(0xFF93000A),
        onErrorContainer = Color(0xFFFFDAD6),
        background = Color(0xFF171117),
        onBackground = Color(0xFFF1E6EC),
        surface = Color(0xFF1C151C),
        onSurface = Color(0xFFF1E6EC),
        surfaceVariant = Color(0xFF3B2C38),
        onSurfaceVariant = Color(0xFFD3BEC9),
        outline = Color(0xFF9D8793),
        outlineVariant = Color(0xFF51404B),
        scrim = Color(0xFF000000),
        inverseSurface = Color(0xFFF1E6EC),
        inverseOnSurface = Color(0xFF342830),
        inversePrimary = Color(0xFF963D65),
        surfaceDim = Color(0xFF171117),
        surfaceBright = Color(0xFF40323D),
        surfaceContainerLowest = Color(0xFF120D12),
        surfaceContainerLow = Color(0xFF211920),
        surfaceContainer = Color(0xFF261E26),
        surfaceContainerHigh = Color(0xFF312832),
        surfaceContainerHighest = Color(0xFF3C333D)
    )
}
''', encoding="utf-8")

# A branded settings header is kept in the existing strict-screen pass.
# This verifier makes sure all principal theme roles are present.
source = path.read_text(encoding="utf-8")
required = [
    "0xFF963D65", "0xFFF0A9C6", "0xFFFFF8FB",
    "0xFF171117", "surfaceContainerHighest", "onPrimaryContainer"
]
missing = [value for value in required if value not in source]
if missing:
    raise RuntimeError("YAGODKA palette incomplete: " + ", ".join(missing))

print("YAGODKA NEXT shared berry/plum Material 3 light/dark palette installed.")
