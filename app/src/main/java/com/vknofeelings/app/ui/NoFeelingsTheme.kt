package com.vknofeelings.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

// Shared YAGODKA NEXT palette; screen-level glow and glass surfaces live in YagodkaVisualSystem.
val NFViolet = Color(0xFFFF4DB8)
val NFBackground = Color(0xFF0E0810)
val NFSurface = Color(0xFF1A101D)
val NFSurfaceElevated = Color(0xFF26152B)
val NFText = Color(0xFFFFF7FC)
val NFMuted = Color(0xFFB8A8C2)
val NFLine = Color(0x29FF8CDC)

private val BerryAccent = Color(0xFFFF4DB8)
private val BerrySecondary = Color(0xFFB03AE0)
private val BerryTertiary = Color(0xFF7A2BD9)

@Composable
fun NoFeelingsTheme(content: @Composable () -> Unit) {
    val colors = darkColorScheme(
        primary = BerryAccent,
        onPrimary = Color(0xFF240D20),
        primaryContainer = Color(0xFF512047),
        onPrimaryContainer = Color(0xFFFFE2F2),
        secondary = BerrySecondary,
        onSecondary = Color(0xFF21102B),
        secondaryContainer = Color(0xFF49305A),
        onSecondaryContainer = Color(0xFFF0E3FF),
        tertiary = BerryTertiary,
        onTertiary = Color(0xFF21102E),
        background = NFBackground,
        onBackground = NFText,
        surface = NFSurface,
        onSurface = NFText,
        surfaceVariant = NFSurfaceElevated,
        onSurfaceVariant = NFMuted,
        outline = Color(0xFF805070),
        outlineVariant = Color(0xFF49364F),
        error = Color(0xFFFF8A9B),
        onError = Color(0xFF3A1018)
    )
    MaterialTheme(colorScheme = colors, content = content)
}
