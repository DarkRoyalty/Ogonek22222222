#!/usr/bin/env python3
"""Generate the canonical YAGODKA NEXT Neon UI Compose design tokens.

This is intentionally a token-only first pass: screen migration follows after the
palette, spacing, shape and motion values have one source of truth.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
target = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaDesignTokens.kt"
target.parent.mkdir(parents=True, exist_ok=True)

source = r'''package dev.meloda.fast.ui.theme

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/**
 * Canonical YAGODKA NEXT 2.0 design tokens.
 *
 * VKUI is used as a behavioral and compositional reference. These are native
 * Compose tokens and deliberately retain the YAGODKA electric pink / violet / cyan neon identity.
 */
object YagodkaDesignTokens {
    object Colors {
        val Background = Color(0xFF080510)
        val Surface = Color(0xFF120B1D)
        val SurfaceLow = Color(0xFF10091A)
        val SurfaceContainer = Color(0xFF180F25)
        val SurfaceHigh = Color(0xFF211431)
        val SurfaceHighest = Color(0xFF2B1A3F)
        val Primary = Color(0xFFFF35B8)
        val PrimarySoft = Color(0xFFE7A6FF)
        val PrimaryContainer = Color(0xFF76205F)
        val Secondary = Color(0xFFC99BFF)
        val Tertiary = Color(0xFF4DEBFF)
        val TextPrimary = Color(0xFFF4EEFF)
        val TextSecondary = Color(0xFFB9AECE)
        val TextMuted = Color(0xFF8E83A5)
        val Outline = Color(0xFFFF62C8)
        val OutlineSubtle = Color(0xFF5A2A7A)
        val Success = Color(0xFFBFFF72)
        val Warning = Color(0xFFFFC66D)
        val Error = Color(0xFFFF8B9A)
        val Overlay = Color(0x99090010)
        // VK-inspired semantic states, adapted to the YAGODKA electric Neon UI palette.
        val Like = Color(0xFF9A8DAE)
        val LikeActive = Color(0xFFFF35B8)
        val Online = Color(0xFF69D6A5)
        val Separator = Color(0xFF3A2D57)
        val IconSecondary = Color(0xFF4DEBFF)
        val Skeleton = Color(0xFF281E3D)
    }

    object Spacing {
        val Xxs = 2.dp
        val Xs = 4.dp
        val Sm = 8.dp
        val Md = 12.dp
        val Lg = 16.dp
        val Xl = 20.dp
        val Xxl = 24.dp
        val Xxxl = 32.dp
        val ScreenHorizontal = 16.dp
        val ScreenVertical = 12.dp
        val Section = 20.dp
        val CellHorizontal = 16.dp
        val CellVertical = 12.dp
    }

    object Radius {
        val Small = 10.dp
        val Medium = 14.dp
        val Large = 18.dp
        val Xl = 22.dp
        val Xxl = 28.dp
        val Pill = 999.dp
    }

    object Sizes {
        val IconSmall = 16.dp
        val Icon = 20.dp
        val IconLarge = 24.dp
        val AvatarSmall = 36.dp
        val Avatar = 48.dp
        val AvatarLarge = 88.dp
        val TouchTarget = 48.dp
        val NavigationBar = 76.dp
    }

    object Typography {
        val Caption = 11.sp
        val Label = 12.sp
        val BodySmall = 13.sp
        val Body = 15.sp
        val TitleSmall = 16.sp
        val Title = 20.sp
        val Headline = 26.sp
        val Display = 32.sp
    }

    object Motion {
        const val FastMillis = 140
        const val StandardMillis = 220
        const val EmphasizedMillis = 320
        const val SlowMillis = 420
    }
}
'''
# Guard against accidental duplicate declarations before writing.
if source.count("val Surface =") != 1:
    raise RuntimeError("Design token source contains duplicate Surface declaration")
target.write_text(source, encoding="utf-8")
written = target.read_text(encoding="utf-8")
required = [
    "object Colors", "object Spacing", "object Radius",
    "object Sizes", "object Typography", "object Motion",
    "TextPrimary", "TouchTarget", "StandardMillis"
]
missing = [item for item in required if item not in written]
if missing:
    raise RuntimeError("YAGODKA token contract incomplete: " + ", ".join(missing))
print("YAGODKA NEXT Neon UI design tokens generated and verified.")
