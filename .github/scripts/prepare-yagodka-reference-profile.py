#!/usr/bin/env python3
"""Align the live VK profile composition with the approved YAGODKA profile reference."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")


def patch(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: {label}: expected one anchor, found {count}: {old[:120]!r}")
    source = source.replace(old, new, 1)


for import_line in (
    "import androidx.compose.foundation.border\n",
    "import androidx.compose.ui.draw.alpha\n",
    "import androidx.compose.ui.text.style.TextAlign\n",
):
    if import_line not in source:
        anchor = "import androidx.compose.foundation.background\n" if "foundation.border" in import_line else (
            "import androidx.compose.ui.draw.clip\n" if "ui.draw.alpha" in import_line else
            "import androidx.compose.ui.text.style.TextOverflow\n"
        )
        if source.count(anchor) != 1:
            raise RuntimeError("Profile reference import anchor missing: " + anchor.strip())
        source = source.replace(anchor, anchor + import_line, 1)

old_cover = """            item {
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
"""
new_cover = """            item {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(252.dp)
                        .clip(RoundedCornerShape(26.dp))
                ) {
                    AsyncImage(
                        model = screenState.avatarUrl,
                        contentDescription = null,
                        modifier = Modifier.fillMaxSize().alpha(0.36f),
                        contentScale = ContentScale.Crop
                    )
                    Box(
                        modifier = Modifier.fillMaxSize().background(
                            Brush.verticalGradient(
                                listOf(Color(0x661A0718), Color(0xF0170B19))
                            )
                        )
                    )
                    Text(
                        "♛  🍓  ♡",
                        modifier = Modifier.align(Alignment.TopCenter).padding(top = 14.dp),
                        color = Color(0xFFFF8FC1),
                        fontSize = 25.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Column(
                        modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 16.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(5.dp)
                    ) {
                        AsyncImage(
                            model = screenState.avatarUrl,
                            contentDescription = "Аватар профиля",
                            modifier = Modifier
                                .size(102.dp)
                                .clip(CircleShape)
                                .border(3.dp, Color(0xFFFF83B8), CircleShape)
                                .clickable(enabled = !screenState.avatarUrl.isNullOrBlank()) {
                                    onPhotoClicked(screenState.avatarUrl.orEmpty())
                                },
                            contentScale = ContentScale.Crop,
                            placeholder = painterResource(R.drawable.ic_account_circle_fill_round_24)
                        )
                        Text(
                            screenState.fullName?.takeIf { it.isNotBlank() } ?: "Профиль VK",
                            color = Color.White,
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            textAlign = TextAlign.Center
                        )
                        Text(
                            "YAGODKA ♡",
                            color = Color(0xFFFFB4D1),
                            style = MaterialTheme.typography.labelLarge,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                }
            }
"""
patch(old_cover, new_cover, "profile cover and centered avatar")

old_info = """            item {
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
"""
new_info = """            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    ProfileStatCard(
                        modifier = Modifier.weight(1f),
                        title = "VK ID",
                        value = screenState.userId?.toString() ?: "—"
                    )
                    ProfileStatCard(
                        modifier = Modifier.weight(1f),
                        title = "СТАТУС",
                        value = screenState.onlineLabel ?: "Неизвестен"
                    )
                }
            }

            item {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(22.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(16.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(13.dp)
                    ) {
                        Text("♛", color = MaterialTheme.colorScheme.primary, fontSize = 27.sp)
                        Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                            Text("Статус", color = MaterialTheme.colorScheme.onSurfaceVariant,
                                style = MaterialTheme.typography.labelMedium)
                            Text("Живи. Общайся. Создавай. ♡", color = MaterialTheme.colorScheme.onSurface,
                                style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
                        }
                    }
                }
            }

            screenState.birthday?.takeIf { it.isNotBlank() }?.let { birthday ->
                item {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(18.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                    ) {
                        Column(Modifier.padding(16.dp)) {
                            ProfileInfoRow("День рождения", birthday)
                        }
                    }
                }
            }

            item {
                Button(
                    modifier = Modifier.fillMaxWidth(),
                    enabled = screenState.userId != null,
                    onClick = {
                        context.startActivity(
                            Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/edit"))
                        )
                    },
                    shape = RoundedCornerShape(18.dp)
                ) { Text("Редактировать профиль") }
            }

            item {
                Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    ProfileMenuRow("Друзья", "♙", screenState.userId != null) {
                        screenState.userId?.let { id ->
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/friends?id=$id")))
                        }
                    }
                    ProfileMenuRow("Фотографии", "▧", screenState.userId != null) {
                        screenState.userId?.let { id ->
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/albums$id")))
                        }
                    }
                    ProfileMenuRow("Музыка", "♫", screenState.userId != null) {
                        screenState.userId?.let { id ->
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/audios$id")))
                        }
                    }
                    ProfileMenuRow("Видео", "▶", screenState.userId != null) {
                        screenState.userId?.let { id ->
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/videos$id")))
                        }
                    }
                    ProfileMenuRow("Подписки", "♧", screenState.userId != null) {
                        screenState.userId?.let { id ->
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/followers?id=$id")))
                        }
                    }
                }
            }
"""
patch(old_info, new_info, "profile stats, status, edit action and menu")

helpers = """
@Composable
private fun ProfileStatCard(
    modifier: Modifier,
    title: String,
    value: String
) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(18.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
    ) {
        Column(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 13.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Text(title, color = MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
            Text(value, color = MaterialTheme.colorScheme.onSurface,
                style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold,
                maxLines = 1, overflow = TextOverflow.Ellipsis, textAlign = TextAlign.Center)
        }
    }
}

@Composable
private fun ProfileMenuRow(
    title: String,
    marker: String,
    enabled: Boolean,
    onClick: () -> Unit
) {
    Surface(
        modifier = Modifier.fillMaxWidth().clickable(enabled = enabled, onClick = onClick),
        shape = RoundedCornerShape(18.dp),
        color = MaterialTheme.colorScheme.surfaceVariant
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 13.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(13.dp)
        ) {
            Text(marker, color = MaterialTheme.colorScheme.primary, fontSize = 22.sp)
            Text(title, modifier = Modifier.weight(1f), color = MaterialTheme.colorScheme.onSurface,
                style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
            Text("›", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 25.sp)
        }
    }
}

"""
if "private fun ProfileStatCard(" not in source:
    anchor = "@Composable\nprivate fun ProfileInfoRow("
    if source.count(anchor) != 1:
        raise RuntimeError("Profile stat helper insertion anchor missing")
    source = source.replace(anchor, helpers + anchor, 1)

path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT profile now follows the reference cover, centered avatar, status card and menu.")
