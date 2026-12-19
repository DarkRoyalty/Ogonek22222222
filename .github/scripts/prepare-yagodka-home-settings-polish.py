#!/usr/bin/env python3
"""Polish the YAGODKA NEXT Home and Settings destinations after the shared UI pass."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

home = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home.parent.mkdir(parents=True, exist_ok=True)
home.write_text(r'''package dev.meloda.yagodka.home

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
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
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.foundation.BorderStroke
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val BerryPink = Color(0xFFFF8EAC)
private val PlumDeep = Color(0xFF241827)
private val PlumSoft = Color(0xFF493047)

@Composable
fun YagodkaHomeScreen(
    accountName: String?,
    onOpenFriends: () -> Unit,
    onOpenMessages: () -> Unit,
    onOpenProfile: () -> Unit
) {
    val greetingName = accountName
        ?.trim()
        ?.takeIf { it.isNotEmpty() }
        ?.substringBefore(" ")
        ?: "снова"

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp)
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text(
                    text = "YAGODKA NEXT",
                    color = BerryPink,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 2.2.sp
                )
                Text(
                    text = "Привет, $greetingName",
                    style = MaterialTheme.typography.headlineLarge,
                    fontWeight = FontWeight.ExtraBold,
                    color = MaterialTheme.colorScheme.onBackground
                )
                Text(
                    text = "Рады видеть тебя здесь",
                    style = MaterialTheme.typography.bodyLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }

        item {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(30.dp))
                    .background(
                        Brush.linearGradient(
                            listOf(Color(0xFF6D3455), PlumDeep, Color(0xFF33243D))
                        )
                    )
            ) {
                Column(
                    modifier = Modifier.padding(horizontal = 22.dp, vertical = 23.dp),
                    verticalArrangement = Arrangement.spacedBy(13.dp)
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Surface(
                            color = Color(0x44FFFFFF),
                            shape = RoundedCornerShape(50.dp)
                        ) {
                            Text(
                                text = "ТВОЁ ПРОСТРАНСТВО",
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 7.dp),
                                color = Color(0xFFFFEAF0),
                                fontSize = 10.sp,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 1.1.sp
                            )
                        }
                        Box(
                            modifier = Modifier
                                .size(42.dp)
                                .clip(CircleShape)
                                .background(Color(0x33FFFFFF)),
                            contentAlignment = Alignment.Center
                        ) {
                            Text("✦", color = Color.White, fontSize = 22.sp)
                        }
                    }
                    Text(
                        text = "Всё важное —\nв одном месте",
                        color = Color.White,
                        style = MaterialTheme.typography.headlineMedium,
                        fontWeight = FontWeight.ExtraBold,
                        lineHeight = 34.sp
                    )
                    Text(
                        text = "Сообщения, друзья и твоя страница VK — в едином интерфейсе Ягодки.",
                        color = Color(0xFFEBDCE8),
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Button(
                            onClick = onOpenMessages,
                            shape = RoundedCornerShape(15.dp)
                        ) {
                            Text("Открыть сообщения", fontWeight = FontWeight.Bold)
                        }
                        OutlinedButton(
                            onClick = onOpenFriends,
                            shape = RoundedCornerShape(15.dp)
                        ) {
                            Text("Друзья")
                        }
                    }
                }
            }
        }

        item {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "БЫСТРЫЙ ДОСТУП",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 1.5.sp
                )
                Text(
                    text = "3 раздела",
                    color = BerryPink,
                    style = MaterialTheme.typography.labelMedium
                )
            }
        }

        item {
            HomeShortcut(
                marker = "01",
                symbol = "✉",
                title = "Сообщения",
                description = "Личные диалоги и беседы VK",
                onClick = onOpenMessages
            )
        }
        item {
            HomeShortcut(
                marker = "02",
                symbol = "♡",
                title = "Друзья",
                description = "Твои контакты и знакомства",
                onClick = onOpenFriends
            )
        }
        item {
            HomeShortcut(
                marker = "03",
                symbol = "◉",
                title = "Мой профиль",
                description = "Личная страница и информация аккаунта",
                onClick = onOpenProfile
            )
        }

        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = MaterialTheme.colorScheme.surface,
                shape = RoundedCornerShape(20.dp)
            ) {
                Column(
                    modifier = Modifier.padding(horizontal = 17.dp, vertical = 15.dp),
                    verticalArrangement = Arrangement.spacedBy(5.dp)
                ) {
                    Text(
                        text = "YAGODKA NEXT",
                        color = BerryPink,
                        fontWeight = FontWeight.Bold,
                        fontSize = 10.sp,
                        letterSpacing = 1.4.sp
                    )
                    Text(
                        text = "Только реальные данные подключённого аккаунта. Никаких выдуманных уведомлений и активности.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodySmall
                    )
                }
            }
            Spacer(modifier = Modifier.height(8.dp))
        }
    }
}

@Composable
private fun HomeShortcut(
    marker: String,
    symbol: String,
    title: String,
    description: String,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(23.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Surface(
                modifier = Modifier.size(48.dp),
                color = PlumSoft,
                shape = RoundedCornerShape(16.dp)
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Text(
                        text = symbol,
                        color = BerryPink,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = description,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            Text(
                text = marker,
                color = BerryPink,
                fontSize = 11.sp,
                fontWeight = FontWeight.ExtraBold
            )
        }
    }
}
''', encoding="utf-8")

settings_path = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
settings = root / settings_path
source = settings.read_text(encoding="utf-8")

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"Expected one {label} anchor in {settings_path}, found {count}")
    return text.replace(old, new, 1)

source = replace_once(
    source,
    "import androidx.compose.material3.Scaffold\n",
    "import androidx.compose.material3.Scaffold\n"
    "import androidx.compose.material3.Surface\n",
    "Surface import"
)
settings_header_anchor = """            item {
                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                OutlinedTextField(
"""
settings_header_replacement = """            item {
                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    Text(
                        text = "ТВОЯ ЯГОДКА",
                        color = Color(0xFFFF8EAC),
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                    )
                    Text(
                        text = "Настрой всё под себя",
                        color = MaterialTheme.colorScheme.onBackground,
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                    )
                    Text(
                        text = "Внешний вид, приватность и поведение приложения",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Surface(
                        modifier = Modifier.fillMaxWidth(),
                        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                        shape = MaterialTheme.shapes.large,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.48f)),
                        shadowElevation = 4.dp
                    ) {
                        Text(
                            text = "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ",
                            modifier = Modifier.padding(horizontal = 14.dp, vertical = 11.dp),
                            color = Color(0xFFFFB4C7),
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                        )
                    }
                }
                OutlinedTextField(
"""
if source.count(settings_header_anchor) == 1:
    source = source.replace(settings_header_anchor, settings_header_replacement, 1)
elif "ПЕРСОНАЛИЗАЦИЯ" not in source:
    raise RuntimeError(f"Expected existing settings intro or one insertion anchor in {settings_path}")
settings.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Home and Settings visual polish applied.")
