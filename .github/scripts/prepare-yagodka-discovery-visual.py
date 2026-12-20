#!/usr/bin/env python3
"""Polish the VK discovery screen with consistent translucent berry-glass surfaces."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        if "YagodkaPanel(" in source and label in {"discovery hero glass card", "discovery result glass card"}:
            print(f"Discovery visual pass: {label} already uses the shared YAGODKA panel; legacy card styling skipped.")
            return
        raise RuntimeError(f"Discovery visual pass: {label} anchor count is {count}, expected 1")
    source = source.replace(old, new, 1)

anchor = "import androidx.compose.foundation.shape.RoundedCornerShape\n"
replace_once(anchor, anchor + "import androidx.compose.foundation.BorderStroke\n", "BorderStroke import")

replace_once(
'''            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 5.dp)
''',
'''            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.76f)),
            border = BorderStroke(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.24f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 7.dp)
''',
"discovery hero glass card"
)

replace_once(
'''                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
''',
'''                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp).horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
''',
"feed filter horizontal scrolling"
)

replace_once(
'''                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                FilterChip(
                    selected = communityFilter == "mine",
''',
'''                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp).horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                FilterChip(
                    selected = communityFilter == "all",
''',
"community filter horizontal scrolling"
)

replace_once(
'''                    ), shape = RoundedCornerShape(18.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
''',
'''                    ), shape = RoundedCornerShape(22.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.72f)),
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)),
                        elevation = CardDefaults.cardElevation(defaultElevation = 3.dp)) {
''',
"discovery result glass card"
)

path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT discovery glass surfaces and compact filter scrolling installed.")
