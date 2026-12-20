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

old = "        Column(modifier = Modifier.fillMaxWidth()) {\n            Spacer(modifier = Modifier.height(8.dp))"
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
print("Conversation list migrated to shared YagodkaPanel surfaces.")
