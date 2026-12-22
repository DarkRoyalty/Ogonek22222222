#!/usr/bin/env python3
"""Generate the shared native Compose component primitives for YAGODKA NEXT."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
theme = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaDesignTokens.kt"
target = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaComponents.kt"
if not theme.is_file():
    raise RuntimeError("YagodkaDesignTokens.kt must be generated before shared components.")

source = r'''package dev.meloda.fast.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import dev.meloda.fast.ui.theme.YagodkaDesignTokens

/** Shared YAGODKA Neon panel: translucent surface, electric outline, glow and content rhythm. */
@Composable
fun YagodkaPanel(
    modifier: Modifier = Modifier,
    contentPadding: PaddingValues = PaddingValues(
        horizontal = YagodkaDesignTokens.Spacing.Lg,
        vertical = YagodkaDesignTokens.Spacing.Md
    ),
    shape: RoundedCornerShape = RoundedCornerShape(20.dp),
    containerColor: Color = MaterialTheme.colorScheme.surfaceContainerLow,
    content: @Composable ColumnScope.() -> Unit
) {
    Surface(
        modifier = modifier.shadow(
            elevation = 12.dp,
            shape = shape,
            ambientColor = Color(0x73FF4DB8),
            spotColor = Color(0x73FF4DB8)
        ),
        shape = shape,
        color = Color.White.copy(alpha = 0.035f),
        contentColor = MaterialTheme.colorScheme.onSurface,
        shadowElevation = 10.dp,
        border = BorderStroke(
            1.dp,
            Color(0x29FF8CDC)
        )
    ) {
        Column(
            modifier = Modifier
                .background(
                    Brush.verticalGradient(
                        listOf(Color.White.copy(alpha = 0.06f), Color.Transparent)
                    ),
                    shape
                )
                .padding(contentPadding),
            verticalArrangement = Arrangement.spacedBy(YagodkaDesignTokens.Spacing.Sm),
            content = content
        )
    }
}

/** Compact pill action used in toolbars and section headers. */
@Composable
fun YagodkaActionChip(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    Surface(
        modifier = modifier
            .defaultMinSize(minHeight = YagodkaDesignTokens.Sizes.TouchTarget)
            .clip(RoundedCornerShape(YagodkaDesignTokens.Radius.Pill))
            .clickable(
                enabled = enabled,
                role = Role.Button,
                onClick = onClick
            ),
        shape = RoundedCornerShape(YagodkaDesignTokens.Radius.Pill),
        color = Color.White.copy(alpha = 0.06f),
        contentColor = MaterialTheme.colorScheme.primary,
        border = BorderStroke(1.dp, Color(0x29FF8CDC))
    ) {
        BoxlessChipContent(text)
    }
}

@Composable
private fun BoxlessChipContent(text: String) {
    Text(
        text = text,
        modifier = Modifier.padding(horizontal = 14.dp, vertical = 8.dp),
        style = MaterialTheme.typography.labelLarge,
        fontWeight = FontWeight.SemiBold,
        maxLines = 1,
        overflow = TextOverflow.Ellipsis
    )
}

/** Section heading with an optional trailing action. */
@Composable
fun YagodkaSectionHeader(
    title: String,
    modifier: Modifier = Modifier,
    subtitle: String? = null,
    action: (@Composable () -> Unit)? = null
) {
    Row(
        modifier = modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onBackground,
                fontWeight = FontWeight.Bold
            )
            if (!subtitle.isNullOrBlank()) {
                Text(
                    text = subtitle,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }
        action?.invoke()
    }
}

/** VKUI Cell-inspired row with predictable touch height and readable hierarchy. */
@Composable
fun YagodkaCell(
    title: String,
    modifier: Modifier = Modifier,
    subtitle: String? = null,
    leading: (@Composable () -> Unit)? = null,
    trailing: (@Composable () -> Unit)? = null,
    enabled: Boolean = true,
    onClick: (() -> Unit)? = null
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .defaultMinSize(minHeight = YagodkaDesignTokens.Sizes.TouchTarget)
            .then(
                if (onClick != null) Modifier.clickable(
                    enabled = enabled,
                    role = Role.Button,
                    onClick = onClick
                ) else Modifier
            )
            .padding(
                horizontal = YagodkaDesignTokens.Spacing.CellHorizontal,
                vertical = 8.dp
            ),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(YagodkaDesignTokens.Spacing.Md)
    ) {
        if (leading != null) leading()
        Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(
                text = title,
                color = MaterialTheme.colorScheme.onSurface,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.Medium
            )
            if (!subtitle.isNullOrBlank()) {
                Text(
                    text = subtitle,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
        trailing?.invoke()
    }
}

/** Primary action with shared minimum touch target and brand color. */
@Composable
fun YagodkaButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    Button(
        onClick = onClick,
        modifier = modifier
            .defaultMinSize(minHeight = YagodkaDesignTokens.Sizes.TouchTarget)
            .shadow(12.dp, RoundedCornerShape(YagodkaDesignTokens.Radius.Large), ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
            .background(
                Brush.linearGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))),
                RoundedCornerShape(YagodkaDesignTokens.Radius.Large)
            ),
        enabled = enabled,
        shape = RoundedCornerShape(YagodkaDesignTokens.Radius.Large),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent,
            contentColor = Color.White
        ),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 8.dp, pressedElevation = 12.dp),
        contentPadding = PaddingValues(horizontal = 20.dp, vertical = 12.dp)
    ) {
        Text(text, fontWeight = FontWeight.SemiBold)
    }
}

/** Primary Home action retained as a semantic alias for the shared button. */
@Composable
fun YagodkaPrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    YagodkaButton(
        text = text,
        onClick = onClick,
        modifier = modifier,
        enabled = enabled
    )
}

/** Secondary Home action using the same shared sizing and shape tokens. */
@Composable
fun YagodkaSecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    OutlinedButton(
        onClick = onClick,
        modifier = modifier.defaultMinSize(minHeight = YagodkaDesignTokens.Sizes.TouchTarget),
        enabled = enabled,
        shape = RoundedCornerShape(YagodkaDesignTokens.Radius.Large),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.28f)),
        contentPadding = PaddingValues(horizontal = 20.dp, vertical = 12.dp)
    ) {
        Text(text, fontWeight = FontWeight.SemiBold)
    }
}
'''
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(source, encoding="utf-8")
required = [
    "fun YagodkaPanel(", "fun YagodkaActionChip(", "fun YagodkaSectionHeader(",
    "fun YagodkaCell(", "fun YagodkaButton(", "fun YagodkaPrimaryButton(", "fun YagodkaSecondaryButton(", "YagodkaDesignTokens"
]
missing = [value for value in required if value not in source]
if missing:
    raise RuntimeError("Shared component contract incomplete: " + ", ".join(missing))
print("YAGODKA NEXT shared Compose components generated and contract-checked.")
