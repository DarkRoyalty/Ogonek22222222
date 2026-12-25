package dev.yagodka.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

/**
 * YAGODKA's host-independent visual language.
 *
 * This module intentionally contains no VK navigation, account, network or data code.
 * The original VK host remains responsible for all existing application behavior.
 */
object YagodkaColors {
    val Background = Color(0xFF0E0810)
    val SurfaceGlass = Color(0x08FFFFFF)
    val SurfaceRaised = Color(0xFF1A101D)
    val Border = Color(0x29FF8CDC)
    val AccentPink = Color(0xFFFF4DB8)
    val AccentViolet = Color(0xFFB03AE0)
    val AccentPurple = Color(0xFF7A2BD9)
    val TextPrimary = Color(0xFFF9F2FA)
    val TextSecondary = Color(0xFFB8AABF)
    val Error = Color(0xFFFF6B82)

    val AccentGradient = Brush.linearGradient(
        listOf(AccentPink, AccentViolet, AccentPurple)
    )

    val TopGlow = Brush.verticalGradient(
        0f to Color(0x59BE288C),
        0.42f to Color(0x33460F3C),
        1f to Color.Transparent
    )
}

private val YagodkaColorScheme = darkColorScheme(
    primary = YagodkaColors.AccentPink,
    onPrimary = Color.White,
    primaryContainer = Color(0xFF54204B),
    onPrimaryContainer = Color(0xFFFFD7F0),
    secondary = YagodkaColors.AccentViolet,
    onSecondary = Color.White,
    tertiary = YagodkaColors.AccentPurple,
    onTertiary = Color.White,
    background = YagodkaColors.Background,
    onBackground = YagodkaColors.TextPrimary,
    surface = YagodkaColors.Background,
    onSurface = YagodkaColors.TextPrimary,
    surfaceVariant = YagodkaColors.SurfaceRaised,
    onSurfaceVariant = YagodkaColors.TextSecondary,
    outline = YagodkaColors.Border,
    error = YagodkaColors.Error
)

@Composable
fun YagodkaTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = YagodkaColorScheme,
        content = content
    )
}

/** Full-screen dark plum base with the YAGODKA top glow. */
@Composable
fun YagodkaBackdrop(
    modifier: Modifier = Modifier,
    showGlow: Boolean = true,
    content: @Composable BoxScope.() -> Unit
) {
    Box(
        modifier = modifier
            .fillMaxSize()
            .background(YagodkaColors.Background)
            .then(if (showGlow) Modifier.background(YagodkaColors.TopGlow) else Modifier),
        content = content
    )
}

/** Reusable translucent panel; content and click behavior remain caller-owned. */
@Composable
fun YagodkaGlassSurface(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Surface(
        modifier = modifier
            .clip(RoundedCornerShape(20.dp))
            .border(1.dp, YagodkaColors.Border, RoundedCornerShape(20.dp)),
        color = YagodkaColors.SurfaceGlass,
        content = content
    )
}
