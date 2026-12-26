package com.vknofeelings.app.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

/**
 * Shared YAGODKA NEXT visual language. This layer is presentation-only:
 * it does not own screen state, API calls, navigation, or feature callbacks.
 */
object YagodkaVisual {
    val Background = Color(0xFF0E0810)
    val Text = Color(0xFFFFF7FC)
    val Muted = Color(0xFFB8A8C2)
    val Tertiary = Color(0xFF7A6A85)
    val Glass = Color(0x08FFFFFF)
    val GlassBorder = Color(0x29FF8CDC)
    val Pink = Color(0xFFFF4DB8)
    val Violet = Color(0xFFB03AE0)
    val DeepViolet = Color(0xFF7A2BD9)
    val Success = Color(0xFF70D9A2)

    val Accent = Brush.linearGradient(listOf(Pink, Violet, DeepViolet))
    val AccentSoft = Brush.linearGradient(
        listOf(Color(0x66FF4DB8), Color(0x447A2BD9), Color(0x22100816))
    )
    val TopGlow = Brush.radialGradient(
        colors = listOf(Color(0x59BE288C), Color(0x33460F3C), Color.Transparent),
        radius = 900f
    )
    val BottomGlow = Brush.radialGradient(
        colors = listOf(Color(0x26FF3CB4), Color.Transparent),
        radius = 700f
    )
}

@Composable
fun YagodkaScreenBackground(
    modifier: Modifier = Modifier,
    content: @Composable BoxScope.() -> Unit
) {
    Box(
        modifier.fillMaxSize().background(YagodkaVisual.Background),
        contentAlignment = Alignment.TopCenter
    ) {
        Box(Modifier.fillMaxSize().background(YagodkaVisual.TopGlow))
        Box(Modifier.fillMaxSize().background(YagodkaVisual.BottomGlow), contentAlignment = Alignment.BottomCenter)
        content()
    }
}

@Composable
fun YagodkaGlassCard(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Box(
        modifier
            .shadow(18.dp, RoundedCornerShape(22.dp), ambientColor = Color(0x337A2BD9), spotColor = Color(0x33FF4DB8))
            .clip(RoundedCornerShape(22.dp))
            .background(Brush.linearGradient(listOf(Color(0x12FFFFFF), Color(0x06FFFFFF), Color(0x0D7A2BD9))))
            .border(BorderStroke(1.dp, YagodkaVisual.GlassBorder), RoundedCornerShape(22.dp))
    ) {
        Box(Modifier.fillMaxWidth().padding(top = 1.dp).background(Color(0x12FFFFFF)).padding(0.dp)) {
            content()
        }
    }
}

@Composable
fun YagodkaAvatarRing(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Box(
        modifier
            .border(BorderStroke(2.dp, YagodkaVisual.Accent), CircleShape)
            .padding(3.dp)
            .border(BorderStroke(1.dp, Color(0x66FF8CDC)), CircleShape)
            .padding(3.dp),
        contentAlignment = Alignment.Center
    ) { content() }
}

@Composable
fun YagodkaBottomNavigation(
    items: List<YagodkaNavEntry>,
    selectedKey: String,
    onSelect: (YagodkaNavEntry) -> Unit
) {
    NavigationBar(
        containerColor = Color(0xF20E0810),
        contentColor = YagodkaVisual.Text,
        tonalElevation = 0.dp
    ) {
        items.forEach { item ->
            NavigationBarItem(
                selected = selectedKey == item.key,
                onClick = { onSelect(item) },
                icon = { item.icon() },
                label = { item.label() },
                colors = NavigationBarItemDefaults.colors(
                    selectedIconColor = YagodkaVisual.Text,
                    selectedTextColor = YagodkaVisual.Pink,
                    indicatorColor = Color(0x553F173B),
                    unselectedIconColor = YagodkaVisual.Muted,
                    unselectedTextColor = YagodkaVisual.Tertiary
                )
            )
        }
    }
}

data class YagodkaNavEntry(
    val key: String,
    val icon: @Composable () -> Unit,
    val label: @Composable () -> Unit
)
