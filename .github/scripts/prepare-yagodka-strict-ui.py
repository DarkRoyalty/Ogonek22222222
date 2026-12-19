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

# 1. Profile: full branded composition, while showing only fields returned by VK.
profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile.write_text(r'''package dev.meloda.fast.profile.presentation

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import dev.meloda.fast.profile.model.ProfileScreenState
import dev.meloda.fast.ui.R

@Composable
fun ProfileRoute(
    screenState: ProfileScreenState,
    onSettingsButtonClicked: () -> Unit,
    onPhotoClicked: (url: String) -> Unit,
) {
    ProfileScreen(
        screenState = screenState,
        onSettingsButtonClicked = onSettingsButtonClicked,
        onPhotoClicked = onPhotoClicked
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {}
) {
    val context = LocalContext.current
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            TopAppBar(
                title = {
                    Column(verticalArrangement = Arrangement.spacedBy(1.dp)) {
                        Text("Моя страница", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Text("Профиль VK", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                },
                actions = {
                    IconButton(onClick = onSettingsButtonClicked) {
                        Icon(
                            painter = painterResource(R.drawable.ic_settings_round_24),
                            contentDescription = "Настройки"
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.background,
                    titleContentColor = MaterialTheme.colorScheme.onBackground,
                    actionIconContentColor = MaterialTheme.colorScheme.primary
                )
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier.fillMaxWidth(),
            contentPadding = PaddingValues(
                start = 18.dp,
                top = padding.calculateTopPadding() + 12.dp,
                end = 18.dp,
                bottom = padding.calculateBottomPadding() + 24.dp
            ),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            item {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(156.dp)
                        .clip(RoundedCornerShape(26.dp))
                        .background(
                            Brush.linearGradient(
                                listOf(
                                    Color(0xFF4B233D),
                                    Color(0xFF8C3E61),
                                    Color(0xFF301D38)
                                )
                            )
                        )
                ) {
                    Column(
                        modifier = Modifier.align(Alignment.BottomStart).padding(20.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Text(
                            "YAGODKA NEXT",
                            color = Color(0xFFFFC2D5),
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.ExtraBold
                        )
                        Text(
                            "ТВОЯ СТРАНИЦА",
                            color = Color.White,
                            style = MaterialTheme.typography.headlineSmall,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }
            }

            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(15.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    AsyncImage(
                        model = screenState.avatarUrl,
                        contentDescription = "Аватар профиля",
                        modifier = Modifier
                            .size(94.dp)
                            .clip(CircleShape)
                            .clickable(enabled = !screenState.avatarUrl.isNullOrBlank()) {
                                onPhotoClicked(screenState.avatarUrl.orEmpty())
                            },
                        contentScale = ContentScale.Crop,
                        placeholder = painterResource(R.drawable.ic_account_circle_fill_round_24)
                    )
                    Column(
                        modifier = Modifier.weight(1f),
                        verticalArrangement = Arrangement.spacedBy(5.dp)
                    ) {
                        Text(
                            screenState.fullName?.takeIf { it.isNotBlank() } ?: "Профиль VK",
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis
                        )
                        screenState.onlineLabel?.let { label ->
                            Surface(
                                shape = CircleShape,
                                color = MaterialTheme.colorScheme.primaryContainer
                            ) {
                                Text(
                                    label,
                                    modifier = Modifier.padding(horizontal = 11.dp, vertical = 5.dp),
                                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                                    style = MaterialTheme.typography.labelMedium
                                )
                            }
                        }
                    }
                }
            }

            if (screenState.isLoading && screenState.fullName == null) {
                item {
                    Box(Modifier.fillMaxWidth().padding(24.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator()
                    }
                }
            }

            item {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(22.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(
                            "ИНФОРМАЦИЯ",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.Bold
                        )
                        screenState.userId?.let { ProfileInfoRow("VK ID", it.toString()) }
                        screenState.onlineLabel?.let { ProfileInfoRow("Статус", it) }
                        screenState.birthday?.takeIf { it.isNotBlank() }?.let { ProfileInfoRow("День рождения", it) }
                        if (screenState.userId == null && screenState.onlineLabel == null && screenState.birthday.isNullOrBlank()) {
                            Text(
                                "Дополнительные сведения не предоставлены VK для этого профиля.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                style = MaterialTheme.typography.bodySmall
                            )
                        }
                    }
                }
            }

            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Button(
                        modifier = Modifier.weight(1f),
                        onClick = onSettingsButtonClicked,
                        shape = RoundedCornerShape(16.dp)
                    ) { Text("Настройки") }
                    OutlinedButton(
                        modifier = Modifier.weight(1f),
                        enabled = screenState.userId != null,
                        onClick = {
                            screenState.userId?.let { id ->
                                context.startActivity(
                                    Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/id" + id))
                                )
                            }
                        },
                        shape = RoundedCornerShape(16.dp)
                    ) { Text("Открыть VK") }
                }
            }

            item {
                Text(
                    "Данные профиля загружаются из подключённого аккаунта. Недоступные VK сведения не подменяются демонстрационными значениями.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
    }
}

@Composable
private fun ProfileInfoRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
        Text(value, color = MaterialTheme.colorScheme.onSurface, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
    }
}
''', encoding="utf-8")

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

# 3. Settings: add the strict-template intro above the existing live search.
settings = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
patch(
    settings,
'''                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                OutlinedTextField(
''',
'''                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                Text(
                    "ПЕРСОНАЛИЗАЦИЯ",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                    color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
                Text(
                    "Собери интерфейс под себя",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
                Text(
                    "Внешний вид, поведение, приватность и инструменты Ягодки.",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
                OutlinedTextField(
'''
)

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
patch(
    hub,
'''                Text("YAGODKA NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Инструменты", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Медиатека, защита данных и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
''',
'''                Text("YAGODKA NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Центр управления", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Резервные копии, приватность, избранное, QR и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
'''
)

print("YAGODKA NEXT strict UI composition applied: profile, friends, settings, media and systems hub.")


# 6. Dedicated Voice Studio destination inside Media Hub.
voice_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVoiceStudioScreen.kt"
voice_screen.write_text(r'''package dev.meloda.fast.presentation

import androidx.compose.runtime.Composable
import dev.meloda.yagodka.voice.VoiceStudioPanel

@Composable
fun YagodkaVoiceStudioScreen() {
    VoiceStudioPanel()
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
    indent + 'else -> YagodkaVoiceStudioScreen()'
]
media_path.write_text("\n".join(media_lines) + "\n", encoding="utf-8")
