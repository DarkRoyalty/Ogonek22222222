#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
target = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaFeedPostCard.kt"
screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
component = r'''package dev.meloda.fast.presentation
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.Surface
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import dev.meloda.fast.ui.components.YagodkaPanel
import dev.meloda.fast.ui.theme.YagodkaDesignTokens

@Composable
fun YagodkaFeedPostCard(
    authorName: String, authorAvatarUrl: String?, publishedAt: String,
    text: String, detail: String, imageUrls: List<String>,
    likesCount: Int, isLiked: Boolean, onLike: () -> Unit,
    onOpen: () -> Unit, onShare: () -> Unit, onAuthorClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    var menuExpanded by remember { mutableStateOf(false) }
    var selectedImage by remember { mutableStateOf<String?>(null) }
    YagodkaPanel(
        modifier = modifier.fillMaxWidth(),
        contentPadding = androidx.compose.foundation.layout.PaddingValues(
            horizontal = YagodkaDesignTokens.Spacing.Lg,
            vertical = YagodkaDesignTokens.Spacing.Md
        ),
        shape = RoundedCornerShape(YagodkaDesignTokens.Radius.Large)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(YagodkaDesignTokens.Spacing.Md)
        ) {
            val initials = authorName.trim().split(Regex("\\s+"))
                .take(2).mapNotNull { it.firstOrNull()?.uppercaseChar() }.joinToString("").ifBlank { "VK" }
            androidx.compose.foundation.layout.Box(
                modifier = Modifier.size(40.dp).clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.035f)),
                contentAlignment = Alignment.Center
            ) {
                if (!authorAvatarUrl.isNullOrBlank()) {
                    AsyncImage(model = authorAvatarUrl, contentDescription = "Аватар автора",
                        modifier = Modifier.size(40.dp)
                            .shadow(10.dp, CircleShape, ambientColor = Color(0x55FF4DB8), spotColor = Color(0x44B03AE0))
                            .clip(CircleShape)
                            .border(2.dp, Brush.sweepGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9), Color(0xFFFF4DB8))), CircleShape),
                        contentScale = ContentScale.Crop)
                } else {
                    if (initials.isNotBlank()) Text(initials, color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
                }
            }
            Column(modifier = Modifier.weight(1f).clickable(onClick = onAuthorClick),
                verticalArrangement = Arrangement.spacedBy(2.dp)) {
                if (authorName.isNotBlank()) Text(authorName, color = MaterialTheme.colorScheme.onSurface,
                    style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold,
                    maxLines = 1, overflow = TextOverflow.Ellipsis)
                if (publishedAt.isNotBlank()) Text(publishedAt, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall)
            }
            androidx.compose.foundation.layout.Box {
                TextButton(onClick = { menuExpanded = true }) { Text("⋮", color = MaterialTheme.colorScheme.onSurfaceVariant) }
                DropdownMenu(expanded = menuExpanded, onDismissRequest = { menuExpanded = false }) {
                    DropdownMenuItem(text = { Text("Открыть публикацию") }, onClick = {
                        menuExpanded = false
                        onOpen()
                    })
                    DropdownMenuItem(text = { Text("Поделиться ссылкой") }, onClick = {
                        menuExpanded = false
                        onShare()
                    })
                }
            }
        }
        if (text.isNotBlank() && text != "Публикация VK") {
            Text(text, color = MaterialTheme.colorScheme.onSurface, style = MaterialTheme.typography.bodyLarge)
        }
        if (imageUrls.size == 1) {
            AsyncImage(
                model = imageUrls.first(),
                contentDescription = "Фото публикации",
                modifier = Modifier.fillMaxWidth().height(236.dp)
                    .clip(RoundedCornerShape(20.dp))
                    .clickable { selectedImage = imageUrls.first() },
                contentScale = ContentScale.Crop
            )
        } else if (imageUrls.size > 1) {
            Row(
                Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(YagodkaDesignTokens.Spacing.Sm)
            ) {
                imageUrls.take(8).forEach { url ->
                    AsyncImage(
                        model = url,
                        contentDescription = "Вложение к публикации",
                        modifier = Modifier.size(164.dp)
                            .clip(RoundedCornerShape(20.dp))
                            .clickable { selectedImage = url },
                        contentScale = ContentScale.Crop
                    )
                }
            }
        }
        if (detail.isNotBlank()) Text(detail, color = MaterialTheme.colorScheme.onSurfaceVariant,
            style = MaterialTheme.typography.bodySmall)
        Spacer(Modifier.height(4.dp))
        androidx.compose.material3.HorizontalDivider(
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.34f),
            thickness = 1.dp
        )
        Row(
            Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            Surface(
                onClick = onLike,
                modifier = Modifier.weight(1f),
                shape = RoundedCornerShape(999.dp),
                color = Color.White.copy(alpha = 0.06f),
                border = BorderStroke(1.dp, Color(0x1FFFFFFF))
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(if (isLiked) "♥" else "♡",
                        color = Color(0xFFFF4DB8),
                        style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold)
                    Text(
                        likesCount.toString(),
                        color = Color.White,
                        style = MaterialTheme.typography.labelLarge,
                        fontWeight = FontWeight.SemiBold
                    )
                }
            }
            Surface(
                onClick = onOpen,
                modifier = Modifier.weight(1f),
                shape = RoundedCornerShape(12.dp),
                color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.48f),
                border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.24f))
            ) {
                Row(Modifier.fillMaxWidth().padding(vertical = 9.dp), horizontalArrangement = Arrangement.Center) {
                    Text("Комментарии", color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.labelLarge)
                }
            }
            Surface(
                onClick = onShare,
                modifier = Modifier.weight(1f),
                shape = RoundedCornerShape(12.dp),
                color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.48f),
                border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.24f))
            ) {
                Row(Modifier.fillMaxWidth().padding(vertical = 9.dp), horizontalArrangement = Arrangement.Center) {
                    Text("Поделиться", color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.labelLarge)
                }
            }
        }
    }
    selectedImage?.let { imageUrl ->
        AlertDialog(
            onDismissRequest = { selectedImage = null },
            confirmButton = { TextButton(onClick = { selectedImage = null }) { Text("Закрыть") } },
            text = {
                AsyncImage(
                    model = imageUrl,
                    contentDescription = "Оригинал изображения публикации",
                    modifier = Modifier.fillMaxWidth().height(420.dp),
                    contentScale = ContentScale.Fit
                )
            }
        )
    }
}
'''
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(component, encoding="utf-8")
source = screen.read_text(encoding="utf-8")
anchor = "                    YagodkaPanel(modifier = Modifier.fillMaxWidth().then(\n"
if source.count(anchor) == 1 and "YagodkaFeedPostCard(" not in source:
    replacement = r'''                    if (row.key.startsWith("feed_") && row.postOwnerId != null && row.postId != null) {
                        YagodkaFeedPostCard(
                            authorName = row.subtitle, authorAvatarUrl = row.authorAvatarUrl,
                            publishedAt = row.publishedAt, text = row.title, detail = row.detail,
                            imageUrls = row.imageUrls, likesCount = row.likesCount ?: 0, isLiked = row.isLiked,
                            onLike = {
                                if (row.key !in busyLikeKeys) {
                                    busyLikeKeys = busyLikeKeys + row.key
                                    scope.launch {
                                        try {
                                            val wasLiked = row.isLiked
                                            val params = mapOf("type" to "post", "owner_id" to row.postOwnerId.toString(),
                                                "item_id" to row.postId.toString())
                                            val result = if (wasLiked) service.deleteLike(params) else service.addLike(params)
                                            result.successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                                            rows = rows.map { current ->
                                                if (current.key == row.key) current.copy(isLiked = !wasLiked,
                                                    likesCount = (current.likesCount ?: 0) + if (wasLiked) -1 else 1)
                                                else current
                                            }
                                            error = null
                                        } catch (failure: Throwable) {
                                            error = failure.message ?: "Не удалось изменить реакцию VK."
                                        } finally { busyLikeKeys = busyLikeKeys - row.key }
                                    }
                                }
                            },
                            onOpen = { row.url?.let { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(it))) } },
                            onAuthorClick = {
                                val ownerId = row.postOwnerId ?: 0L
                                val profileUrl = if (ownerId < 0) "https://vk.com/club${-ownerId}" else "https://vk.com/id${ownerId}"
                                context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(profileUrl)))
                            },
                            onShare = {
                                val shareIntent = Intent(Intent.ACTION_SEND).apply {
                                    type = "text/plain"
                                    putExtra(Intent.EXTRA_TEXT, row.url ?: row.title)
                                }
                                context.startActivity(Intent.createChooser(shareIntent, "Поделиться публикацией"))
                            }
                        )
                    } else YagodkaPanel(modifier = Modifier.fillMaxWidth().then(
'''
    source = source.replace(anchor, replacement, 1)
elif "YagodkaFeedPostCard(" not in source:
    raise RuntimeError("Could not find unique live feed card insertion point.")
screen.write_text(source, encoding="utf-8")
print("YAGODKA live feed posts now render through the shared native card.")
