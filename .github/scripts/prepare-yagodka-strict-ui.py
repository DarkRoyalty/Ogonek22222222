#!/usr/bin/env python3
"""Apply the complete strict Yagodka NEXT screen composition pass."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# 2. Friends: show real list and online totals before the list.
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends_path = root / friends
friends_text = friends_path.read_text(encoding="utf-8")
for imp in [
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.layout.Row\n",
    "import androidx.compose.material3.Surface\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
]:
    if imp.strip() not in friends_text:
        friends_text = friends_text.replace("import androidx.compose.foundation.layout.Column\n", "import androidx.compose.foundation.layout.Column\n" + imp, 1)
# Insert the friends summary before the first friend item using a structural
# match. Upstream spacing and optional header copy can vary between revisions.
import re
friends_text, inserted = re.subn(
    r'(LazyColumn\(\s*modifier\s*=\s*modifier,\s*state\s*=\s*listState\s*\)\s*\{\s*item\s*\{.*?\}\s*)items\(',
    r'''\1item {
            Surface(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp),
                shape = RoundedCornerShape(18.dp),
                color = MaterialTheme.colorScheme.surfaceVariant
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 13.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(
                            uiFriends.toList().size.toString(),
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                        )
                        Text(
                            "ДРУЗЕЙ",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
            Spacer(modifier = Modifier.height(12.dp))
        }

        items(''',
    friends_text,
    count=1,
    flags=re.DOTALL
)
if inserted != 1:
    raise RuntimeError("Could not locate the first friends LazyColumn item structurally")
friends_path.write_text(friends_text, encoding="utf-8")

# 4. Media Hub: a clearer catalog header and honest category states.
media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
patch(
    media,
'''                Text("YAGODKA NEXT  /  MEDIA", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                Text("Твоя медиатека", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
''',
'''                Text("YAGODKA NEXT  /  MEDIA", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                Text("ТВОЯ БИБЛИОТЕКА", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                Text("Медиатека", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                Text("Фото, видео, музыка и инструменты творчества.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
''',
)

# 5. Systems Hub: visually group the utility destination without changing its actions.
hub = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
# The Services Hub generator runs earlier and now owns this screen's
# header. Apply the legacy card rewrite only when its old header is present;
# otherwise verify the newer VK Services header and leave it untouched.
hub_path = root / hub
hub_source = hub_path.read_text(encoding="utf-8")
legacy_hub_header = '''                Text("YAGODKA NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Инструменты", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Медиатека, защита данных и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
'''
if hub_source.count(legacy_hub_header) == 1:
    hub_source = hub_source.replace(
        legacy_hub_header,
        '''                Text("Ягодка NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Центр управления", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Резервные копии, приватность, избранное, QR и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
''',
        1
    )
elif 'Text("Сервисы"' not in hub_source:
    raise RuntimeError(f"{hub}: neither legacy header nor VK Services header found")
hub_path.write_text(hub_source, encoding="utf-8")

print("YAGODKA NEXT strict UI composition applied: profile, friends, settings, media and systems hub.")


# 6. Dedicated Voice Studio destination inside Media Hub.
voice_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVoiceStudioScreen.kt"
voice_screen.write_text(r'''package dev.meloda.fast.presentation

import androidx.compose.runtime.Composable
import dev.meloda.yagodka.voice.VoiceStudioPanel
import java.io.File

@Composable
fun YagodkaVoiceStudioScreen(
    onClose: () -> Unit,
    onNavigateToMessagesHistory: ((Long, String?) -> Unit)? = null,
) {
    VoiceStudioPanel(
        onClose = onClose,
        onSendToMessage = onNavigateToMessagesHistory?.let { navigate ->
            { peerId, file -> navigate(peerId, file.absolutePath) }
        }
    )
}
''', encoding="utf-8")

media_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
media_source = media_path.read_text(encoding="utf-8")

# The Story/Video installer runs before this script and adds its two tabs.
# Keep that full list intact, then append the dedicated Voice Studio tab.
import re
media_source, tab_count = re.subn(
    r'listOf\("Фото",\s*"Видео",\s*"Музыка",\s*"Документы",\s*"Редактор",\s*"Истории",\s*"Видеостудия"\)\.forEachIndexed \{ index, title ->',
    'listOf("Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос").forEachIndexed { index, title ->',
    media_source,
    count=1
)
if tab_count != 1:
    raise RuntimeError("Media Hub tab list anchor missing or ambiguous")

media_lines = media_source.splitlines()
music_index = next(
    (i for i, line in enumerate(media_lines)
     if line.lstrip().startswith("2 -> ") and "YagodkaMusicCenterScreen()" in line),
    -1
)
if music_index < 0:
    raise RuntimeError("Media Hub Music Center route anchor missing")
route_end = next(
    (i for i in range(music_index + 1, len(media_lines))
     if media_lines[i].lstrip().startswith("else ->")),
    -1
)
if route_end < 0:
    raise RuntimeError("Media Hub fallback route anchor missing")
indent = media_lines[music_index][:len(media_lines[music_index]) - len(media_lines[music_index].lstrip())]
music_route = media_lines[music_index].strip()
media_lines[music_index:route_end + 1] = [
    indent + music_route,
    indent + '3 -> MediaUnavailable("Документы", "Общий каталог документов пока не подключён. Доступные документы открываются из материалов конкретной беседы.")',
    indent + '4 -> YagodkaEditorScreen()',
    indent + '5 -> YagodkaStoryStudioScreen()',
    indent + '6 -> YagodkaVideoStudioScreen()',
    indent + 'else -> YagodkaVoiceStudioScreen(onClose = { selectedTab = 0 }, onNavigateToMessagesHistory = onNavigateToMessagesHistory)'
]
media_path.write_text("\n".join(media_lines) + "\n", encoding="utf-8")
