#!/usr/bin/env python3
"""Add the subtle berry/crown wallpaper from the approved YAGODKA chat reference."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

for import_line, anchor in (
    ("import androidx.compose.ui.text.font.FontWeight\n", "import androidx.compose.ui.text.input.TextFieldValue\n"),
    ("import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n"),
):
    if import_line not in source:
        if source.count(anchor) != 1:
            raise RuntimeError(f"Chat wallpaper import anchor missing: {anchor.strip()}")
        source = source.replace(anchor, anchor + import_line, 1)

old = """        ) {
            MessagesList(
"""
new = """        ) {
            Text(
                text = "♛",
                modifier = Modifier.align(Alignment.Center),
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.045f),
                fontSize = 196.sp,
                fontWeight = FontWeight.Black
            )
            Text(
                text = "🍓",
                modifier = Modifier.align(Alignment.TopEnd).padding(top = 116.dp, end = 22.dp),
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.12f),
                fontSize = 28.sp
            )
            Text(
                text = "♡",
                modifier = Modifier.align(Alignment.BottomStart).padding(start = 22.dp, bottom = 112.dp),
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.10f),
                fontSize = 48.sp
            )
            Text(
                text = "♛",
                modifier = Modifier.align(Alignment.BottomEnd).padding(end = 24.dp, bottom = 172.dp),
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.07f),
                fontSize = 36.sp
            )

            MessagesList(
"""
if source.count(old) != 1:
    raise RuntimeError(f"{relative}: chat wallpaper insertion anchor count {source.count(old)}")
source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
print("YAGODKA chat wallpaper installed behind message bubbles and composer.")
