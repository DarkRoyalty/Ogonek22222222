#!/usr/bin/env python3
"""Generate the single canonical YAGODKA NEXT live VK profile screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# 1. Profile: full branded composition, while showing only fields returned by VK.
profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile.write_text(r'''package dev.meloda.fast.profile.presentation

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
import dev.meloda.fast.ui.components.YagodkaPanel
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.foundation.border
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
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
    Scaffold(
        containerColor = Color.Transparent,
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
                    containerColor = Color.Transparent,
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
                Column(
                    modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Box(
                        modifier = Modifier
                            .size(124.dp)
                            .shadow(22.dp, CircleShape, ambientColor = Color(0x66FF4DB8), spotColor = Color(0x55B03AE0))
                            .border(
                                2.5.dp,
                                Brush.sweepGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9), Color(0xFFFF4DB8))),
                                CircleShape
                            )
                            .padding(5.dp)
                    ) {
                        AsyncImage(
                            model = screenState.avatarUrl,
                            contentDescription = "Аватар профиля",
                            modifier = Modifier
                                .fillMaxSize()
                                .clip(CircleShape)
                                .clickable(enabled = !screenState.avatarUrl.isNullOrBlank()) {
                                    onPhotoClicked(screenState.avatarUrl.orEmpty())
                                },
                            contentScale = ContentScale.Crop,
                            placeholder = painterResource(R.drawable.ic_account_circle_fill_round_24)
                        )
                    }
                    screenState.fullName?.takeIf { it.isNotBlank() }?.let { name ->
                        Text(
                            name,
                            color = Color.White,
                            style = MaterialTheme.typography.headlineSmall,
                            fontWeight = FontWeight.Bold,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                            textAlign = androidx.compose.ui.text.style.TextAlign.Center
                        )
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

            // Optional VK profile fields are intentionally not fabricated.
            // Current ProfileScreenState exposes only isLoading, avatarUrl and fullName.
            // Missing from this screen model: verified badge, friends/followers counters,
            // profile status text, and online presence (online_info exists in VkUserData
            // but ProfileViewModel does not forward it into ProfileScreenState).
            // Crown/decor is omitted because no real entitlement/source is available.

            item {
                YagodkaPanel(
                    modifier = Modifier.fillMaxWidth(),
                    contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp),
                    shape = RoundedCornerShape(20.dp)
                ) {
                    Column(
                        modifier = Modifier.fillMaxWidth(),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        ProfileActionRow("Друзья", "♙", onOpenFriends)
                        ProfileActionRow("Фотографии", "▧", onOpenPhotos)
                        ProfileActionRow("Музыка", "♫", onOpenMusic)
                        ProfileActionRow("Подписки", "♡", onOpenSubscriptions)
                    }
                }
            }

        }
    }
}

@Composable
private fun ProfileActionRow(title: String, glyph: String, onClick: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick).padding(vertical = 9.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text(glyph, color = Color(0xFFFF4DB8), style = MaterialTheme.typography.titleLarge)
        Text(title, modifier = Modifier.weight(1f), color = Color.White, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
        Text("›", color = Color(0xFFB8A8C2), style = MaterialTheme.typography.titleLarge)
    }
}
''')
