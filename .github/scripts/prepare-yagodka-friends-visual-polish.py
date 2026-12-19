#!/usr/bin/env python3
"""Add the YAGODKA NEXT visual header above the live VK friends catalog."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
source = path.read_text(encoding="utf-8")


def ensure_import(import_line: str, anchor: str) -> None:
    global source
    if import_line not in source:
        if source.count(anchor) != 1:
            raise RuntimeError(f"FriendsList.kt: cannot add import {import_line.strip()}")
        source = source.replace(anchor, anchor + import_line, 1)


ensure_import(
    "import androidx.compose.material3.MaterialTheme\n",
    "import androidx.compose.material3.CircularProgressIndicator\n"
)
ensure_import(
    "import androidx.compose.material3.Text\n",
    "import androidx.compose.material3.MaterialTheme\n"
)
ensure_import(
    "import androidx.compose.ui.text.font.FontWeight\n",
    "import androidx.compose.ui.res.painterResource\n"
)
ensure_import(
    "import androidx.compose.ui.unit.sp\n",
    "import androidx.compose.ui.unit.dp\n"
)

summary_anchor = """        item {
            Surface(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp),
"""
header = """        item {
            Column(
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
            }
            Spacer(modifier = Modifier.height(8.dp))
        }

"""
if "Твои люди" not in source:
    if source.count(summary_anchor) != 1:
        raise RuntimeError("FriendsList.kt: branded friend summary anchor missing or ambiguous")
    source = source.replace(summary_anchor, header + summary_anchor, 1)

path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Friends header installed.")
