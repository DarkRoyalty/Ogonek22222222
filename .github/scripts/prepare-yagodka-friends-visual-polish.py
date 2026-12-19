#!/usr/bin/env python3
"""Add the YAGODKA NEXT visual header to the VK friends list."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"FriendsList.kt: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)

replace_once(
    "import androidx.compose.material3.CircularProgressIndicator\n",
    "import androidx.compose.material3.CircularProgressIndicator\n"
    "import androidx.compose.material3.MaterialTheme\n"
    "import androidx.compose.material3.Text\n"
    "import androidx.compose.ui.text.font.FontWeight\n"
    "import androidx.compose.ui.unit.sp\n",
    "Material 3 typography imports"
)
replace_once(
    """        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            Spacer(modifier = Modifier.height(16.dp))
        }
""",
    """        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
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
""",
    "top-of-list branded header"
)
path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Friends header installed.")
