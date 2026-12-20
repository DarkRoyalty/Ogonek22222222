#!/usr/bin/env python3
"""Migrate the live VK conversation list to shared YAGODKA NEXT surfaces."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

def add_import(line: str, anchor: str) -> None:
    global source
    if line in source:
        return
    if source.count(anchor) != 1:
        raise RuntimeError(f"{relative}: import anchor missing or ambiguous: {anchor.strip()}")
    source = source.replace(anchor, anchor + line, 1)

add_import(
    "import androidx.compose.foundation.layout.PaddingValues\n",
    "import androidx.compose.foundation.layout.Arrangement\n"
)
add_import(
    "import dev.meloda.fast.ui.components.YagodkaPanel\n",
    "import dev.meloda.fast.ui.components.DotsFlashing\n"
)

old = "        Column(modifier = Modifier.fillMaxWidth()) {\n            Spacer(modifier = Modifier.height(7.dp))"
new = """        YagodkaPanel(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 10.dp, vertical = 4.dp),
            contentPadding = PaddingValues(horizontal = 10.dp, vertical = 8.dp),
            shape = RoundedCornerShape(22.dp),
            containerColor = MaterialTheme.colorScheme.surface.copy(
                alpha = if (convo.isUnread) 0.98f else 0.84f
            )
        ) {
            Spacer(modifier = Modifier.height(4.dp))"""
if source.count(old) != 1:
    raise RuntimeError(
        f"{relative}: expected one conversation content column, found {source.count(old)}"
    )
source = source.replace(old, new, 1)

# Use the same title scale as other YAGODKA sections and prevent names from being clipped too early.
source = source.replace(
    "style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp),",
    "style = MaterialTheme.typography.titleMedium.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.Bold),",
    1
)
path.write_text(source, encoding="utf-8")

# Reuse the same section-heading component on the friends screen.
friends_relative = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends_path = root / friends_relative
friends_source = friends_path.read_text(encoding="utf-8")
friends_import = "import dev.meloda.fast.ui.components.YagodkaSectionHeader\n"
if friends_import not in friends_source:
    anchor = "package dev.meloda.fast.friends.presentation\n"
    if friends_source.count(anchor) != 1:
        raise RuntimeError(f"{friends_relative}: package declaration anchor missing or ambiguous")
    friends_source = friends_source.replace(anchor, anchor + "\n" + friends_import, 1)

old_header = """            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 20.dp, vertical = 10.dp),
                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(5.dp)
            ) {
                Text(
                    text = "YAGODKA NEXT",
                    color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 1.8.sp
                )
                Text(
                    text = "Твои люди",
                    color = MaterialTheme.colorScheme.onBackground,
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Друзья, важные контакты и быстрый переход к общению",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
            }"""
new_header = """            YagodkaSectionHeader(
                title = "Твои люди",
                subtitle = "Друзья, важные контакты и быстрый переход к общению",
                modifier = Modifier.padding(horizontal = 20.dp, vertical = 10.dp)
            )"""
if friends_source.count(old_header) == 1:
    friends_source = friends_source.replace(old_header, new_header, 1)
elif "YagodkaSectionHeader(" not in friends_source:
    raise RuntimeError(f"{friends_relative}: branded section header anchor missing or ambiguous")
friends_path.write_text(friends_source, encoding="utf-8")

print("Conversation rows and friends section migrated to shared YAGODKA NEXT components.")
