#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative, old, new, label):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {source.count(old)}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

convo = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
patch(convo, '''                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
''', '''                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
                        color = MaterialTheme.colorScheme.onSurface,
''', "conversation title color")
patch(convo, '''                                    style = MaterialTheme.typography.bodyLarge,
                                    overflow = TextOverflow.Ellipsis
''', '''                                    style = MaterialTheme.typography.bodyLarge,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    overflow = TextOverflow.Ellipsis
''', "conversation preview color")
patch(convo, '''                            style = MaterialTheme.typography.bodySmall
''', '''                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
''', "conversation time color")

discovery = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
patch(discovery, '''                        val feedParams = mutableMapOf("count" to "30", "filters" to feedFilter)
''', '''                        val feedParams = mutableMapOf("count" to "30", "filters" to feedFilter, "extended" to "1")
''', "extended feed metadata")
patch(discovery, '''                        nextFeedCursor = data["next_from"] as? String
                        canLoadMore = !nextFeedCursor.isNullOrBlank()
                        (data["items"] as? List<*>).orEmpty().mapNotNull { raw ->
''', '''                        nextFeedCursor = data["next_from"] as? String
                        canLoadMore = !nextFeedCursor.isNullOrBlank()
                        val feedGroups = (data["groups"] as? List<*>).orEmpty().mapNotNull { raw ->
                            val group = raw as? Map<*, *> ?: return@mapNotNull null
                            val id = (group["id"] as? Number)?.toLong() ?: return@mapNotNull null
                            (-id) to ((group["name"] as? String).orEmpty())
                        }.toMap()
                        val feedProfiles = (data["profiles"] as? List<*>).orEmpty().mapNotNull { raw ->
                            val profile = raw as? Map<*, *> ?: return@mapNotNull null
                            val id = (profile["id"] as? Number)?.toLong() ?: return@mapNotNull null
                            id to listOfNotNull(profile["first_name"] as? String, profile["last_name"] as? String)
                                .joinToString(" ").ifBlank { "Пользователь VK" }
                        }.toMap()
                        (data["items"] as? List<*>).orEmpty().mapNotNull { raw ->
''', "feed source maps")
patch(discovery, '''                            val source = ((item["source_id"] ?: post["source_id"]) as? Number)?.toLong()
                            DiscoveryRow("feed_" + (post["id"] ?: post["post_id"] ?: post.hashCode()),
                                text.ifBlank { "Публикация VK" }.take(180),
                                source?.let { "Источник VK · $it" } ?: "Публикация VK",
''', '''                            val source = ((item["source_id"] ?: post["source_id"] ?: post["from_id"]) as? Number)?.toLong()
                            val sourceName = source?.let { id -> if (id < 0L) feedGroups[id] else feedProfiles[id] }
                            DiscoveryRow("feed_" + (post["id"] ?: post["post_id"] ?: post.hashCode()),
                                text.ifBlank { "Публикация VK" }.take(180),
                                when {
                                    !sourceName.isNullOrBlank() && source != null && source < 0L -> "Сообщество · $sourceName"
                                    !sourceName.isNullOrBlank() -> sourceName
                                    source != null && source < 0L -> "Сообщество VK · \${-source}"
                                    source != null -> "Пользователь VK · $source"
                                    else -> "Публикация VK"
                                },
''', "feed source display name")

profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile.write_text(r'''package dev.meloda.fast.profile.presentation

import android.content.Intent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import dev.meloda.fast.profile.model.ProfileScreenState
import dev.meloda.fast.ui.R
import dev.meloda.fast.ui.components.YagodkaPanel

@Composable
fun ProfileRoute(
    screenState: ProfileScreenState,
    onSettingsButtonClicked: () -> Unit,
    onPhotoClicked: (url: String) -> Unit,
) {
    ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked)
}

@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {}
) {
    val context = LocalContext.current
    val prefs = remember(context) { context.getSharedPreferences("yagodka_local_profile_v1", android.content.Context.MODE_PRIVATE) }
    var firstName by remember { mutableStateOf(prefs.getString("first_name", "").orEmpty()) }
    var lastName by remember { mutableStateOf(prefs.getString("last_name", "").orEmpty()) }
    var avatarUri by remember { mutableStateOf(prefs.getString("avatar_uri", null)) }
    var editing by remember { mutableStateOf(false) }
    val avatarPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            runCatching { context.contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION) }
            avatarUri = uri.toString()
            prefs.edit().putString("avatar_uri", avatarUri).apply()
        }
    }

    Scaffold(topBar = {
        TopAppBar(
            title = { Text("Профиль", color = MaterialTheme.colorScheme.onSurface, fontWeight = FontWeight.Bold) },
            actions = { TextButton(onClick = onSettingsButtonClicked) { Text("Настройки") } },
            colors = TopAppBarDefaults.topAppBarColors(containerColor = Color.Transparent)
        )
    }) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(
                start = padding.calculateLeftPadding(androidx.compose.ui.unit.LayoutDirection.Ltr),
                top = padding.calculateTopPadding(),
                end = padding.calculateRightPadding(androidx.compose.ui.unit.LayoutDirection.Ltr),
                bottom = padding.calculateBottomPadding()
            ).padding(horizontal = 18.dp, vertical = 12.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("YAGODKA NEXT  /  PERSONAL", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold)
                Text("ТВОЁ ПРОСТРАНСТВО", color = MaterialTheme.colorScheme.onSurface, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text("Личные данные приложения — отдельно от профиля VK", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
            }
            YagodkaPanel(modifier = Modifier.fillMaxWidth(), contentPadding = PaddingValues(horizontal = 20.dp, vertical = 22.dp)) {
                Column(modifier = Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    AsyncImage(
                        model = avatarUri ?: R.drawable.ic_account_circle_fill_round_24,
                        contentDescription = "Личный аватар YAGODKA NEXT",
                        modifier = Modifier.size(112.dp).clip(CircleShape).clickable { avatarPicker.launch(arrayOf("image/*")) },
                        contentScale = ContentScale.Crop,
                        placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)
                    )
                    Text(
                        text = listOf(firstName, lastName).filter { it.isNotBlank() }.joinToString(" ").ifBlank { "Твоё имя" },
                        color = MaterialTheme.colorScheme.onSurface,
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.Bold
                    )
                    Text("Локальный профиль YAGODKA NEXT", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
                    Button(onClick = { editing = true }) { Text("Изменить данные") }
                    OutlinedButton(onClick = { avatarPicker.launch(arrayOf("image/*")) }) { Text("Изменить аватар") }
                }
            }
            YagodkaPanel(modifier = Modifier.fillMaxWidth(), contentPadding = PaddingValues(16.dp)) {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("АВАТАР И ИМЯ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                    Text("Эти данные хранятся только в приложении и не синхронизируются с именем или фотографией аккаунта VK.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
                }
            }
            Spacer(Modifier.height(4.dp))
        }
    }

    if (editing) {
        AlertDialog(
            onDismissRequest = { editing = false },
            title = { Text("Изменить профиль") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    OutlinedTextField(value = firstName, onValueChange = { firstName = it }, label = { Text("Имя") }, singleLine = true)
                    OutlinedTextField(value = lastName, onValueChange = { lastName = it }, label = { Text("Фамилия") }, singleLine = true)
                    TextButton(onClick = { avatarPicker.launch(arrayOf("image/*")) }) { Text("Выбрать аватар") }
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    prefs.edit().putString("first_name", firstName.trim()).putString("last_name", lastName.trim()).apply()
                    firstName = firstName.trim()
                    lastName = lastName.trim()
                    editing = false
                }) { Text("Сохранить") }
            },
            dismissButton = { TextButton(onClick = { editing = false }) { Text("Отмена") } }
        )
    }
}
''', encoding="utf-8")

print("Official VK-inspired messages, feed source labels and independent local profile installed.")
