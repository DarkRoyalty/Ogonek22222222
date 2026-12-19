from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
target = root / "app/src/main/kotlin/dev/meloda/fast/presentation/design/YagodkaDesignSystem.kt"
target.parent.mkdir(parents=True, exist_ok=True)

target.write_text(r'''package dev.meloda.fast.presentation.design

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedButtonDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

object YagodkaDesignTokens {
    val PlumBlack = Color(0xFF0C0813)
    val PlumSurface = Color(0xFF17111F)
    val PlumElevated = Color(0xFF21182C)
    val Violet = Color(0xFFA463FF)
    val VioletSoft = Color(0xFFC49AFF)
    val Strawberry = Color(0xFFFF8FBD)
    val MutedText = Color(0xFFB8AFC2)
    val Hairline = Color(0xFF4A3A59)

    val PageShape = RoundedCornerShape(28.dp)
    val CardShape = RoundedCornerShape(24.dp)
    val ControlShape = RoundedCornerShape(17.dp)

    const val StandardMotionMillis = 220
}

@Composable
fun YagodkaPage(
    modifier: Modifier = Modifier,
    content: @Composable ColumnScope.() -> Unit
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .clip(YagodkaDesignTokens.PageShape)
            .background(
                Brush.verticalGradient(
                    colors = listOf(
                        MaterialTheme.colorScheme.background,
                        YagodkaDesignTokens.PlumBlack
                    )
                )
            )
            .padding(horizontal = 20.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp),
        content = content
    )
}

@Composable
fun YagodkaPageHeader(
    eyebrow: String,
    title: String,
    description: String? = null,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(7.dp)
    ) {
        Text(
            text = eyebrow.uppercase(),
            color = YagodkaDesignTokens.Strawberry,
            fontSize = 10.sp,
            fontWeight = FontWeight.Bold,
            letterSpacing = 1.8.sp,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
        Text(
            text = title,
            color = MaterialTheme.colorScheme.onBackground,
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold
        )
        if (!description.isNullOrBlank()) {
            Text(
                text = description,
                color = YagodkaDesignTokens.MutedText,
                style = MaterialTheme.typography.bodyMedium
            )
        }
    }
}

@Composable
fun YagodkaGlassCard(
    modifier: Modifier = Modifier,
    content: @Composable ColumnScope.() -> Unit
) {
    Surface(
        modifier = modifier.fillMaxWidth(),
        shape = YagodkaDesignTokens.CardShape,
        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.88f),
        contentColor = MaterialTheme.colorScheme.onSurface,
        border = BorderStroke(
            width = 1.dp,
            color = YagodkaDesignTokens.Hairline.copy(alpha = 0.48f)
        ),
        shadowElevation = 2.dp
    ) {
        Column(
            modifier = Modifier.padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            content = content
        )
    }
}

@Composable
fun YagodkaSectionHeader(
    title: String,
    subtitle: String? = null,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Text(
            text = title,
            color = MaterialTheme.colorScheme.onBackground,
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.SemiBold
        )
        if (!subtitle.isNullOrBlank()) {
            Text(
                text = subtitle,
                color = YagodkaDesignTokens.MutedText,
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

@Composable
fun YagodkaPrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    Button(
        onClick = onClick,
        modifier = modifier,
        enabled = enabled,
        shape = YagodkaDesignTokens.ControlShape,
        colors = ButtonDefaults.buttonColors(
            containerColor = YagodkaDesignTokens.Violet,
            contentColor = Color.White,
            disabledContainerColor = YagodkaDesignTokens.Violet.copy(alpha = 0.32f)
        )
    ) {
        Text(text = text, fontWeight = FontWeight.SemiBold)
    }
}

@Composable
fun YagodkaSecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    OutlinedButton(
        onClick = onClick,
        modifier = modifier,
        enabled = enabled,
        shape = YagodkaDesignTokens.ControlShape,
        border = BorderStroke(
            1.dp,
            YagodkaDesignTokens.Violet.copy(alpha = 0.58f)
        ),
        colors = OutlinedButtonDefaults.colors(
            contentColor = YagodkaDesignTokens.VioletSoft
        )
    ) {
        Text(text = text, fontWeight = FontWeight.Medium)
    }
}

@Composable
fun YagodkaAccentLabel(
    text: String,
    modifier: Modifier = Modifier
) {
    Surface(
        modifier = modifier,
        shape = RoundedCornerShape(50),
        color = YagodkaDesignTokens.Violet.copy(alpha = 0.14f),
        contentColor = YagodkaDesignTokens.VioletSoft
    ) {
        Text(
            text = text,
            modifier = Modifier.padding(horizontal = 11.dp, vertical = 6.dp),
            fontSize = 11.sp,
            fontWeight = FontWeight.SemiBold,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
    }
}

@Composable
fun YagodkaPageActions(
    modifier: Modifier = Modifier,
    primary: @Composable () -> Unit,
    secondary: (@Composable () -> Unit)? = null
) {
    Row(
        modifier = modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(10.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        primary()
        if (secondary != null) secondary()
    }
}
''', encoding="utf-8")

print(f"Installed shared YAGODKA NEXT design system: {target}")
