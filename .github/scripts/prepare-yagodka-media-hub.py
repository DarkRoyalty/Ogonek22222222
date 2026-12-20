#!/usr/bin/env python3
"""Add a dedicated VK-backed photo/video hub without fabricating unavailable catalogs."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

build_gradle = root / "app/build.gradle.kts"
build_source = build_gradle.read_text(encoding="utf-8")
if "implementation(libs.eithernet)" not in build_source:
    if build_source.count("dependencies {") != 1:
        raise RuntimeError("app/build.gradle.kts: dependencies block anchor not found uniquely")
    build_gradle.write_text(build_source.replace("dependencies {", "dependencies {\n    implementation(libs.eithernet)", 1), encoding="utf-8")

strings = root / "core/ui/src/main/res/values/strings.xml"
src = strings.read_text(encoding="utf-8")
if 'name="title_yagodka_media"' not in src:
    strings.write_text(src.replace("</resources>", '    <string name="title_yagodka_media">Медиа</string>\n</resources>', 1), encoding="utf-8")

icon_dir = root / "core/ui/src/main/res/drawable"
icon_dir.mkdir(parents=True, exist_ok=True)
(icon_dir / "ic_yagodka_media_24.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
<path android:fillColor="#FF000000" android:pathData="M4,4h7v7H4zM13,4h7v7h-7zM4,13h7v7H4zM13,13h7v7h-7z"/>
</vector>
''', encoding="utf-8")

patch(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "@Serializable\nobject YagodkaHome\n\n@Serializable\nobject YagodkaSystems\n\n@Serializable\nobject MainGraph",
    "@Serializable\nobject YagodkaHome\n\n@Serializable\nobject YagodkaMediaHub\n\n@Serializable\nobject YagodkaSystems\n\n@Serializable\nobject MainGraph"
)
patch(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    """        BottomNavigationItem(
            titleResId = R.string.title_yagodka_hub,
            selectedIconResId = R.drawable.ic_yagodka_hub_24,
            unselectedIconResId = R.drawable.ic_yagodka_hub_24,
            route = YagodkaSystems,
        ),
""",
    """        BottomNavigationItem(
            titleResId = R.string.title_yagodka_media,
            selectedIconResId = R.drawable.ic_yagodka_media_24,
            unselectedIconResId = R.drawable.ic_yagodka_media_24,
            route = YagodkaMediaHub,
        ),
        BottomNavigationItem(
            titleResId = R.string.title_yagodka_hub,
            selectedIconResId = R.drawable.ic_yagodka_hub_24,
            unselectedIconResId = R.drawable.ic_yagodka_hub_24,
            route = YagodkaSystems,
        ),
"""
)
main_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_screen_source = (root / main_screen).read_text(encoding="utf-8")
if "import dev.meloda.fast.navigation.YagodkaMediaHub" not in main_screen_source:
    patch(
        main_screen,
        "import dev.meloda.fast.navigation.YagodkaSystems\n",
        "import dev.meloda.fast.navigation.YagodkaMediaHub\nimport dev.meloda.fast.navigation.YagodkaSystems\n"
    )

patch(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                        composable<YagodkaSystems> {
                            YagodkaSystemsScreen()
                        }
""",
    """                        composable<YagodkaMediaHub> {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked)
                        }
                        composable<YagodkaSystems> {
                            YagodkaSystemsScreen()
                        }
"""
)

screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
screen.parent.mkdir(parents=True, exist_ok=True)
screen.write_text(r'''package dev.meloda.fast.presentation

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Tab
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ScrollableTabRow
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import com.slack.eithernet.successOrElse
import dev.meloda.fast.network.service.newsfeed.NewsfeedService
import dev.meloda.fast.ui.theme.LocalUser
import dev.meloda.fast.ui.components.YagodkaActionChip
import dev.meloda.fast.ui.components.YagodkaPanel
import org.koin.compose.koinInject
import kotlinx.coroutines.launch

private data class YagodkaMediaEntry(
    val key: String,
    val id: Long,
    val ownerId: Long,
    val title: String,
    val previewUrl: String?,
    val openUrl: String? = null
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun YagodkaMediaHubScreen(onPhotoClicked: (String) -> Unit) {
    val context = LocalContext.current
    val accountId = LocalUser.current?.id
    val service = koinInject<NewsfeedService>()
    var selectedTab by remember { mutableIntStateOf(0) }
    var refreshKey by remember { mutableIntStateOf(0) }
    var photos by remember { mutableStateOf<List<YagodkaMediaEntry>>(emptyList()) }
    var videos by remember { mutableStateOf<List<YagodkaMediaEntry>>(emptyList()) }
    var documents by remember { mutableStateOf<List<YagodkaMediaEntry>>(emptyList()) }
    var loading by remember { mutableStateOf(false) }
    var photoError by remember { mutableStateOf<String?>(null) }
    var videoError by remember { mutableStateOf<String?>(null) }
    var documentError by remember { mutableStateOf<String?>(null) }
    var photoOffset by remember { mutableIntStateOf(0) }
    var videoOffset by remember { mutableIntStateOf(0) }
    var documentOffset by remember { mutableIntStateOf(0) }
    var photoTotal by remember { mutableIntStateOf(0) }
    var videoTotal by remember { mutableIntStateOf(0) }
    var documentTotal by remember { mutableIntStateOf(0) }
    var photoLoadingMore by remember { mutableStateOf(false) }
    var videoLoadingMore by remember { mutableStateOf(false) }
    var documentLoadingMore by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(service, accountId, refreshKey) {
        if (accountId == null) {
            loading = false
            photoError = "Не удалось определить аккаунт VK."
            videoError = "Не удалось определить аккаунт VK."
            documentError = "Не удалось определить аккаунт VK."
            return@LaunchedEffect
        }
        loading = true
        photos = emptyList()
        videos = emptyList()
        documents = emptyList()
        photoOffset = 0
        videoOffset = 0
        documentOffset = 0
        photoTotal = 0
        videoTotal = 0
        documentTotal = 0
        photoError = null
        videoError = null
        documentError = null
        val photoResult = runCatching {
            val payload = service.getMyPhotos(
                mapOf("owner_id" to accountId.toString(), "count" to "60", "offset" to "0", "extended" to "1")
            ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            photoTotal = (payload["count"] as? Number)?.toInt() ?: 0
            parseMediaEntries(payload, accountId, false)
        }
        val videoResult = runCatching {
            val payload = service.getMyVideos(
                mapOf("owner_id" to accountId.toString(), "count" to "40", "offset" to "0")
            ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            videoTotal = (payload["count"] as? Number)?.toInt() ?: 0
            parseMediaEntries(payload, accountId, true)
        }
        val documentResult = runCatching {
            val payload = service.getMyDocuments(
                mapOf("owner_id" to accountId.toString(), "count" to "100", "offset" to "0")
            ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            documentTotal = (payload["count"] as? Number)?.toInt() ?: 0
            parseDocumentEntries(payload, accountId)
        }
        photos = photoResult.getOrDefault(emptyList()).distinctBy { it.key }
        videos = videoResult.getOrDefault(emptyList()).distinctBy { it.key }
        documents = documentResult.getOrDefault(emptyList()).distinctBy { it.key }
        photoOffset = photos.size
        videoOffset = videos.size
        documentOffset = documents.size
        photoError = photoResult.exceptionOrNull()?.message
        videoError = videoResult.exceptionOrNull()?.message
        documentError = documentResult.exceptionOrNull()?.message
        loading = false
    }

    fun loadMorePhotos() {
        if (accountId == null || photoLoadingMore || photoOffset >= photoTotal) return
        scope.launch {
            photoLoadingMore = true
            photoError = null
            runCatching {
                val page = service.getMyPhotos(mapOf("owner_id" to accountId.toString(), "count" to "60", "offset" to photoOffset.toString(), "extended" to "1"))
                    .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                photoTotal = (page["count"] as? Number)?.toInt() ?: photoTotal
                val next = parseMediaEntries(page, accountId, false)
                photos = (photos + next).distinctBy { it.key }
                photoOffset += (page["items"] as? List<*>)?.size ?: next.size
            }.onFailure { photoError = it.message ?: "Не удалось загрузить фотографии." }
            photoLoadingMore = false
        }
    }
    fun loadMoreVideos() {
        if (accountId == null || videoLoadingMore || videoOffset >= videoTotal) return
        scope.launch {
            videoLoadingMore = true
            videoError = null
            runCatching {
                val page = service.getMyVideos(mapOf("owner_id" to accountId.toString(), "count" to "40", "offset" to videoOffset.toString()))
                    .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                videoTotal = (page["count"] as? Number)?.toInt() ?: videoTotal
                val next = parseMediaEntries(page, accountId, true)
                videos = (videos + next).distinctBy { it.key }
                videoOffset += (page["items"] as? List<*>)?.size ?: next.size
            }.onFailure { videoError = it.message ?: "Не удалось загрузить видео." }
            videoLoadingMore = false
        }
    }
    fun loadMoreDocuments() {
        if (accountId == null || documentLoadingMore || documentOffset >= documentTotal) return
        scope.launch {
            documentLoadingMore = true
            documentError = null
            runCatching {
                val page = service.getMyDocuments(mapOf("owner_id" to accountId.toString(), "count" to "100", "offset" to documentOffset.toString()))
                    .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                documentTotal = (page["count"] as? Number)?.toInt() ?: documentTotal
                val next = parseDocumentEntries(page, accountId)
                documents = (documents + next).distinctBy { it.key }
                documentOffset += (page["items"] as? List<*>)?.size ?: next.size
            }.onFailure { documentError = it.message ?: "Не удалось загрузить документы." }
            documentLoadingMore = false
        }
    }

    Column(modifier = Modifier.fillMaxSize()) {
        YagodkaPanel(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 10.dp),
            contentPadding = PaddingValues(horizontal = 16.dp, vertical = 14.dp)
        ) {
            Column(
                modifier = Modifier.fillMaxWidth(),
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text("YAGODKA NEXT  /  MEDIA", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                Text("Твоя медиатека", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                Text("Фотографии, видео и инструменты творчества.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text("Фото · ${photos.size}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                        Text("Видео · ${videos.size}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.secondary)
                    }
                    androidx.compose.foundation.layout.Spacer(Modifier.weight(1f))
                    YagodkaActionChip(
                        text = "↻  Обновить",
                        onClick = { refreshKey++ }
                    )
                }
            }
        }
        ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp) {
            listOf("Фото", "Видео", "Музыка", "Документы").forEachIndexed { index, title ->
                Tab(selected = selectedTab == index, onClick = { selectedTab = index }, text = { Text(title) })
            }
        }
        when (selectedTab) {
            0, 1 -> {
                val entries = if (selectedTab == 0) photos else videos
                when {
                    loading -> androidx.compose.foundation.layout.Box(
                        modifier = Modifier.fillMaxWidth().weight(1f),
                        contentAlignment = Alignment.Center
                    ) {
                        CircularProgressIndicator()
                    }
                    entries.isEmpty() -> YagodkaPanel(
                        modifier = Modifier.fillMaxWidth().padding(16.dp),
                        contentPadding = PaddingValues(20.dp)
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text(
                                "ТВОИ МОМЕНТЫ",
                                color = MaterialTheme.colorScheme.primary,
                                style = MaterialTheme.typography.labelSmall,
                                fontWeight = FontWeight.Bold
                            )
                            Text(
                                if (selectedTab == 0) "Фотографии пока не найдены" else "Видео пока не найдены",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.SemiBold
                            )
                            Text(
                                (if (selectedTab == 0) photoError else videoError)
                                    ?: "Когда VK вернёт элементы, они появятся здесь.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                    entries.isNotEmpty() -> LazyColumn(
                        contentPadding = PaddingValues(14.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        items(entries, key = { it.key }) { entry ->
                            YagodkaPanel(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        if (selectedTab == 0) {
                                            entry.previewUrl?.let(onPhotoClicked)
                                        } else {
                                            context.startActivity(
                                                Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/video" + entry.ownerId + "_" + entry.id))
                                            )
                                        }
                                    },
                                contentPadding = PaddingValues(10.dp)
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(12.dp)
                                ) {
                                    if (!entry.previewUrl.isNullOrBlank()) {
                                        AsyncImage(
                                            model = entry.previewUrl,
                                            contentDescription = entry.title,
                                            modifier = Modifier.size(width = 112.dp, height = 84.dp),
                                            contentScale = ContentScale.Crop
                                        )
                                    }
                                    Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                                        Text(if (selectedTab == 0) "ФОТОГРАФИЯ" else "ВИДЕО", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)
                                        Text(entry.title, style = MaterialTheme.typography.titleSmall, maxLines = 2)
                                        Text(if (selectedTab == 0) "Открыть просмотр" else "Открыть видео VK", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
                                    }
                                }
                            }
                        }
                        val canLoadMore = if (selectedTab == 0) photoOffset < photoTotal else videoOffset < videoTotal
                        val isLoadingMore = if (selectedTab == 0) photoLoadingMore else videoLoadingMore
                        if (canLoadMore || isLoadingMore) {
                            item {
                                OutlinedButton(
                                    onClick = { if (selectedTab == 0) loadMorePhotos() else loadMoreVideos() },
                                    enabled = !isLoadingMore,
                                    modifier = Modifier.fillMaxWidth()
                                ) {
                                    if (isLoadingMore) CircularProgressIndicator(Modifier.size(18.dp), strokeWidth = 2.dp)
                                    else Text("Загрузить ещё")
                                }
                            }
                        }
                        val pageError = if (selectedTab == 0) photoError else videoError
                        if (!pageError.isNullOrBlank()) item {
                            Text(pageError.orEmpty(), color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(8.dp))
                        }
                    }
                }
            }
            2 -> MediaUnavailable("Музыка", "Общий каталог аудиозаписей пока не подключён. Доступные аудиовложения можно открывать в материалах конкретной беседы.")
            3 -> {
                when {
                    loading -> androidx.compose.foundation.layout.Box(Modifier.fillMaxWidth().weight(1f), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
                    documents.isEmpty() -> YagodkaPanel(modifier = Modifier.fillMaxWidth().padding(16.dp), contentPadding = PaddingValues(20.dp)) {
                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text("ТВОИ ФАЙЛЫ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                            Text("Документы пока не найдены", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                            Text(documentError ?: "Когда VK вернёт документы, они появятся здесь.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                    documents.isNotEmpty() -> Column(
                        modifier = Modifier.fillMaxWidth().weight(1f),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        LazyColumn(
                            modifier = Modifier.weight(1f),
                            contentPadding = PaddingValues(14.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            items(documents, key = { it.key }) { entry ->
                                YagodkaPanel(modifier = Modifier.fillMaxWidth().clickable {
                                    entry.openUrl?.let { url -> context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
                                }, contentPadding = PaddingValues(14.dp)) {
                                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                                        Text("▤", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.headlineMedium)
                                        Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                            Text(entry.title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold, maxLines = 2)
                                            Text("Документ VK · открыть файл", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
                                        }
                                    }
                                }
                            }
                        }
                        if (documentOffset < documentTotal || documentLoadingMore) {
                            OutlinedButton(
                                onClick = { loadMoreDocuments() },
                                enabled = !documentLoadingMore,
                                modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp)
                            ) {
                                if (documentLoadingMore) CircularProgressIndicator(Modifier.size(18.dp), strokeWidth = 2.dp)
                                else Text("Загрузить ещё")
                            }
                        }
                        if (!documentError.isNullOrBlank()) {
                            Text(documentError.orEmpty(), color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(horizontal = 14.dp))
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun MediaUnavailable(title: String, description: String) {
    YagodkaPanel(
        modifier = Modifier.fillMaxWidth().padding(16.dp),
        contentPadding = PaddingValues(20.dp)
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(
                "YAGODKA NEXT  /  FILES",
                color = MaterialTheme.colorScheme.primary,
                style = MaterialTheme.typography.labelSmall,
                fontWeight = FontWeight.Bold
            )
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            Text(description, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

private fun parseMediaEntries(
    payload: Map<String, Any?>,
    accountId: Long,
    isVideo: Boolean
): List<YagodkaMediaEntry> {
    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { item ->
            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val ownerId = (item["owner_id"] as? Number)?.toLong() ?: accountId
            val preview = if (isVideo) {
                item["photo_800"] as? String ?: item["photo_640"] as? String ?: item["photo_320"] as? String
            } else {
                (item["sizes"] as? List<*>)
                    .orEmpty()
                    .mapNotNull { it as? Map<*, *> }
                    .lastOrNull()
                    ?.get("url") as? String
            }
            YagodkaMediaEntry(
                key = (if (isVideo) "video_" else "photo_") + ownerId + "_" + id,
                id = id,
                ownerId = ownerId,
                title = if (isVideo) (item["title"] as? String ?: "Видео VK") else "Фотография",
                previewUrl = preview
            )
        }
}

 
private fun parseDocumentEntries(payload: Map<String, Any?>, accountId: Long): List<YagodkaMediaEntry> {
    return (payload["items"] as? List<*>).orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { item ->
            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val ownerId = (item["owner_id"] as? Number)?.toLong() ?: accountId
            val url = item["url"] as? String ?: return@mapNotNull null
            YagodkaMediaEntry(
                key = "doc_" + ownerId + "_" + id,
                id = id,
                ownerId = ownerId,
                title = item["title"] as? String ?: "Документ VK",
                previewUrl = null,
                openUrl = url
            )
        }
}
''', encoding="utf-8")
print("Yagodka NEXT dedicated VK Media Hub installed.")
