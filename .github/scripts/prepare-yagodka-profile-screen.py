#!/usr/bin/env python3
"""Generate the single canonical YAGODKA NEXT live VK profile screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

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
import androidx.compose.foundation.layout.fillMaxSize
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
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import dev.meloda.fast.profile.model.ProfileScreenState
import dev.meloda.fast.ui.R

@Composable
fun ProfileRoute(
    screenState: ProfileScreenState,
    onSettingsButtonClicked: () -> Unit,
    onPhotoClicked: (url: String) -> Unit,
    onOpenFriends: () -> Unit = {},
    onOpenPhotos: () -> Unit = {},
    onOpenMusic: () -> Unit = {},
    onOpenSubscriptions: () -> Unit = {},
) {
    ProfileScreen(
        screenState = screenState,
        onSettingsButtonClicked = onSettingsButtonClicked,
        onPhotoClicked = onPhotoClicked,
        onOpenFriends = onOpenFriends,
        onOpenPhotos = onOpenPhotos,
        onOpenMusic = onOpenMusic,
        onOpenSubscriptions = onOpenSubscriptions
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {},
    onOpenFriends: () -> Unit = {},
    onOpenPhotos: () -> Unit = {},
    onOpenMusic: () -> Unit = {},
    onOpenSubscriptions: () -> Unit = {}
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
                actions = {},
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
                    Spacer(modifier = Modifier.weight(1f))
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

print("Canonical YAGODKA NEXT live VK profile screen generated.")
