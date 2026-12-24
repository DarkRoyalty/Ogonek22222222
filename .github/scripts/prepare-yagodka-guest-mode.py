#!/usr/bin/env python3
"""Add a local, read-only guest preview to the YAGODKA NEXT sign-in screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# Guest preview below belongs to the retired Fast Messenger Compose login.
# Canonical YAGODKA has its own entry flow and must not patch this screen.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger guest preview for canonical YAGODKA.")
    raise SystemExit(0)
path = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt"
source = path.read_text(encoding="utf-8")

def once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Guest mode patch anchor expected once, got {count}: {old[:100]!r}")
    source = source.replace(old, new, 1)

if "fun YagodkaGuestPreview(" in source:
    raise SystemExit("Guest preview already exists; refusing to apply twice")

once("import androidx.compose.runtime.Composable\n",
     "import androidx.compose.runtime.Composable\nimport androidx.compose.foundation.horizontalScroll\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.rememberScrollState\nimport androidx.compose.foundation.layout.navigationBarsPadding\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.saveable.rememberSaveable\nimport androidx.compose.runtime.setValue\n")

once("    val context = LocalContext.current\n    val focusManager = LocalFocusManager.current\n",
     "    val context = LocalContext.current\n    val focusManager = LocalFocusManager.current\n    var guestPreview by rememberSaveable { mutableStateOf(false) }\n    if (guestPreview) {\n        YagodkaGuestPreview(onExit = { guestPreview = false })\n        return\n    }\n")

once('                TextButton(onClick = { handleIntent(LoginIntent.SignInButtonClick) }, modifier = Modifier.padding(top = 8.dp)) {\n                    Text("Другой аккаунт", color = Color(0xFFFF5BBE))\n                }\n',
     '                TextButton(onClick = { handleIntent(LoginIntent.SignInButtonClick) }, modifier = Modifier.padding(top = 8.dp)) {\n                    Text("Другой аккаунт", color = Color(0xFFFF5BBE))\n                }\n                TextButton(onClick = { guestPreview = true }, modifier = Modifier.padding(top = 2.dp)) {\n                    Text("Продолжить как гость", color = Color(0xFFFFB3E3), fontWeight = FontWeight.SemiBold)\n                }\n')

once('                Spacer(Modifier.height(18.dp))\n                Text(\n                    "Продолжая, вы входите в свой аккаунт VK.',
     '                TextButton(onClick = { guestPreview = true }, modifier = Modifier.align(Alignment.CenterHorizontally)) {\n                    Text("Посмотреть без входа", color = Color(0xFFFFB3E3), fontWeight = FontWeight.SemiBold)\n                }\n                Spacer(Modifier.height(18.dp))\n                Text(\n                    "Продолжая, вы входите в свой аккаунт VK.')

guest = r'''

@Composable
private fun YagodkaGuestPreview(onExit: () -> Unit) {
    var selectedTab by rememberSaveable { mutableStateOf("Главная") }
    val berry = Color(0xFFFF55B8)
    val bg = Color(0xFF090610)
    val panel = Color(0xFF1A1027)
    val text = Color(0xFFFFF4FF)
    val muted = Color(0xFFCAB8D8)
    val tabs = listOf("Главная", "Сообщения", "Лента", "Профиль")
    val icons = listOf("⌂", "▤", "♡", "♙")

    androidx.compose.foundation.layout.Column(
        modifier = Modifier.fillMaxSize().background(bg).statusBarsPadding()
    ) {
        androidx.compose.foundation.layout.Row(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text("Ягодка NEXT", color = berry, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp, style = MaterialTheme.typography.titleLarge)
                Text("ГОСТЕВОЙ ПРОСМОТР", color = muted, style = MaterialTheme.typography.labelSmall, letterSpacing = 1.sp)
            }
            TextButton(onClick = onExit) { Text("Войти", color = text) }
        }
        Surface(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp),
            color = Color(0xFF28142F),
            shape = RoundedCornerShape(16.dp),
            border = BorderStroke(1.dp, Color(0x66FF55B8))
        ) {
            Text(
                "Демонстрационный режим · данные примерные · действия VK отключены",
                modifier = Modifier.padding(horizontal = 14.dp, vertical = 9.dp),
                color = Color(0xFFFFC5E8),
                style = MaterialTheme.typography.labelSmall
            )
        }
        androidx.compose.foundation.lazy.LazyColumn(
            modifier = Modifier.weight(1f).fillMaxWidth(),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(horizontal = 16.dp, vertical = 12.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item {
                when (selectedTab) {
                    "Главная" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Surface(
                                modifier = Modifier.fillMaxWidth(),
                                shape = RoundedCornerShape(24.dp),
                                color = panel,
                                border = BorderStroke(1.dp, Color(0x66FF55B8))
                            ) {
                                androidx.compose.foundation.layout.Column(
                                    modifier = Modifier.padding(18.dp),
                                    verticalArrangement = Arrangement.spacedBy(7.dp)
                                ) {
                                    Text("🍓", fontSize = 34.sp)
                                    Text("Добро пожаловать", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                                    Text("Твой VK-клиент ♡", color = berry, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                                    Text("Твоё новое пространство VK.", color = muted, style = MaterialTheme.typography.bodyMedium)
                                }
                            }
                            Text("БЫСТРЫЙ ДОСТУП", color = berry, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold, letterSpacing = 1.sp)
                            androidx.compose.foundation.layout.Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                                GuestPreviewCard("Сообщения", "Диалоги и чаты", panel, text, muted, Modifier.weight(1f))
                                GuestPreviewCard("Лента", "Новости и истории", panel, text, muted, Modifier.weight(1f))
                            }
                            androidx.compose.foundation.layout.Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                                GuestPreviewCard("Друзья", "Твои контакты", panel, text, muted, Modifier.weight(1f))
                                GuestPreviewCard("Профиль", "Твоя страница", panel, text, muted, Modifier.weight(1f))
                            }
                        }
                    }
                    "Сообщения" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Сообщения", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Анастасия Петрова", "Голосовое сообщение · 0:12 · 21:47", panel, text, muted)
                            GuestPreviewCard("Даня Кузнецов", "Круто! 🔥 · 21:32", panel, text, muted)
                            GuestPreviewCard("Лучшие друзья ♡", "Вы: Уже бегу! · 20:18", panel, text, muted)
                            GuestPreviewCard("София Иванова", "Фото · 17:12", panel, text, muted)
                        }
                    }
                    "Лента" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Лента", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            Text("ИСТОРИИ", color = berry, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold, letterSpacing = 1.sp)
                            androidx.compose.foundation.layout.Row(
                                modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                                horizontalArrangement = Arrangement.spacedBy(13.dp)
                            ) {
                                GuestStoryItem("Ваша", "+", true, berry, muted)
                                GuestStoryItem("Анастасия", "А", false, berry, muted)
                                GuestStoryItem("Даня", "Д", false, berry, muted)
                                GuestStoryItem("София", "С", false, berry, muted)
                                GuestStoryItem("Команда", "Я", false, berry, muted)
                            }
                            GuestPreviewCard("Ягодка NEXT ♡", "Новая версия уже близко…\nСледите за обновлениями! 💗", panel, text, muted)
                            GuestPreviewCard("Новости сообщества", "Здесь будут публикации и обновления сообществ VK.", panel, text, muted)
                        }
                    }
                    else -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Профиль", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Гость Ягодка", "Войдите через VK, чтобы загрузить свой профиль и данные.", panel, text, muted)
                            GuestPreviewCard("Друзья · Фотографии · Музыка", "Ваши разделы будут доступны после авторизации.", panel, text, muted)
                            TextButton(onClick = onExit) { Text("Войти через VK", color = berry) }
                        }
                    }
                }
            }
        }
        Surface(
            modifier = Modifier.fillMaxWidth().navigationBarsPadding(),
            color = Color(0xFF140D20),
            shadowElevation = 14.dp,
            border = BorderStroke(1.dp, Color(0x332D1639))
        ) {
            androidx.compose.foundation.layout.Row(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 9.dp),
                horizontalArrangement = Arrangement.SpaceAround,
                verticalAlignment = Alignment.CenterVertically
            ) {
                tabs.forEachIndexed { index, tab ->
                    val selected = selectedTab == tab
                    androidx.compose.foundation.layout.Column(
                        modifier = Modifier.weight(1f).clickable { selectedTab = tab },
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(2.dp)
                    ) {
                        Text(
                            icons[index],
                            color = if (selected) berry else muted,
                            fontSize = 25.sp,
                            fontWeight = if (selected) FontWeight.Bold else FontWeight.Normal
                        )
                        if (selected) {
                            Surface(
                                modifier = Modifier.size(width = 16.dp, height = 3.dp),
                                shape = CircleShape,
                                color = berry
                            ) {}
                        } else {
                            Spacer(Modifier.height(3.dp))
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun GuestStoryItem(title: String, initials: String, own: Boolean, berry: Color, muted: Color) {
    androidx.compose.foundation.layout.Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(5.dp)
    ) {
        Surface(
            modifier = Modifier.size(62.dp),
            shape = CircleShape,
            color = Color(0xFF24152D),
            border = BorderStroke(2.dp, berry.copy(alpha = if (own) 0.9f else 0.65f))
        ) {
            androidx.compose.foundation.layout.Box(contentAlignment = Alignment.Center) {
                Text(initials, color = if (own) berry else Color(0xFFFFD8EF), fontSize = 22.sp, fontWeight = FontWeight.Bold)
            }
        }
        Text(title, color = muted, style = MaterialTheme.typography.labelSmall, maxLines = 1)
    }
}

@Composable
private fun GuestPreviewCard(
    title: String,
    body: String,
    panel: Color,
    text: Color,
    muted: Color,
    modifier: Modifier = Modifier
) {
    Surface(
        modifier = modifier.fillMaxWidth(),
        color = panel,
        shape = RoundedCornerShape(20.dp),
        border = BorderStroke(1.dp, Color(0x33D85BFF)),
        shadowElevation = 3.dp
    ) {
        androidx.compose.foundation.layout.Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(title, color = text, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            Text(body, color = muted, style = MaterialTheme.typography.bodyMedium, lineHeight = 21.sp)
        }
    }
}
'''

once('@Composable\nfun HandleDialogs(', guest + '\n@Composable\nfun HandleDialogs(')
path.write_text(source, encoding="utf-8")
print("Read-only YAGODKA NEXT guest preview installed on the login screen.")
