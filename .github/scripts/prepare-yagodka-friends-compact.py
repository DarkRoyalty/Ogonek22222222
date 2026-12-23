#!/usr/bin/env python3
"""Compact the existing VK Friends screen without changing its data or navigation."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str, *, minimum: int = 1) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count < minimum:
        raise RuntimeError(
            f"{relative}: expected at least {minimum} anchor(s), found {count}: {old[:100]!r}"
        )
    path.write_text(source.replace(old, new), encoding="utf-8")


def ensure_import(relative: str, import_line: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if import_line not in source:
        package_end = source.find("\n", source.find("package "))
        if package_end < 0:
            raise RuntimeError(f"{relative}: package declaration is missing")
        source = source[:package_end + 1] + "\n" + import_line + source[package_end + 1:]
        path.write_text(source, encoding="utf-8")


item = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt"
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"

# Friend rows: one compact 64dp touch target, 48dp avatar, readable 16sp name.
ensure_import(item, "import androidx.compose.foundation.layout.heightIn\n")
patch(
    item,
    "modifier = modifier.fillMaxWidth(),",
    "modifier = modifier.fillMaxWidth().heightIn(min = 64.dp).clickable { onProfileClicked(friend) },"
)
patch(item, "Box(modifier = Modifier.size(56.dp))", "Box(modifier = Modifier.size(48.dp))")
patch(
    item,
    "style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp)",
    "style = MaterialTheme.typography.titleMedium.copy(fontSize = 16.sp)"
)
patch(item, "Spacer(modifier = Modifier.width(16.dp))", "Spacer(modifier = Modifier.width(12.dp))", minimum=3)

# Compact section spacing while retaining existing search, request, suggestion and online logic.
ensure_import(friends, "import androidx.compose.foundation.layout.heightIn\n")
patch(
    friends,
    'text = "Твои люди",',
    'text = "Друзья",'
)
patch(
    friends,
    'text = "Друзья, важные контакты и быстрый переход к общению",',
    'text = "Контакты и рекомендации VK",'
)
patch(
    friends,
    ".padding(horizontal = 20.dp, vertical = 10.dp),\n                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(5.dp)",
    ".padding(horizontal = 16.dp, vertical = 8.dp),\n                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(4.dp)"
)
patch(
    friends,
    'modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),\n                verticalArrangement = Arrangement.spacedBy(10.dp)',
    'modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),\n                verticalArrangement = Arrangement.spacedBy(6.dp)'
)
patch(
    friends,
    "Spacer(modifier = Modifier.height(16.dp))",
    "Spacer(modifier = Modifier.height(8.dp))",
    minimum=2
)

# Compact request/search/suggestion rows without changing their click callbacks.
row_anchor = """modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)"""
row_compact = """modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)"""
patch(friends, row_anchor, row_compact, minimum=3)

# Standardize visible people avatars at 48dp.
patch(friends, "modifier = Modifier.size(44.dp).clip(CircleShape)", "modifier = Modifier.size(48.dp).clip(CircleShape)")
patch(friends, "modifier = Modifier.size(52.dp).clip(CircleShape)", "modifier = Modifier.size(48.dp).clip(CircleShape)")
patch(
    friends,
    'Text("Добавить друга", style = androidx.compose.material3.MaterialTheme.typography.titleLarge)',
    'Text("Добавить друга", style = androidx.compose.material3.MaterialTheme.typography.titleMedium)'
)

print("Compact Friends UI installed: 48dp avatars, 64dp people rows, tighter spacing; existing VK actions and profile routes preserved.")
