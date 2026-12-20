#!/usr/bin/env python3
"""Fix YAGODKA NEXT home insets, grouped Settings headings and high-contrast palette."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# Home is hosted below a Scaffold without a top app bar. Apply the status-bar
# inset to this screen itself so its greeting never enters the system bar.
home = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
source = home.read_text(encoding="utf-8")
if "import androidx.compose.foundation.layout.statusBarsPadding\n" not in source:
    anchor = "import androidx.compose.foundation.layout.padding\n"
    if source.count(anchor) != 1:
        raise RuntimeError("Home status-bar import anchor missing or ambiguous")
    source = source.replace(anchor, anchor + "import androidx.compose.foundation.layout.statusBarsPadding\n", 1)
old = "modifier = Modifier.fillMaxSize(),\n        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp),"
new = "modifier = Modifier.fillMaxSize().statusBarsPadding(),\n        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 12.dp),"
if old in source:
    source = source.replace(old, new, 1)
elif "Modifier.fillMaxSize().statusBarsPadding()" not in source:
    raise RuntimeError("Home LazyColumn inset anchor missing or ambiguous")
home.write_text(source, encoding="utf-8")

# SettingsViewModel already emits explicit section-title items. Give those
# headings a clear grouped treatment so controls are visually separated.
title_item = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/item/TitleItem.kt"
title_item.write_text(r'''package dev.meloda.fast.settings.presentation.item

import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import dev.meloda.fast.settings.model.UiItem

@Composable
fun TitleItem(
    item: UiItem.Title,
    modifier: Modifier = Modifier
) {
    if (!item.isVisible) return

    Surface(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 14.dp, vertical = 6.dp)
            .animateContentSize(),
        shape = RoundedCornerShape(15.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.72f),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f))
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 13.dp, vertical = 11.dp)
        ) {
            Box(
                modifier = Modifier
                    .width(4.dp)
                    .height(18.dp)
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.primary)
            )
            Text(
                text = item.title,
                modifier = Modifier.padding(start = 10.dp),
                style = MaterialTheme.typography.labelLarge,
                color = MaterialTheme.colorScheme.primary,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        }
    }
}
''', encoding="utf-8")

print("YAGODKA NEXT feedback fixes: Home status-bar inset and visually grouped Settings sections.")
