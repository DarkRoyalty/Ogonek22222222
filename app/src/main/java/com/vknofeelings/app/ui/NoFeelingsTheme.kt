package com.vknofeelings.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val NFViolet = Color(0xFFFF789B)
val NFBackground = Color(0xFF100D17)
val NFSurface = Color(0xFF1C1722)
val NFSurfaceElevated = Color(0xFF292130)
val NFText = Color(0xFFFFF3F7)
val NFMuted = Color(0xFFB9AABD)
val NFLine = Color(0xFF392D3D)

@Composable
fun NoFeelingsTheme(content: @Composable () -> Unit) {
    val colors = darkColorScheme(
        primary = NFViolet,
        onPrimary = Color(0xFF28131C),
        background = NFBackground,
        onBackground = NFText,
        surface = NFSurface,
        onSurface = NFText,
        surfaceVariant = NFSurfaceElevated,
        onSurfaceVariant = NFMuted,
        secondary = Color(0xFFFFB0C4),
        onSecondary = Color(0xFF321923),
        outline = NFLine
    )
    MaterialTheme(colorScheme = colors, content = content)
}
