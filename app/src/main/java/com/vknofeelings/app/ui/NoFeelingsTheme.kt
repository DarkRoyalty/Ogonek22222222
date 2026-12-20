package com.vknofeelings.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

// YAGODKA NEXT — Velvet Berry palette. Text colors are intentionally light
// and surfaces are separated from the background to keep every label readable.
val NFViolet = Color(0xFFFF63B7)
val NFBackground = Color(0xFF100916)
val NFSurface = Color(0xFF21152A)
val NFSurfaceElevated = Color(0xFF30203A)
val NFText = Color(0xFFFFF7FC)
val NFMuted = Color(0xFFD2BDD5)
val NFLine = Color(0xFF60466A)

private val BerryAccent = Color(0xFFFF78C5)
private val BerrySecondary = Color(0xFFB58BFF)
private val BerryTertiary = Color(0xFFFFB1D9)

@Composable
fun NoFeelingsTheme(content: @Composable () -> Unit) {
    val colors = darkColorScheme(
        primary = BerryAccent,
        onPrimary = Color(0xFF2A1024),
        primaryContainer = Color(0xFF57264A),
        onPrimaryContainer = Color(0xFFFFE2F2),
        secondary = BerrySecondary,
        onSecondary = Color(0xFF21152E),
        secondaryContainer = Color(0xFF49345F),
        onSecondaryContainer = Color(0xFFF0E3FF),
        tertiary = BerryTertiary,
        onTertiary = Color(0xFF35152B),
        background = NFBackground,
        onBackground = NFText,
        surface = NFSurface,
        onSurface = NFText,
        surfaceVariant = NFSurfaceElevated,
        onSurfaceVariant = NFMuted,
        outline = NFLine,
        outlineVariant = Color(0xFF49364F),
        error = Color(0xFFFF8A9B),
        onError = Color(0xFF3A1018)
    )
    MaterialTheme(colorScheme = colors, content = content)
}
