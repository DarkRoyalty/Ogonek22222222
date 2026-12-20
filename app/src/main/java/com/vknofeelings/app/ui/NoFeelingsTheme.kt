package com.vknofeelings.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val NFViolet = Color(0xFFE84AAE)
val NFBackground = Color(0xFF09050C)
val NFSurface = Color(0xFF180F1B)
val NFSurfaceElevated = Color(0xFF26152A)
val NFText = Color(0xFFFFF4FB)
val NFMuted = Color(0xFFB49AAF)
val NFLine = Color(0xFF382238)

@Composable
fun NoFeelingsTheme(content: @Composable () -> Unit) {
    val colors = darkColorScheme(
        primary = NFViolet, onPrimary = Color.White,
        background = NFBackground, onBackground = NFText,
        surface = NFSurface, onSurface = NFText,
        surfaceVariant = NFSurfaceElevated, onSurfaceVariant = NFMuted,
        secondary = Color(0xFFFF8BCB)
    )
    MaterialTheme(colorScheme = colors, content = content)
}
