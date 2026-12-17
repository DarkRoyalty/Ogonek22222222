package com.vknofeelings.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val NFViolet = Color(0xFF9B7CFF)
val NFBackground = Color(0xFF0D0E13)
val NFSurface = Color(0xFF171922)
val NFSurfaceElevated = Color(0xFF202330)
val NFText = Color(0xFFF4F2FA)
val NFMuted = Color(0xFF999CAB)
val NFLine = Color(0xFF2B2E3A)

@Composable
fun NoFeelingsTheme(content: @Composable () -> Unit) {
    val colors = darkColorScheme(
        primary = NFViolet, onPrimary = Color.White,
        background = NFBackground, onBackground = NFText,
        surface = NFSurface, onSurface = NFText,
        surfaceVariant = NFSurfaceElevated, onSurfaceVariant = NFMuted,
        secondary = Color(0xFFB7A5FF)
    )
    MaterialTheme(colorScheme = colors, content = content)
}
