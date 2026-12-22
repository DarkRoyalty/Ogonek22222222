#!/usr/bin/env python3
"""Generate the reference-matched YAGODKA NEXT settings screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
path.parent.mkdir(parents=True, exist_ok=True)

source = r'''package dev.meloda.fast.settings.presentation

import android.content.Context
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.foundation.border
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.meloda.fast.settings.model.SettingsIntent
import dev.meloda.fast.datastore.SettingsKeys
import dev.meloda.fast.settings.model.SettingsScreenState
import dev.meloda.fast.settings.model.UiItem
import dev.meloda.fast.settings.presentation.item.ListItem
import dev.meloda.fast.settings.presentation.item.SwitchItem
import dev.meloda.fast.settings.presentation.item.TextFieldItem
import coil.compose.AsyncImage
import dev.meloda.fast.ui.R
import dev.meloda.fast.ui.theme.LocalUser
import dev.meloda.fast.ui.theme.LocalNavController

private object SettingsReferencePalette {
    val Background = Color(0xFF0E0810)
    val Card = Color(0x08FFFFFF)
    val Accent = Color(0xFFFF4DB8)
    val PrimaryText = Color(0xFFFFFFFF)
    val SecondaryText = Color(0xFFB8A8C2)
    val Divider = Color(0x0FFFFFFF)
}

private data class SettingsSection(
    val title: UiItem.Title?,
    val items: List<UiItem>
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(
    handleIntent: (SettingsIntent) -> Unit,
    screenState: SettingsScreenState = SettingsScreenState.EMPTY,
) {
    var settingsSearch by rememberSaveable { mutableStateOf("") }
    var searchExpanded by rememberSaveable { mutableStateOf(false) }
    val currentUser = LocalUser.current
    val navController = LocalNavController.current
    val accountName = currentUser?.fullName?.takeIf { it.isNotBlank() } ?: "Профиль VK"
    val accountPhoto = currentUser?.photo200

    val onSettingsItemClicked: (String) -> Unit = { key ->
        handleIntent(SettingsIntent.ItemClick(key))
    }
    val onSettingsItemLongClicked: (String) -> Unit = { key ->
        handleIntent(SettingsIntent.ItemLongClick(key))
    }
    val onSettingsItemValueChanged: (String, Any?) -> Unit = { key, newValue ->
        handleIntent(SettingsIntent.ItemValueChanged(key, newValue))
    }

    val sections = remember(screenState.settings) {
        groupSettings(screenState.settings)
    }
    val visibleSections = remember(sections, settingsSearch) {
        val query = settingsSearch.trim()
        sections.mapNotNull { section ->
            val sectionMatches = query.isNotEmpty() &&
                section.title?.title?.contains(query, ignoreCase = true) == true
            val matchingItems = section.items.filter { item ->
                settingsItemVisible(item) &&
                    (query.isEmpty() || sectionMatches || settingsItemMatches(item, query))
            }
            if (matchingItems.isEmpty()) null else section.copy(items = matchingItems)
        }
    }

    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = Color.Transparent,
        contentWindowInsets = androidx.compose.foundation.layout.WindowInsets.statusBars,
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = stringResource(id = R.string.title_settings),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.SemiBold,
                        color = SettingsReferencePalette.PrimaryText
                    )
                },
                navigationIcon = {
                    IconButton(onClick = { handleIntent(SettingsIntent.BackClick) }) {
                        Icon(
                            painter = painterResource(id = R.drawable.ic_arrow_back_round_24),
                            contentDescription = "Назад",
                            tint = SettingsReferencePalette.PrimaryText
                        )
                    }
                },
                actions = {
                    IconButton(onClick = { searchExpanded = !searchExpanded }) {
                        Text(
                            text = "⌕",
                            color = SettingsReferencePalette.PrimaryText,
                            fontSize = 29.sp,
                            lineHeight = 29.sp
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Color.Transparent,
                    titleContentColor = SettingsReferencePalette.PrimaryText,
                    navigationIconContentColor = SettingsReferencePalette.PrimaryText,
                    actionIconContentColor = SettingsReferencePalette.PrimaryText
                )
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding),
            contentPadding = PaddingValues(bottom = 16.dp)
        ) {
            item {
                SettingsAccountCard(
                    name = accountName,
                    photoUrl = accountPhoto
                )
                VoiceStudioSettingsCard(
                    onOpen = { navController?.navigate("yagodka_voice_studio") }
                )
            }

            if (searchExpanded) {
                item {
                    SettingsSearchField(
                        value = settingsSearch,
                        onValueChange = { settingsSearch = it }
                    )
                }
            }

            items(items = visibleSections) { section ->
                section.title?.takeIf { it.isVisible }?.let { title ->
                    Text(
                        text = title.title,
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(start = 20.dp, end = 16.dp, top = 20.dp, bottom = 10.dp),
                        color = SettingsReferencePalette.Accent,
                        fontSize = 16.sp,
                        fontWeight = FontWeight.SemiBold
                    )
                }
                SettingsSectionCard(
                    items = section.items,
                    onClick = onSettingsItemClicked,
                    onLongClick = onSettingsItemLongClicked,
                    onChanged = onSettingsItemValueChanged
                )
            }

            if (visibleSections.isEmpty()) {
                item {
                    Text(
                        text = "Ничего не найдено",
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 24.dp, vertical = 28.dp),
                        color = SettingsReferencePalette.SecondaryText,
                        style = MaterialTheme.typography.bodyLarge
                    )
                }
            }

            item {
                Spacer(modifier = Modifier.navigationBarsPadding())
            }
        }
    }
}


@Composable
private fun VoiceStudioSettingsCard(onOpen: () -> Unit) {
    val context = LocalContext.current
    val preferences = remember(context) {
        context.getSharedPreferences("yagodka_voice_settings", Context.MODE_PRIVATE)
    }
    var profile by rememberSaveable { mutableStateOf(preferences.getString("profile", "Original") ?: "Original") }
    var profileMenu by remember { mutableStateOf(false) }
    var bitrate by rememberSaveable { mutableIntStateOf(preferences.getInt("bitrate_kbps", 128)) }
    var bitrateMenu by remember { mutableStateOf(false) }
    var noise by rememberSaveable { mutableStateOf(preferences.getBoolean("noise_suppression", true)) }
    var echo by rememberSaveable { mutableStateOf(preferences.getBoolean("echo_cancellation", true)) }
    var autoGain by rememberSaveable { mutableStateOf(preferences.getBoolean("auto_gain", true)) }
    var speechFilter by rememberSaveable { mutableStateOf(preferences.getBoolean("speech_filter", false)) }
    var compressor by rememberSaveable { mutableStateOf(preferences.getBoolean("compression", false)) }
    var limiter by rememberSaveable { mutableStateOf(preferences.getBoolean("peak_limiter", true)) }

    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
        shape = RoundedCornerShape(20.dp),
        color = SettingsReferencePalette.Card,
        border = BorderStroke(1.dp, Color(0x29FF8CDC)),
        shadowElevation = 10.dp
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(modifier = Modifier.weight(1f)) {
                    Text("VOICE STUDIO", color = SettingsReferencePalette.Accent,
                        fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    Text("Обработка и качество голоса", color = SettingsReferencePalette.PrimaryText,
                        fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
                }
                Text("♫", color = SettingsReferencePalette.Accent, fontSize = 26.sp)
            }
            Spacer(Modifier.height(12.dp))
            Text("Профиль обработки", color = SettingsReferencePalette.SecondaryText, fontSize = 13.sp)
            Box {
                Surface(
                    onClick = { profileMenu = true },
                    shape = RoundedCornerShape(14.dp),
                    color = SettingsReferencePalette.Background,
                    border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.28f))
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 11.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(profile, color = SettingsReferencePalette.PrimaryText, modifier = Modifier.weight(1f))
                        Text("⌄", color = SettingsReferencePalette.Accent, fontSize = 20.sp)
                    }
                }
                DropdownMenu(expanded = profileMenu, onDismissRequest = { profileMenu = false }) {
                    listOf("Original", "Clean", "Studio").forEach { option ->
                        DropdownMenuItem(
                            text = { Text(option) },
                            onClick = {
                                profile = option
                                profileMenu = false
                                preferences.edit().putString("profile", option).apply()
                            }
                        )
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Text("Качество Opus", color = SettingsReferencePalette.SecondaryText, fontSize = 13.sp)
            Box {
                Surface(
                    onClick = { bitrateMenu = true },
                    shape = RoundedCornerShape(14.dp),
                    color = SettingsReferencePalette.Background,
                    border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.28f))
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 11.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("$bitrate кбит/с", color = SettingsReferencePalette.PrimaryText, modifier = Modifier.weight(1f))
                        Text("⌄", color = SettingsReferencePalette.Accent, fontSize = 20.sp)
                    }
                }
                DropdownMenu(expanded = bitrateMenu, onDismissRequest = { bitrateMenu = false }) {
                    listOf(64, 96, 128, 160).forEach { option ->
                        DropdownMenuItem(
                            text = { Text("$option кбит/с") },
                            onClick = {
                                bitrate = option
                                bitrateMenu = false
                                preferences.edit().putInt("bitrate_kbps", option).apply()
                            }
                        )
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            VoiceSettingSwitchRow("Шумоподавление", noise) {
                noise = it
                preferences.edit().putBoolean("noise_suppression", it).apply()
            }
            VoiceSettingSwitchRow("Эхоподавление", echo) {
                echo = it
                preferences.edit().putBoolean("echo_cancellation", it).apply()
            }
            VoiceSettingSwitchRow("Автоматическое усиление", autoGain) {
                autoGain = it
                preferences.edit().putBoolean("auto_gain", it).apply()
            }
            VoiceSettingSwitchRow("Фильтрация речи", speechFilter) {
                speechFilter = it
                preferences.edit().putBoolean("speech_filter", it).apply()
            }
            VoiceSettingSwitchRow("Компрессия", compressor) {
                compressor = it
                preferences.edit().putBoolean("compression", it).apply()
            }
            VoiceSettingSwitchRow("Ограничение пиков", limiter) {
                limiter = it
                preferences.edit().putBoolean("peak_limiter", it).apply()
            }
            Spacer(Modifier.height(8.dp))
            Surface(
                onClick = onOpen,
                shape = RoundedCornerShape(16.dp),
                color = SettingsReferencePalette.Accent.copy(alpha = 0.18f),
                border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.42f))
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 13.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text("Открыть Voice Studio", color = SettingsReferencePalette.PrimaryText,
                        fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                    Text("→", color = SettingsReferencePalette.Accent, fontSize = 20.sp)
                }
            }
        }
    }
}

@Composable
private fun VoiceSettingSwitchRow(
    title: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(title, color = SettingsReferencePalette.PrimaryText,
            fontSize = 14.sp, modifier = Modifier.weight(1f))
        Switch(checked = checked, onCheckedChange = onCheckedChange)
    }
}

@Composable
private fun SettingsAccountCard(name: String, photoUrl: String?) {
    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
        shape = RoundedCornerShape(20.dp),
        color = SettingsReferencePalette.Card,
        border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.22f)),
        shadowElevation = 6.dp
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 15.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(
                modifier = Modifier.size(60.dp).clip(CircleShape)
                    .border(1.5.dp, SettingsReferencePalette.Accent.copy(alpha = 0.30f), CircleShape)
                    .background(SettingsReferencePalette.Accent.copy(alpha = 0.18f)),
                contentAlignment = Alignment.Center
            ) {
                if (!photoUrl.isNullOrBlank()) {
                    AsyncImage(
                        model = photoUrl,
                        contentDescription = "Аватар аккаунта",
                        modifier = Modifier.fillMaxSize().clip(CircleShape),
                        contentScale = ContentScale.Crop
                    )
                } else {
                    Text(
                        text = name.split(Regex("\\s+")).take(2)
                            .mapNotNull { it.firstOrNull()?.uppercaseChar() }.joinToString("").ifBlank { "VK" },
                        color = SettingsReferencePalette.PrimaryText,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
            Column(
                modifier = Modifier.weight(1f).padding(start = 14.dp),
                verticalArrangement = Arrangement.spacedBy(3.dp)
            ) {
                Text(name, color = SettingsReferencePalette.PrimaryText,
                    fontSize = 16.sp, fontWeight = FontWeight.SemiBold,
                    maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text("Профиль VK", color = SettingsReferencePalette.SecondaryText, fontSize = 13.sp)
            }
            Icon(
                painter = painterResource(id = R.drawable.ic_arrow_forward_round_24),
                contentDescription = null,
                tint = SettingsReferencePalette.SecondaryText,
                modifier = Modifier.size(22.dp)
            )
        }
    }
}

@Composable
private fun SettingsSearchField(
    value: String,
    onValueChange: (String) -> Unit
) {
    Surface(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 10.dp),
        shape = RoundedCornerShape(28.dp),
        color = SettingsReferencePalette.Card,
        border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.22f)),
        shadowElevation = 6.dp
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 16.dp, vertical = 15.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "⌕",
                color = SettingsReferencePalette.SecondaryText,
                fontSize = 29.sp,
                lineHeight = 29.sp
            )
            Spacer(modifier = Modifier.width(14.dp))
            BasicTextField(
                value = value,
                onValueChange = onValueChange,
                modifier = Modifier.weight(1f),
                singleLine = true,
                textStyle = TextStyle(
                    color = SettingsReferencePalette.PrimaryText,
                    fontSize = 16.sp
                ),
                cursorBrush = SolidColor(SettingsReferencePalette.Accent),
                decorationBox = { innerTextField ->
                    Box(contentAlignment = Alignment.CenterStart) {
                        if (value.isBlank()) {
                            Text(
                                text = "Поиск настроек",
                                color = SettingsReferencePalette.SecondaryText,
                                fontSize = 16.sp
                            )
                        }
                        innerTextField()
                    }
                }
            )
        }
    }
}

@Composable
private fun SettingsSectionCard(
    items: List<UiItem>,
    onClick: (String) -> Unit,
    onLongClick: (String) -> Unit,
    onChanged: (String, Any?) -> Unit
) {
    Surface(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 5.dp),
        shape = RoundedCornerShape(20.dp),
        color = SettingsReferencePalette.Card,
        border = BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.22f)),
        shadowElevation = 6.dp
    ) {
        Column {
            items.forEachIndexed { index, item ->
                SettingsItemRow(
                    item = item,
                    onClick = onClick,
                    onLongClick = onLongClick,
                    onChanged = onChanged
                )
                if (index != items.lastIndex) {
                    HorizontalDivider(
                        modifier = Modifier.padding(start = 56.dp, end = 8.dp),
                        color = SettingsReferencePalette.Divider,
                        thickness = 1.dp
                    )
                }
            }
        }
    }
}

@Composable
private fun SettingsItemRow(
    item: UiItem,
    onClick: (String) -> Unit,
    onLongClick: (String) -> Unit,
    onChanged: (String, Any?) -> Unit
) {
    when (item) {
        is UiItem.Title -> Unit
        is UiItem.TitleText -> SettingsNavigationRow(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) }
        )
        is UiItem.Switch -> SwitchItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.TextField -> TextFieldItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.List<*> -> ListItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun SettingsNavigationRow(
    item: UiItem.TitleText,
    onClick: () -> Unit,
    onLongClick: () -> Unit
) {
    if (!item.isVisible) return

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .combinedClickable(
                enabled = item.isEnabled,
                onClick = onClick,
                onLongClick = onLongClick
            )
            .padding(horizontal = 18.dp, vertical = 13.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            painter = painterResource(id = settingsIconResource(item)),
            contentDescription = null,
            modifier = Modifier.size(23.dp),
            tint = SettingsReferencePalette.Accent
        )
        Spacer(modifier = Modifier.width(20.dp))
        Column(
            modifier = Modifier.weight(1f),
            verticalArrangement = Arrangement.spacedBy(3.dp)
        ) {
            item.title?.let { title ->
                Text(
                    text = title,
                    color = SettingsReferencePalette.PrimaryText,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.SemiBold
                )
            }
            item.text?.takeIf { it.isNotBlank() }?.let { description ->
                Text(
                    text = description,
                    color = SettingsReferencePalette.SecondaryText,
                    fontSize = 13.sp,
                    lineHeight = 18.sp
                )
            }
        }
        Spacer(modifier = Modifier.width(8.dp))
        Icon(
            painter = painterResource(id = R.drawable.ic_arrow_forward_round_24),
            contentDescription = null,
            modifier = Modifier.size(24.dp),
            tint = SettingsReferencePalette.SecondaryText
        )
    }
}

private fun settingsIconResource(item: UiItem.TitleText): Int {
    val value = "${item.key} ${item.title.orEmpty()} ${item.text.orEmpty()}".lowercase()
    return when {
        "музык" in value || "music" in value || "audio" in value ->
            R.drawable.ic_music_note_round_24
        "видео" in value || "video" in value || "клип" in value ->
            R.drawable.ic_video_fill_round_24
        "голос" in value || "круж" in value || "voice" in value || "mic" in value ->
            R.drawable.ic_mic_round_24
        "приват" in value || "privacy" in value || "секрет" in value ->
            R.drawable.ic_visibility_off_round_24
        "друз" in value || "профил" in value || "friend" in value || "profile" in value ->
            R.drawable.ic_person_round_24
        "уведом" in value || "push" in value || "notification" in value ->
            R.drawable.ic_perm_phone_msg_fill_round_24
        "хранилищ" in value || "загруз" in value || "storage" in value || "download" in value ->
            R.drawable.ic_archive_fill_round_24
        "сет" in value || "network" in value || "proxy" in value ->
            R.drawable.ic_language_round_24
        "производ" in value || "performance" in value || "fps" in value ->
            R.drawable.ic_insert_chart_fill_round_24
        "резерв" in value || "backup" in value ->
            R.drawable.ic_refresh_round_24
        "обнов" in value || "update" in value ->
            R.drawable.ic_restart_alt_round_24
        "сообществ" in value || "community" in value || "group" in value ->
            R.drawable.ic_group_round_24
        "рекоменд" in value || "recommend" in value ->
            R.drawable.ic_star_round_24
        "стикер" in value || "sticker" in value ->
            R.drawable.ic_sticker_fill_round_24
        "архив" in value || "archive" in value ->
            R.drawable.ic_archive_round_24
        "чат" in value || "сообщ" in value || "message" in value || "chat" in value ->
            R.drawable.ic_sms_round_24
        "лент" in value || "feed" in value || "новост" in value ->
            R.drawable.ic_image_fill_round_24
        "тем" in value || "цвет" in value || "theme" in value || "color" in value ->
            R.drawable.ic_widgets_fill_round_24
        "значок" in value || "застав" in value || "icon" in value || "splash" in value ->
            R.drawable.ic_fast_logo
        "faq" in value || "о моде" in value || "about" in value ->
            R.drawable.ic_info_round_24
        else -> R.drawable.ic_settings_round_24
    }
}

private fun groupSettings(items: List<UiItem>): List<SettingsSection> {
    val result = mutableListOf<SettingsSection>()
    var currentTitle: UiItem.Title? = null
    var currentItems = mutableListOf<UiItem>()

    items.forEach { item ->
        if (item is UiItem.Title) {
            if (currentTitle != null || currentItems.isNotEmpty()) {
                result += SettingsSection(currentTitle, currentItems.toList())
            }
            currentTitle = item
            currentItems = mutableListOf()
        } else {
            currentItems += item
        }
    }

    if (currentTitle != null || currentItems.isNotEmpty()) {
        result += SettingsSection(currentTitle, currentItems.toList())
    }
    return result
}

private fun settingsItemVisible(item: UiItem): Boolean {
    // The YAGODKA NEXT palette is fixed; hide legacy controls that would
    // switch away from the approved dark theme or replace brand colors.
    if (item.key in setOf(
        SettingsKeys.KEY_APPEARANCE_DARK_MODE,
        SettingsKeys.KEY_APPEARANCE_AMOLED_THEME,
        SettingsKeys.KEY_USE_DYNAMIC_COLORS
    )) return false

    return when (item) {
        is UiItem.Title -> item.isVisible
        is UiItem.TitleText -> item.isVisible
        is UiItem.Switch -> item.isVisible
        is UiItem.TextField -> item.isVisible
        is UiItem.List<*> -> item.isVisible
    }
}

private fun settingsItemMatches(item: UiItem, query: String): Boolean {
    val searchable = when (item) {
        is UiItem.Title -> listOf(item.title, item.key)
        is UiItem.TitleText -> listOfNotNull(item.title, item.text, item.key)
        is UiItem.Switch -> listOfNotNull(item.title, item.text, item.key)
        is UiItem.TextField -> listOfNotNull(item.title, item.text, item.key, item.fieldText)
        is UiItem.List<*> -> listOfNotNull(item.title, item.text, item.key) + item.titles
    }
    return searchable.any { it.contains(query, ignoreCase = true) }
}
'''
path.write_text(source, encoding="utf-8")

required = (
    "SettingsReferencePalette", "settingsSearch", "Поиск настроек", "SettingsAccountCard", "LocalUser",
    "SettingsNavigationRow", "SettingsSectionCard", "onSettingsItemClicked",
    "onSettingsItemValueChanged", "ic_music_note_round_24",
    "ic_arrow_forward_round_24", "Ничего не найдено"
)
missing = [token for token in required if token not in source]
if missing:
    raise RuntimeError("Reference settings contract missing: " + ", ".join(missing))
print("Reference-matched YAGODKA NEXT Neon UI SettingsScreen.kt generated.")
