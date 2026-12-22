#!/usr/bin/env python3
"""Align the live VK profile composition with the approved YAGODKA profile reference."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")


# Modifier.border belongs to androidx.compose.foundation, not androidx.compose.ui.draw.
source = source.replace("import androidx.compose.ui.draw.border\n", "import androidx.compose.foundation.border\n")


def patch(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: {label}: expected one anchor, found {count}: {old[:120]!r}")
    source = source.replace(old, new, 1)


for import_line in (
    "import androidx.compose.foundation.layout.offset\n",
    "import androidx.compose.material3.Card\n",
    "import androidx.compose.material3.CardDefaults\n",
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
                        .height(264.dp)
                        .clip(RoundedCornerShape(24.dp))
                        .border(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.22f), RoundedCornerShape(24.dp))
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
                            "Ягодка NEXT",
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
                            .size(108.dp)
                            .clip(CircleShape)
                            .border(2.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.38f), CircleShape)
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
                    }
                }
            }
"""
new_cover = """            item {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(264.dp)
                        .clip(RoundedCornerShape(26.dp))
                        .background(
                            Brush.linearGradient(
                                listOf(
                                    Color(0xFF2A0B2B),
                                    Color(0xFF6F1F72),
                                    Color(0xFF1B102B)
                                )
                            )
                        )
                ) {
                    Text(
                        "♛",
                        modifier = Modifier
                            .align(Alignment.TopCenter)
                            .offset(y = (-12).dp)
                            .alpha(0.20f),
                        color = Color(0xFFFF83B8),
                        fontSize = 112.sp,
                        fontWeight = FontWeight.Black
                    )
                    Text(
                        "🍓",
                        modifier = Modifier
                            .align(Alignment.CenterStart)
                            .padding(start = 12.dp)
                            .alpha(0.78f),
                        fontSize = 48.sp
                    )
                    Text(
                        "🍓",
                        modifier = Modifier
                            .align(Alignment.CenterEnd)
                            .padding(end = 12.dp)
                            .alpha(0.78f),
                        fontSize = 48.sp
                    )
                    Box(
                        modifier = Modifier.fillMaxSize().background(
                            Brush.verticalGradient(
                                listOf(Color(0x22080510), Color(0xF0170B19))
                            )
                        )
                    )
                    Text(
                        "Ягодка NEXT",
                        modifier = Modifier.align(Alignment.TopCenter).padding(top = 16.dp),
                        color = Color(0xFFFFB4D1),
                        fontSize = 13.sp,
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
                                .size(108.dp)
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
                            "Ягодка NEXT ♡",
                            color = Color(0xFFFFB4D1),
                            style = MaterialTheme.typography.labelLarge,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                }
            }
"""
patch(old_cover, new_cover, "profile cover and centered avatar")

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
            modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, Color(0x66FF83B8), RoundedCornerShape(18.dp))
            .padding(horizontal = 12.dp, vertical = 13.dp),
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
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(18.dp))
            .border(1.dp, Color(0x55FF83B8), RoundedCornerShape(18.dp))
            .clickable(enabled = enabled, onClick = onClick),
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

profile_menu = """
            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    ProfileStatCard(Modifier.weight(1f), "ДРУЗЬЯ", "—")
                    ProfileStatCard(Modifier.weight(1f), "МУЗЫКА", "—")
                    ProfileStatCard(Modifier.weight(1f), "ПОДПИСКИ", "—")
                }
            }

            item {
                Column(verticalArrangement = Arrangement.spacedBy(9.dp)) {
                    ProfileMenuRow("Редактировать профиль", "✎", enabled = false, onClick = {})
                    ProfileMenuRow("Фотографии", "▧", enabled = true, onClick = onOpenPhotos)
                    ProfileMenuRow("Друзья", "♧", enabled = true, onClick = onOpenFriends)
                    ProfileMenuRow("Музыка", "♫", enabled = true, onClick = onOpenMusic)
                    ProfileMenuRow("Подписки", "♡", enabled = true, onClick = onOpenSubscriptions)
                    ProfileMenuRow("Настройки", "⚙", enabled = true, onClick = onSettingsButtonClicked)
                }
            }

"""
if 'ProfileMenuRow("Редактировать профиль"' not in source:
    note = '''            item {
                Text(
                    "Данные профиля загружаются из подключённого аккаунта. Недоступные VK сведения не подменяются демонстрационными значениями.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
            }'''
    if source.count(note) != 1:
        raise RuntimeError("Profile menu insertion anchor missing or ambiguous")
    source = source.replace(note, profile_menu + note, 1)
elif 'ProfileMenuRow("Фотографии"' not in source:
    raise RuntimeError("Profile menu is partially installed; refusing unsafe rewrite")

path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT profile now follows the reference cover, centered avatar, status card and menu.")
