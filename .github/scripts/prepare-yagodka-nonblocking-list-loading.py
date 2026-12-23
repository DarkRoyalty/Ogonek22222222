#!/usr/bin/env python3
"""Show lightweight in-theme list placeholders while existing VK requests complete."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative, old, new, label):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count == 0 and new in source:
        return
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor in {relative}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


convos_skeleton = root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosLoadingSkeleton.kt"
convos_skeleton.write_text(r'''package dev.meloda.fast.convos.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp

@Composable
internal fun ConvosLoadingSkeleton(modifier: Modifier = Modifier) {
    val placeholder = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.08f)
    LazyColumn(modifier = modifier.fillMaxSize()) {
        items(count = 7, key = { index -> "convo-loading-" + index }) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Box(
                    modifier = Modifier
                        .size(52.dp)
                        .clip(CircleShape)
                        .background(placeholder)
                )
                Spacer(Modifier.width(12.dp))
                Column(
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Box(
                        Modifier
                            .fillMaxWidth(0.46f)
                            .height(14.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .background(placeholder)
                    )
                    Box(
                        Modifier
                            .fillMaxWidth(0.78f)
                            .height(10.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .background(placeholder)
                    )
                }
            }
        }
    }
}
''', encoding="utf-8")

friends_skeleton = root / "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsLoadingSkeleton.kt"
friends_skeleton.write_text(r'''package dev.meloda.fast.friends.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp

@Composable
internal fun FriendsLoadingSkeleton(modifier: Modifier = Modifier) {
    val placeholder = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.08f)
    LazyColumn(modifier = modifier.fillMaxSize()) {
        items(count = 7, key = { index -> "friend-loading-" + index }) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .clip(CircleShape)
                        .background(placeholder)
                )
                Spacer(Modifier.width(12.dp))
                Column(
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Box(
                        Modifier
                            .fillMaxWidth(0.42f)
                            .height(14.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .background(placeholder)
                    )
                    Box(
                        Modifier
                            .fillMaxWidth(0.68f)
                            .height(10.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .background(placeholder)
                    )
                }
                Spacer(Modifier.width(12.dp))
                Box(
                    Modifier
                        .size(24.dp)
                        .clip(CircleShape)
                        .background(placeholder)
                )
            }
        }
    }
}
''', encoding="utf-8")

patch(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "            screenState.isLoading && screenState.convos.isEmpty() -> FullScreenContainedLoader()",
    "            screenState.isLoading && screenState.convos.isEmpty() -> ConvosLoadingSkeleton(Modifier.fillMaxSize().padding(padding))",
    "Non-blocking conversations loading state"
)
patch(
    "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt",
    "        screenState.isLoading && screenState.friends.isEmpty() -> FullScreenContainedLoader()",
    "        screenState.isLoading && screenState.friends.isEmpty() -> FriendsLoadingSkeleton(Modifier.fillMaxSize().padding(padding))",
    "Non-blocking friends loading state"
)

for relative in (
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt",
):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    source = source.replace("import dev.meloda.fast.ui.components.FullScreenContainedLoader\n", "")
    path.write_text(source, encoding="utf-8")

print("YAGODKA non-blocking list loading: conversations and friends now render keyed, static skeleton rows while existing requests continue.")
