#!/usr/bin/env python3
"""Add a local, read-only guest preview to the YAGODKA NEXT sign-in screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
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
     "import androidx.compose.runtime.Composable\nimport androidx.compose.foundation.horizontalScroll\nimport androidx.compose.foundation.rememberScrollState\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.saveable.rememberSaveable\nimport androidx.compose.runtime.setValue\n")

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
    val tabs = listOf("Главная", "Сообщения", "Друзья", "Лента", "Медиа", "Сообщества", "Профиль", "Настройки")

    androidx.compose.foundation.layout.Column(
        modifier = Modifier.fillMaxSize().background(bg).statusBarsPadding()
    ) {
        androidx.compose.foundation.layout.Row(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            androidx.compose.foundation.layout.Column {
                Text("YAGODKA NEXT", color = berry, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.4.sp)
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
                modifier = Modifier.padding(horizontal = 14.dp, vertical = 10.dp),
                color = Color(0xFFFFC5E8),
                style = MaterialTheme.typography.labelSmall
            )
        }
        androidx.compose.foundation.layout.Row(
            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 8.dp, vertical = 10.dp),
            horizontalArrangement = Arrangement.SpaceEvenly
        ) {
            tabs.forEach { tab ->
                TextButton(onClick = { selectedTab = tab }) {
                    Text(tab, color = if (selectedTab == tab) berry else muted, fontWeight = if (selectedTab == tab) FontWeight.Bold else FontWeight.Normal)
                }
            }
        }
        androidx.compose.foundation.lazy.LazyColumn(
            modifier = Modifier.weight(1f).fillMaxWidth(),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(horizontal = 16.dp, vertical = 8.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item {
                when (selectedTab) {
                    "Главная" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Твой мир. Твои возможности. ♡", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Быстрый доступ", "Сообщения     Друзья     Сообщества", panel, text, muted)
                            GuestPreviewCard("Твоя страница", "Профиль, фотографии и настройки — в едином стиле YAGODKA.", panel, text, muted)
                            GuestPreviewCard("Медиацентр", "Музыка, истории, редактор фото и инструменты.", panel, text, muted)
                        }
                    }
                    "Сообщения" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Сообщения", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Алина", "Привет! Как тебе новый дизайн? · 12:42", panel, text, muted)
                            GuestPreviewCard("Команда YAGODKA", "Макет интерфейса уже готов ♡ · 11:18", panel, text, muted)
                            GuestPreviewCard("Избранное", "Сохранённые сообщения и материалы · вчера", panel, text, muted)
                            GuestPreviewCard("Поддержка", "Добро пожаловать в демонстрацию · пн", panel, text, muted)
                        }
                    }
                    "Лента" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Новости", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("YAGODKA NEXT", "Новый интерфейс уже здесь ♡\n\nОбновлённые карточки, мягкие оттенки ягодного и плавная навигация.", panel, text, muted)
                            GuestPreviewCard("Сообщества", "Здесь будут публикации и обновления сообществ VK.", panel, text, muted)
                        }
                    }
                    "Друзья" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Друзья", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Алина Смирнова", "В сети · Недавно была в сети", panel, text, muted)
                            GuestPreviewCard("Максим", "Был недавно · Общие друзья", panel, text, muted)
                            GuestPreviewCard("Команда YAGODKA", "Демонстрационный профиль сообщества", panel, text, muted)
                        }
                    }
                    "Медиа" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Медиатека", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Фотографии и видео", "Галерея, альбомы и просмотр медиа VK.", panel, text, muted)
                            GuestPreviewCard("Музыка", "Плеер, очередь воспроизведения и ваша медиатека.", panel, text, muted)
                            GuestPreviewCard("Редактор", "Инструменты обработки фотографий и историй.", panel, text, muted)
                        }
                    }
                    "Сообщества" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Сообщества", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("YAGODKA NEXT", "Новости и обновления проекта · Подписаться", panel, text, muted)
                            GuestPreviewCard("Дизайн и интерфейсы", "Идеи, макеты и обсуждения · Открыть", panel, text, muted)
                            GuestPreviewCard("Музыка сегодня", "Подборки и новые релизы · Открыть", panel, text, muted)
                        }
                    }
                    "Настройки" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Настройки", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Внешний вид", "Тема, акцентный цвет и оформление интерфейса.", panel, text, muted)
                            GuestPreviewCard("Приватность", "Настройки безопасности и управления данными.", panel, text, muted)
                            GuestPreviewCard("Уведомления", "Настройка оповещений и звуков.", panel, text, muted)
                        }
                    }
                    "Профиль" -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Моя страница", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Гость YAGODKA", "Войдите через VK, чтобы загрузить свой профиль и данные.", panel, text, muted)
                            GuestPreviewCard("Мои разделы", "Фотографии · Друзья · Музыка · Настройки", panel, text, muted)
                        }
                    }
                    else -> {
                        androidx.compose.foundation.layout.Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Моя страница", color = text, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            GuestPreviewCard("Гость YAGODKA", "Войдите через VK, чтобы загрузить свой профиль и данные.", panel, text, muted)
                        }
                    }
                }
            }
        }
        Surface(color = Color(0xFF140D20), shadowElevation = 12.dp) {
            androidx.compose.foundation.layout.Row(
                modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(vertical = 8.dp),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                tabs.forEach { tab ->
                    TextButton(onClick = { selectedTab = tab }) {
                        Text(if (selectedTab == tab) "● $tab" else tab, color = if (selectedTab == tab) berry else muted, style = MaterialTheme.typography.labelMedium)
                    }
                }
            }
        }
    }
}

@Composable
private fun GuestPreviewCard(title: String, body: String, panel: Color, text: Color, muted: Color) {
    Surface(
        modifier = Modifier.fillMaxWidth(),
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
