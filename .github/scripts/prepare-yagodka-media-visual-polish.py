#!/usr/bin/env python3
"""Apply the YAGODKA NEXT visual treatment to the VK Media Hub."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

def once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)

once(
    "import androidx.compose.foundation.clickable\n",
    "import androidx.compose.foundation.clickable\n"
    "import androidx.compose.foundation.background\n"
    "import androidx.compose.ui.draw.clip\n"
    "import androidx.compose.foundation.layout.Box\n"
    "import androidx.compose.ui.graphics.Brush\n"
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.material3.Surface\n",
    "visual imports"
)

once(
'''        ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp) {
''',
'''        Box(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 4.dp)
                .clip(RoundedCornerShape(26.dp))
                .background(
                    Brush.linearGradient(
                        listOf(Color(0xFF713451), Color(0xFF39243F), Color(0xFF251D30))
                    )
                )
        ) {
            Column(
                modifier = Modifier.padding(horizontal = 19.dp, vertical = 17.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Text(
                    "ТВОИ МОМЕНТЫ",
                    color = Color(0xFFFFB8CF),
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 1.6.sp
                )
                Text(
                    "Воспоминания\\nв одном месте",
                    color = Color.White,
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.ExtraBold,
                    lineHeight = 29.sp
                )
                Text(
                    "Фотографии и видео из подключённого профиля VK.",
                    color = Color(0xFFE9DCE8),
                    style = MaterialTheme.typography.bodySmall
                )
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    Surface(
                        color = Color(0x2EFFFFFF),
                        shape = RoundedCornerShape(13.dp)
                    ) {
                        Text(
                            "Фото  ·  ${photos.size}",
                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                            color = Color.White,
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                    Surface(
                        color = Color(0x2EFFFFFF),
                        shape = RoundedCornerShape(13.dp)
                    ) {
                        Text(
                            "Видео  ·  ${videos.size}",
                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                            color = Color.White,
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                }
            }
        }
        ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp) {
''',
    "Media Hub hero panel"
)

once(
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\nimport androidx.compose.ui.unit.sp\n",
    "sp import"
)

path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Media Hub hero panel and live photo/video counters applied.")
