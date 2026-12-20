#!/usr/bin/env python3
"""Install the YAGODKA NEXT VK discovery hub."""
from pathlib import Path
import re
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def replace_once(relative, old, new):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise RuntimeError(f"{relative}: integration anchor missing or ambiguous")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

def write(relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

service = r'''package dev.meloda.fast.network.service.yagodka
import dev.meloda.fast.common.AppConstants
import dev.meloda.fast.network.ApiResponse
import dev.meloda.fast.network.RestApiError
import com.slack.eithernet.ApiResult
import retrofit2.http.FieldMap
import retrofit2.http.FormUrlEncoded
import retrofit2.http.POST

interface YagodkaDiscoveryService {
    @FormUrlEncoded
    @POST("API_URL/newsfeed.get")
    suspend fun getFeed(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/stories.get")
    suspend fun getStories(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/groups.get")
    suspend fun getCommunities(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/groups.getById")
    suspend fun getCommunityById(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<List<Map<String, Any?>>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/groups.join")
    suspend fun joinCommunity(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/groups.leave")
    suspend fun leaveCommunity(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/groups.search")
    suspend fun searchCommunities(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/users.search")
    suspend fun searchPeople(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/newsfeed.search")
    suspend fun searchPosts(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/messages.search")
    suspend fun searchMessages(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/photos.search")
    suspend fun searchPhotos(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/video.search")
    suspend fun searchVideos(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/likes.add")
    suspend fun addLike(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/likes.delete")
    suspend fun deleteLike(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/notifications.get")
    suspend fun getNotifications(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/friends.getSuggestions")
    suspend fun getFriendSuggestions(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
    @FormUrlEncoded
    @POST("API_URL/friends.add")
    suspend fun addFriend(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Int>, RestApiError>
}
'''.replace("API_URL", chr(36) + "{AppConstants.URL_API}")

write("core/network/src/main/kotlin/dev/meloda/fast/network/service/yagodka/YagodkaDiscoveryService.kt", service)
network = root / "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
source = network.read_text(encoding="utf-8")
if "YagodkaDiscoveryService" not in source:
    a = "import dev.meloda.fast.network.service.videos.VideosService\n"
    if source.count(a) != 1: raise RuntimeError("NetworkModule import anchor missing")
    source = source.replace(a, a + "import dev.meloda.fast.network.service.yagodka.YagodkaDiscoveryService\n", 1)
    a = "    single { service(FriendsService::class.java) }\n"
    if source.count(a) != 1: raise RuntimeError("NetworkModule registration anchor missing")
    source = source.replace(a, a + "    single { service(YagodkaDiscoveryService::class.java) }\n", 1)
    network.write_text(source, encoding="utf-8")

strings = root / "core/ui/src/main/res/values/strings.xml"
source = strings.read_text(encoding="utf-8")
if 'name="title_yagodka_discovery"' not in source:
    strings.write_text(source.replace("</resources>", '    <string name="title_yagodka_discovery">Обзор</string>\n</resources>', 1), encoding="utf-8")
icons = root / "core/ui/src/main/res/drawable"
icons.mkdir(parents=True, exist_ok=True)
(icons / "ic_yagodka_discovery_24.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
<path android:fillColor="#FF000000" android:pathData="M4,4h16v16H4zM7,7h4v4H7zM13,7h4v1h-4zM13,9h4v1h-4zM7,13h10v1H7zM7,16h10v1H7z"/>
</vector>
''', encoding="utf-8")

replace_once("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "@Serializable\nobject MainGraph\n\n@Serializable\nobject Main",
    "@Serializable\nobject MainGraph\n\n@Serializable\nobject YagodkaDiscoveryHub\n\n@Serializable\nobject Main")
replace_once("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
'''            route = Profile,
        ),
''',
'''            route = Profile,
        ),
        BottomNavigationItem(
            titleResId = R.string.title_yagodka_discovery,
            selectedIconResId = R.drawable.ic_yagodka_discovery_24,
            unselectedIconResId = R.drawable.ic_yagodka_discovery_24,
            route = YagodkaDiscoveryHub,
        ),
''')
# MainScreen.kt is generated by prepare-yagodka-navigation-drawer.py.
# The drawer installer registers YagodkaDiscoveryHub; this script only owns
# the destination model and its screen implementation.

screen = r'''package dev.meloda.fast.presentation

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.ui.Alignment
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.ui.layout.ContentScale
import coil.compose.AsyncImage
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Tab
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ScrollableTabRow
import androidx.compose.material3.TextButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.slack.eithernet.successOrElse
import dev.meloda.fast.network.service.yagodka.YagodkaDiscoveryService
import dev.meloda.fast.data.api.yagodka.YagodkaFeedRepository
import dev.meloda.fast.database.yagodka.YagodkaFeedPostCacheEntity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.koin.compose.koinInject

private fun discoveryAttachmentPhotos(post: Map<*, *>): List<String> {
    val attachments = post["attachments"] as? List<*> ?: return emptyList()
    return attachments.mapNotNull { raw ->
        val attachment = raw as? Map<*, *> ?: return@mapNotNull null
        when {
            attachment["photo"] is Map<*, *> -> {
                val photo = attachment["photo"] as Map<*, *>
                discoverySizesUrl(photo["sizes"])
            }
            attachment["video"] is Map<*, *> -> {
                val video = attachment["video"] as Map<*, *>
                discoveryVideoImageUrl(video["image"])
            }
            else -> null
        }
    }.distinct().take(8)
}

private fun discoveryAttachmentSummary(post: Map<*, *>): List<String> {
    val attachments = post["attachments"] as? List<*> ?: return emptyList()
    return attachments.mapNotNull { raw ->
        val attachment = raw as? Map<*, *> ?: return@mapNotNull null
        when {
            attachment["video"] is Map<*, *> -> {
                val video = attachment["video"] as Map<*, *>
                "Видео: " + ((video["title"] as? String)?.takeIf { it.isNotBlank() } ?: "открыть публикацию")
            }
            attachment["audio"] is Map<*, *> -> {
                val audio = attachment["audio"] as Map<*, *>
                "Аудио: " + listOfNotNull(audio["artist"] as? String, audio["title"] as? String).joinToString(" — ").ifBlank { "вложение" }
            }
            attachment["doc"] is Map<*, *> -> {
                val doc = attachment["doc"] as Map<*, *>
                "Документ: " + ((doc["title"] as? String)?.takeIf { it.isNotBlank() } ?: "вложение")
            }
            attachment["link"] is Map<*, *> -> {
                val link = attachment["link"] as Map<*, *>
                "Ссылка: " + ((link["title"] as? String)?.takeIf { it.isNotBlank() } ?: (link["url"] as? String).orEmpty())
            }
            attachment["poll"] is Map<*, *> -> "Опрос VK"
            attachment["market"] is Map<*, *> -> "Товар сообщества"
            attachment["photo"] is Map<*, *> -> "Фотография"
            else -> null
        }
    }.distinct()
}

private fun discoveryPhotoUrl(post: Map<*, *>): String? {
    val attachments = post["attachments"] as? List<*> ?: return null
    return attachments.firstNotNullOfOrNull { raw ->
        val attachment = raw as? Map<*, *> ?: return@firstNotNullOfOrNull null
        val photo = attachment["photo"] as? Map<*, *> ?: return@firstNotNullOfOrNull null
        discoverySizesUrl(photo["sizes"])
    }
}

private fun discoverySizesUrl(rawSizes: Any?): String? {
    val sizes = rawSizes as? List<*> ?: return null
    return sizes.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }.lastOrNull()
}

private fun discoveryVideoImageUrl(rawImages: Any?): String? {
    val images = rawImages as? List<*> ?: return null
    return images.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }.lastOrNull()
}

private data class DiscoveryRow(
    val key: String,
    val title: String,
    val subtitle: String,
    val detail: String = "",
    val url: String? = null,
    val imageUrl: String? = null,
    val imageUrls: List<String> = emptyList(),
    val attachmentLabels: List<String> = emptyList(),
    val authorAvatarUrl: String? = null,
    val publishedAt: String = "",
    val postOwnerId: Long? = null,
    val postId: Long? = null,
    val isLiked: Boolean = false,
    val likesCount: Int? = null,
    val communityId: Long? = null,
    val isMember: Boolean = false,
    val isAdmin: Boolean = false
)

@Composable
private fun YagodkaStoryStrip(
    stories: List<DiscoveryRow>,
    onStoryClick: (String) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Истории", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        LazyRow(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            items(stories, key = { it.key }) { story ->
                Column(
                    modifier = Modifier.width(72.dp).clickable { story.url?.let(onStoryClick) },
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(5.dp)
                ) {
                    androidx.compose.foundation.layout.Box(
                        modifier = Modifier.size(66.dp).clip(CircleShape)
                            .background(MaterialTheme.colorScheme.primary.copy(alpha = 0.16f))
                            .padding(3.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        if (!story.imageUrl.isNullOrBlank()) {
                            AsyncImage(
                                model = story.imageUrl,
                                contentDescription = story.title,
                                modifier = Modifier.fillMaxSize().clip(CircleShape),
                                contentScale = ContentScale.Crop
                            )
                        } else {
                            Text(story.title.take(1).uppercase(), color = MaterialTheme.colorScheme.primary,
                                style = MaterialTheme.typography.titleMedium)
                        }
                    }
                    Text(story.title, style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurface, maxLines = 1)
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun YagodkaDiscoveryScreen() {
    val context = LocalContext.current
    val service = koinInject<YagodkaDiscoveryService>()
    val feedRepository = koinInject<YagodkaFeedRepository>()
    val scope = rememberCoroutineScope()
    var tab by remember { mutableIntStateOf(0) }
    var feedFilter by remember { mutableStateOf("post,photo,video") }
    var communityFilter by remember { mutableStateOf("all") }
    var query by remember { mutableStateOf("") }
    var rows by remember { mutableStateOf<List<DiscoveryRow>>(emptyList()) }
    var storyRows by remember { mutableStateOf<List<DiscoveryRow>>(emptyList()) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var busyLikeKeys by remember { mutableStateOf<Set<String>>(emptySet()) }
    var busyCommunityIds by remember { mutableStateOf<Set<Long>>(emptySet()) }
    var selectedCommunityId by remember { mutableStateOf<Long?>(null) }
    var communityDetails by remember { mutableStateOf<Map<String, Any?>?>(null) }
    var communityDetailsLoading by remember { mutableStateOf(false) }
    var communityDetailsError by remember { mutableStateOf<String?>(null) }
    var loaded by remember { mutableStateOf(false) }
    var loadingMore by remember { mutableStateOf(false) }
    var isShowingCachedFeed by remember { mutableStateOf(false) }
    var nextFeedCursor by remember { mutableStateOf<String?>(null) }
    var communitiesOffset by remember { mutableIntStateOf(0) }
    var canLoadMore by remember { mutableStateOf(false) }
    var requestId by remember { mutableIntStateOf(0) }

    fun load(target: Int = tab, term: String = query, append: Boolean = false) {
        val currentRequest = ++requestId
        scope.launch {
            if (append) loadingMore = true else loading = true
            error = null
            if (!append) canLoadMore = false
            try {
                if (target == 0 && !append && rows.isEmpty()) {
                    val cached = runCatching { withContext(Dispatchers.IO) { feedRepository.getCachedSnapshot(feedFilter) } }.getOrDefault(emptyList())
                    if (cached.isNotEmpty() && currentRequest == requestId) {
                        rows = cached.map { item ->
                            val imageArray = runCatching { JSONArray(item.imageUrlsJson) }.getOrNull()
                            val images = if (imageArray == null) emptyList() else
                                (0 until imageArray.length()).mapNotNull { index -> imageArray.optString(index).takeIf(String::isNotBlank) }
                            DiscoveryRow(
                                key = item.cacheKey, title = item.text, subtitle = item.authorName,
                                detail = item.detail,
                                url = if (item.ownerId != null && item.postId != null) "https://vk.com/wall${item.ownerId}_${item.postId}" else null,
                                imageUrls = images, authorAvatarUrl = item.authorAvatarUrl,
                                publishedAt = item.publishedAt, postOwnerId = item.ownerId,
                                postId = item.postId, isLiked = item.isLiked, likesCount = item.likesCount
                            )
                        }
                        loaded = true
                        isShowingCachedFeed = true
                    }
                }
                val pageRows = when (target) {
                    0 -> {
                        val data = feedRepository.fetchFeed(feedFilter, if (append) nextFeedCursor else null)
                        nextFeedCursor = data["next_from"] as? String
                        canLoadMore = !nextFeedCursor.isNullOrBlank()
                        val storiesData = runCatching {
                            service.getStories(mapOf("extended" to "1", "count" to "50"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.getOrNull()
                        val peopleById = (data["profiles"] as? List<*>).orEmpty()
                            .mapNotNull { it as? Map<*, *> }
                            .mapNotNull { profile ->
                                val id = (profile["id"] as? Number)?.toLong() ?: return@mapNotNull null
                                val name = listOf(profile["first_name"], profile["last_name"])
                                    .filterIsInstance<String>().filter { it.isNotBlank() }.joinToString(" ")
                                id to (name to (profile["photo_100"] as? String))
                            }.toMap()
                        val groupsById = (data["groups"] as? List<*>).orEmpty()
                            .mapNotNull { it as? Map<*, *> }
                            .mapNotNull { group ->
                                val id = (group["id"] as? Number)?.toLong() ?: return@mapNotNull null
                                id to ((group["name"] as? String).orEmpty() to (group["photo_100"] as? String))
                            }.toMap()
                        val storyPeople = (storiesData?.get("profiles") as? List<*>).orEmpty()
                            .mapNotNull { it as? Map<*, *> }
                            .associateBy { (it["id"] as? Number)?.toLong() ?: 0L }
                        val storyGroups = (storiesData?.get("groups") as? List<*>).orEmpty()
                            .mapNotNull { it as? Map<*, *> }
                            .associateBy { (it["id"] as? Number)?.toLong() ?: 0L }
                        storyRows = (storiesData?.get("items") as? List<*>).orEmpty().mapNotNull { rawStory ->
                            val story = rawStory as? Map<*, *> ?: return@mapNotNull null
                            val ownerId = (story["owner_id"] as? Number)?.toLong() ?: return@mapNotNull null
                            val storyId = (story["id"] as? Number)?.toLong() ?: return@mapNotNull null
                            val owner = if (ownerId < 0L) storyGroups[-ownerId] else storyPeople[ownerId]
                            val name = if (ownerId < 0L) (owner?.get("name") as? String) else {
                                listOf(owner?.get("first_name"), owner?.get("last_name"))
                                    .filterIsInstance<String>().filter { it.isNotBlank() }.joinToString(" ")
                            }
                            val avatar = owner?.get("photo_100") as? String
                            DiscoveryRow(
                                key = "story_" + ownerId + "_" + storyId,
                                title = name?.takeIf { it.isNotBlank() } ?: "История VK",
                                subtitle = "История",
                                url = "https://vk.com/story" + ownerId + "_" + storyId,
                                imageUrl = avatar
                            )
                        }
                        (data["items"] as? List<*>).orEmpty().mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val post = item["post"] as? Map<*, *> ?: item
                            val text = (post["text"] as? String).orEmpty()
                            val source = ((item["source_id"] ?: post["source_id"]) as? Number)?.toLong()
                            val author = source?.let { owner ->
                                if (owner < 0) groupsById[-owner] else peopleById[owner]
                            }
                            val authorName = author?.first?.takeIf { it.isNotBlank() }
                                ?: if ((source ?: 0L) < 0L) "Сообщество VK" else "Публикация VK"
                            val authorAvatar = author?.second
                            val publishedAt = ((post["date"] as? Number)?.toLong())?.let { timestamp ->
                                java.text.SimpleDateFormat("d MMM · HH:mm", java.util.Locale.getDefault())
                                    .format(java.util.Date(timestamp * 1000L))
                            }.orEmpty()
                            DiscoveryRow("feed_" + (post["id"] ?: post["post_id"] ?: post.hashCode()),
                                text.ifBlank { "Публикация VK" },
                                authorName,
                                buildString {
                                    val likes = (post["likes"] as? Map<*, *>)?.get("count") as? Number
                                    val comments = (post["comments"] as? Map<*, *>)?.get("count") as? Number
                                    val reposts = (post["reposts"] as? Map<*, *>)?.get("count") as? Number
                                    if (likes != null) append("♡ ").append(likes.toInt()).append("   ")
                                    if (comments != null) append("Комментарии: ").append(comments.toInt()).append("   ")
                                    if (reposts != null) append("Репосты: ").append(reposts.toInt())
                                },
                                source?.let { "https://vk.com/wall" + it + "_" + (post["post_id"] ?: post["id"] ?: "") },
                                discoveryPhotoUrl(post),
                                imageUrls = discoveryAttachmentPhotos(post),
                                attachmentLabels = discoveryAttachmentSummary(post),
                                authorAvatarUrl = authorAvatar,
                                publishedAt = publishedAt,
                                postOwnerId = source,
                                postId = ((post["post_id"] ?: post["id"]) as? Number)?.toLong(),
                                isLiked = ((post["likes"] as? Map<*, *>)?.get("user_likes") as? Number)?.toInt() == 1,
                                likesCount = ((post["likes"] as? Map<*, *>)?.get("count") as? Number)?.toInt())
                        }
                    }
                    1 -> {
                        val offset = if (append) communitiesOffset else 0
                        val data = service.getCommunities(mapOf(
                            "extended" to "1", "count" to "50", "offset" to offset.toString(),
                            "fields" to "photo_100,activity"
                        )).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        val communityItems = (data["items"] as? List<*>).orEmpty()
                        communitiesOffset = offset + communityItems.size
                        canLoadMore = communityItems.size == 50
                        communityItems.mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
                            DiscoveryRow("group_$id", (item["name"] as? String).orEmpty().ifBlank { "Сообщество VK" },
                                (item["activity"] as? String).orEmpty().ifBlank { "Сообщество VK" },
                                (item["members_count"] as? Number)?.let { "Участников: " + it.toInt() }.orEmpty(),
                                "https://vk.com/club$id",
                                item["photo_100"] as? String,
                                communityId = id,
                                isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                                isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1))
                        }
                    }
                    2 -> {
                        val data = service.getNotifications(mapOf("count" to "30"))
                            .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        (data["items"] as? List<*>).orEmpty().mapIndexedNotNull { index, raw ->
                            val item = raw as? Map<*, *> ?: return@mapIndexedNotNull null
                            DiscoveryRow("notification_" + (item["date"] ?: index),
                                (item["title"] as? String) ?: (item["type"] as? String) ?: "Уведомление VK",
                                (item["text"] as? String).orEmpty().ifBlank { "Событие аккаунта VK" })
                        }
                    }
                    else -> {
                        val q = term.trim()
                        require(q.length >= 2) { "Введите минимум два символа для поиска." }
                        val failedSources = mutableListOf<String>()
                        val peopleResponse = runCatching {
                            service.searchPeople(mapOf("q" to q, "count" to "20", "fields" to "photo_100,online"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.onFailure { failedSources += "люди" }.getOrNull()
                        val people = (peopleResponse?.get("items") as? List<*>).orEmpty().mapNotNull { it as? Map<*, *> }
                        val groups = runCatching {
                            service.searchCommunities(mapOf("q" to q, "count" to "20", "type" to "group"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.onFailure { failedSources += "сообщества" }.getOrNull()
                        val posts = runCatching {
                            service.searchPosts(mapOf("q" to q, "count" to "20"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.onFailure { failedSources += "публикации" }.getOrNull()
                        val peopleRows = people.mapNotNull { item ->
                            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
                            val name = listOfNotNull(item["first_name"] as? String, item["last_name"] as? String).joinToString(" ")
                            DiscoveryRow(
                                key = "person_$id",
                                title = name.ifBlank { "Пользователь VK" },
                                subtitle = "Человек · VK",
                                detail = if ((item["online"] as? Number)?.toInt() == 1) "Сейчас онлайн" else "",
                                url = "https://vk.com/id$id",
                                imageUrl = item["photo_100"] as? String
                            )
                        }
                        val groupRows = (groups?.get("items") as? List<*>).orEmpty().mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
                            DiscoveryRow(
                                key = "search_group_$id",
                                title = (item["name"] as? String).orEmpty().ifBlank { "Сообщество VK" },
                                subtitle = "Сообщество · VK",
                                detail = (item["activity"] as? String).orEmpty(),
                                url = "https://vk.com/club$id",
                                imageUrl = item["photo_100"] as? String,
                                communityId = id,
                                isMember = ((item["is_member"] as? Number)?.toInt() == 1)
                            )
                        }
                        val postRows = (posts?.get("items") as? List<*>).orEmpty().mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val ownerId = (item["owner_id"] as? Number)?.toLong()
                            val postId = item["id"] ?: item["post_id"]
                            DiscoveryRow(
                                key = "post_" + (postId ?: item.hashCode()),
                                title = (item["text"] as? String).orEmpty().ifBlank { "Публикация VK" }.take(180),
                                subtitle = "Публикация · VK",
                                detail = (item["date"] as? Number)?.toLong()?.let { "Дата публикации · $it" }.orEmpty(),
                                url = if (ownerId != null && postId != null) "https://vk.com/wall" + ownerId + "_" + postId else null,
                                postOwnerId = ownerId,
                                postId = (postId as? Number)?.toLong(),
                                isLiked = ((item["likes"] as? Map<*, *>)?.get("user_likes") as? Number)?.toInt() == 1,
                                likesCount = ((item["likes"] as? Map<*, *>)?.get("count") as? Number)?.toInt()
                            )
                        }
                        val messageResponse = runCatching {
                            service.searchMessages(mapOf("q" to q, "count" to "20", "preview_length" to "120", "extended" to "1"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.onFailure { failedSources += "сообщения" }.getOrNull()
                        val photoResponse = runCatching {
                            service.searchPhotos(mapOf("q" to q, "count" to "20", "sort" to "0"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.onFailure { failedSources += "фотографии" }.getOrNull()
                        val videoResponse = runCatching {
                            service.searchVideos(mapOf("q" to q, "count" to "20", "sort" to "2", "adult" to "0", "extended" to "1"))
                                .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                        }.onFailure { failedSources += "видео" }.getOrNull()
                        val messageRows = (messageResponse?.get("items") as? List<*>).orEmpty().mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val peerId = (item["peer_id"] as? Number)?.toLong()
                            val messageId = item["id"] ?: item["conversation_message_id"] ?: item.hashCode()
                            DiscoveryRow(
                                key = "message_$messageId",
                                title = (item["text"] as? String).orEmpty().ifBlank { "Сообщение без текста" }.take(180),
                                subtitle = "Сообщение · VK",
                                detail = peerId?.let { "Беседа · $it" }.orEmpty(),
                                url = peerId?.let { "https://vk.com/im?sel=$it" }
                            )
                        }
                        val photoRows = (photoResponse?.get("items") as? List<*>).orEmpty().mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val ownerId = (item["owner_id"] as? Number)?.toLong()
                            val photoId = item["id"]
                            DiscoveryRow(
                                key = "photo_" + (photoId ?: item.hashCode()),
                                title = (item["text"] as? String).orEmpty().ifBlank { "Фотография VK" }.take(140),
                                subtitle = "Фотография · VK",
                                url = if (ownerId != null && photoId != null) "https://vk.com/photo" + ownerId + "_" + photoId else null,
                                imageUrl = discoverySizesUrl(item["sizes"])
                            )
                        }
                        val videoRows = (videoResponse?.get("items") as? List<*>).orEmpty().mapNotNull { raw ->
                            val item = raw as? Map<*, *> ?: return@mapNotNull null
                            val ownerId = (item["owner_id"] as? Number)?.toLong()
                            val videoId = item["id"]
                            DiscoveryRow(
                                key = "video_" + (videoId ?: item.hashCode()),
                                title = (item["title"] as? String).orEmpty().ifBlank { "Видео VK" }.take(140),
                                subtitle = "Видео · VK",
                                detail = (item["description"] as? String).orEmpty().take(120),
                                url = if (ownerId != null && videoId != null) "https://vk.com/video" + ownerId + "_" + videoId else null,
                                imageUrl = discoveryVideoImageUrl(item["image"])
                            )
                        }
                        if (failedSources.isNotEmpty()) {
                            error = "Часть источников поиска недоступна: " + failedSources.joinToString()
                        }
                        peopleRows + groupRows + postRows + messageRows + photoRows + videoRows
                    }
                }
                if (currentRequest != requestId) return@launch
                val visibleRows = if (append) rows + pageRows else pageRows
                if (target == 0) {
                    val snapshot = visibleRows.mapNotNull { row ->
                        val ownerId = row.postOwnerId ?: return@mapNotNull null
                        val postId = row.postId ?: return@mapNotNull null
                        YagodkaFeedPostCacheEntity(
                            cacheKey = row.key, filterKey = feedFilter, ownerId = ownerId, postId = postId,
                            authorName = row.subtitle, authorAvatarUrl = row.authorAvatarUrl,
                            publishedAt = row.publishedAt, text = row.title, detail = row.detail,
                            imageUrlsJson = JSONArray(row.imageUrls).toString(),
                            isLiked = row.isLiked, likesCount = row.likesCount ?: 0,
                            cachedAt = System.currentTimeMillis()
                        )
                    }
                    runCatching { withContext(Dispatchers.IO) { feedRepository.replaceCachedSnapshot(snapshot) } }
                }
                rows = visibleRows
                isShowingCachedFeed = false
                loaded = true
            } catch (failure: Throwable) {
                if (currentRequest == requestId) {
                    error = failure.message ?: "Не удалось загрузить данные VK."
                    if (!loaded && !append) rows = emptyList()
                    if (target == 0 && rows.isNotEmpty()) isShowingCachedFeed = true
                }
            } finally {
                if (currentRequest == requestId) {
                    loading = false
                    loadingMore = false
                }
            }
        }
    }

    LaunchedEffect(service) { load(0) }
    Column(Modifier.fillMaxSize()) {
        Card(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 10.dp),
            shape = RoundedCornerShape(24.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 5.dp)
        ) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 14.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("YAGODKA NEXT  /  VK", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                    Text("Обзор VK", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                    Text("Лента, сообщества, уведомления и поиск.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                TextButton(
                    onClick = {
                        loaded = false
                        rows = emptyList()
                        nextFeedCursor = null
                        communitiesOffset = 0
                        load()
                    },
                    enabled = !loading && (tab != 3 || query.trim().length >= 2)
                ) { Text("↻") }
            }
        }
        ScrollableTabRow(selectedTabIndex = tab, edgePadding = 12.dp) {
            listOf("Лента", "Группы", "Уведомления", "Поиск").forEachIndexed { index, label ->
                Tab(selected = tab == index, onClick = {
                    tab = index
                    requestId++
                    loading = false
                    loadingMore = false
                    rows = emptyList()
                    error = null
                    loaded = false
                    canLoadMore = false
                    nextFeedCursor = null
                    communitiesOffset = 0
                    if (index != 3) load(index)
                }, text = { Text(label, maxLines = 1) })
            }
        }
        if (tab == 0) {
            if (isShowingCachedFeed) {
                Text(
                    "Показаны сохранённые публикации · обновление недоступно",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.labelSmall
                )
            }
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                listOf(
                    "Все" to "post,photo,video",
                    "Посты" to "post",
                    "Фото" to "photo",
                    "Видео" to "video"
                ).forEach { (label, value) ->
                    FilterChip(
                        selected = feedFilter == value,
                        onClick = {
                            if (feedFilter != value) {
                                feedFilter = value
                                rows = emptyList()
                                loaded = false
                                nextFeedCursor = null
                                load(0)
                            }
                        },
                        label = { Text(label) }
                    )
                }
            }
        }
        if (tab == 1) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                FilterChip(
                    selected = communityFilter == "all",
                    onClick = { communityFilter = "all" },
                    label = { Text("Все") }
                )
                FilterChip(
                    selected = communityFilter == "admin",
                    onClick = { communityFilter = "admin" },
                    label = { Text("Администрирую") }
                )
            }
        }
        if (tab == 3) {
            Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(query, {
                    query = it
                    requestId++
                    loading = false
                    loadingMore = false
                    loaded = false
                    rows = emptyList()
                    error = null
                }, Modifier.weight(1f), singleLine = true,
                    shape = RoundedCornerShape(16.dp), placeholder = { Text("Люди, группы, публикации") })
                Button(onClick = { load(3, query) }, enabled = !loading && query.trim().length >= 2) { Text("Найти") }
            }
        }
        val displayRows = if (tab == 1 && communityFilter == "admin") rows.filter { it.isAdmin } else rows
        when {
            loading && rows.isEmpty() -> CircularProgressIndicator(Modifier.padding(24.dp))
            error != null && rows.isEmpty() -> Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("Не удалось получить данные", style = MaterialTheme.typography.titleMedium)
                Text(error.orEmpty(), color = MaterialTheme.colorScheme.onSurfaceVariant)
                Button(onClick = { load() }) { Text("Повторить") }
            }
            displayRows.isEmpty() -> Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(when (tab) {
                    0 -> "Лента пока пуста"
                    1 -> if (communityFilter == "admin") "Нет сообществ, которыми вы управляете" else "Сообщества не найдены"
                    2 -> "Уведомлений нет"
                    else -> if (loaded) "Ничего не найдено" else "Начни поиск по VK"
                }, style = MaterialTheme.typography.titleMedium)
                Text(if (tab == 3 && loaded) "По запросу «$query» нет доступных результатов." else if (tab == 3) "Поиск охватывает людей, сообщества, публикации и сообщения VK." else "Попробуй обновить данные позже.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (tab != 3) Button(onClick = { load() }) { Text("Обновить") }
            }
            else -> LazyColumn(contentPadding = PaddingValues(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (tab == 0 && storyRows.isNotEmpty()) {
                    item(key = "yagodka_real_stories") {
                        YagodkaStoryStrip(
                            stories = storyRows,
                            onStoryClick = { url ->
                                context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                            }
                        )
                    }
                }
                items(displayRows, key = { it.key }) { row ->
                    Card(Modifier.fillMaxWidth().then(
                        if (row.communityId != null) Modifier.clickable {
                            selectedCommunityId = row.communityId
                            communityDetails = null
                            communityDetailsError = null
                            communityDetailsLoading = true
                            scope.launch {
                                try {
                                    val detail = service.getCommunityById(
                                        mapOf("group_ids" to row.communityId.toString(), "fields" to "description,cover,members_count,site,status,activity")
                                    ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                                    communityDetails = detail.firstOrNull()
                                        ?.entries
                                        ?.associate { it.key.toString() to it.value }
                                } catch (failure: Throwable) {
                                    communityDetailsError = failure.message ?: "Не удалось открыть сообщество."
                                } finally {
                                    communityDetailsLoading = false
                                }
                            }
                        } else if (row.url != null) Modifier.clickable {
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(row.url)))
                        } else Modifier
                    ), shape = RoundedCornerShape(18.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                            Text(row.subtitle.uppercase(), color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                if (!row.imageUrl.isNullOrBlank()) {
                                    AsyncImage(
                                        model = row.imageUrl,
                                        contentDescription = null,
                                        modifier = Modifier.size(56.dp).clip(RoundedCornerShape(14.dp)),
                                        contentScale = ContentScale.Crop
                                    )
                                }
                                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                                    Text(row.title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                                    if (row.detail.isNotBlank()) {
                                        Text(row.detail, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                    if (row.imageUrls.isNotEmpty()) {
                                        Row(
                                            Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                                        ) {
                                            row.imageUrls.forEachIndexed { imageIndex, imageUrl ->
                                                AsyncImage(
                                                    model = imageUrl,
                                                    contentDescription = "Вложение ${imageIndex + 1}",
                                                    modifier = Modifier.size(116.dp).clip(RoundedCornerShape(12.dp)),
                                                    contentScale = ContentScale.Crop
                                                )
                                            }
                                        }
                                    }
                                    row.attachmentLabels.forEach { label ->
                                        Text("• $label", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                    if (row.communityId != null) {
                                        TextButton(
                                            enabled = row.communityId !in busyCommunityIds,
                                            onClick = {
                                                val communityId = row.communityId
                                                                                                    busyCommunityIds = busyCommunityIds + communityId
                                                    scope.launch {
                                                        try {
                                                            val wasMember = row.isMember
                                                            val params = mapOf("group_id" to communityId.toString())
                                                            val result = if (wasMember) {
                                                                service.leaveCommunity(params)
                                                            } else {
                                                                service.joinCommunity(params)
                                                            }
                                                            result.successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                                                            rows = rows.map { current ->
                                                                if (current.communityId == communityId) current.copy(isMember = !wasMember) else current
                                                            }
                                                            error = null
                                                        } catch (failure: Throwable) {
                                                            error = failure.message ?: "Не удалось изменить подписку на сообщество."
                                                        } finally {
                                                            busyCommunityIds = busyCommunityIds - communityId
                                                        }
                                                    }
                                            }
                                        ) {
                                            Text(if (row.isMember) "Вы подписаны · Отписаться" else "Подписаться")
                                        }
                                    }
                                    if (row.postOwnerId != null && row.postId != null) {
                                        TextButton(
                                            enabled = row.key !in busyLikeKeys,
                                            onClick = {
                                                busyLikeKeys = busyLikeKeys + row.key
                                                scope.launch {
                                                    try {
                                                    val wasLiked = row.isLiked
                                                    val params = mapOf(
                                                        "type" to "post",
                                                        "owner_id" to row.postOwnerId.toString(),
                                                        "item_id" to row.postId.toString()
                                                    )
                                                    runCatching {
                                                        val result = if (wasLiked) service.deleteLike(params) else service.addLike(params)
                                                        result.successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                                                    }.onSuccess { response ->
                                                        rows = rows.map { current ->
                                                            if (current.key == row.key) current.copy(
                                                                isLiked = !wasLiked,
                                                                likesCount = ((response["likes"] as? Number)?.toInt())
                                                                    ?: ((current.likesCount ?: 0) + if (wasLiked) -1 else 1)
                                                            ) else current
                                                        }
                                                        error = null
                                                    }.onFailure {
                                                        error = it.message ?: "Не удалось изменить реакцию VK."
                                                    }
                                                    } finally {
                                                        busyLikeKeys = busyLikeKeys - row.key
                                                    }
                                                }
                                            }
                                        ) {
                                            Text((if (row.isLiked) "♥ " else "♡ ") + (row.likesCount?.toString() ?: "Нравится"))
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if (canLoadMore) {
                    item {
                        Button(
                            onClick = { load(append = true) },
                            enabled = !loadingMore && !loading,
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            if (loadingMore) CircularProgressIndicator() else Text("Загрузить ещё")
                        }
                    }
                }
                if (error != null && rows.isNotEmpty()) {
                    item { Text(error.orEmpty(), color = MaterialTheme.colorScheme.error) }
                }
            }
        }
    }
    if (selectedCommunityId != null) {
        val community = communityDetails
        val detailId = selectedCommunityId!!
        val detailTitle = (community?.get("name") as? String)
            ?: rows.firstOrNull { it.communityId == detailId }?.title
            ?: "Сообщество VK"
        val description = (community?.get("description") as? String).orEmpty()
        val members = (community?.get("members_count") as? Number)?.toInt()
        val cover = (community?.get("cover") as? Map<*, *>)?.get("images") as? List<*>
        val coverUrl = cover?.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }?.lastOrNull()
        val currentMembership = rows.firstOrNull { it.communityId == detailId }?.isMember == true
        AlertDialog(
            onDismissRequest = { selectedCommunityId = null },
            title = { Text(detailTitle) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    if (communityDetailsLoading) CircularProgressIndicator()
                    if (!coverUrl.isNullOrBlank()) {
                        AsyncImage(
                            model = coverUrl,
                            contentDescription = "Обложка сообщества",
                            modifier = Modifier.fillMaxWidth().size(150.dp).clip(RoundedCornerShape(14.dp)),
                            contentScale = ContentScale.Crop
                        )
                    }
                    if (members != null) Text("Участников: $members")
                    if (description.isNotBlank()) Text(description)
                    if (!communityDetailsError.isNullOrBlank()) {
                        Text(communityDetailsError.orEmpty(), color = MaterialTheme.colorScheme.error)
                    }
                    val site = community?.get("site") as? String
                    if (!site.isNullOrBlank()) Text("Сайт: $site")
                }
            },
            confirmButton = {
                TextButton(
                    enabled = !communityDetailsLoading && detailId !in busyCommunityIds,
                    onClick = {
                        busyCommunityIds = busyCommunityIds + detailId
                        scope.launch {
                            try {
                                val wasMember = currentMembership
                                val params = mapOf("group_id" to detailId.toString())
                                val result = if (wasMember) service.leaveCommunity(params) else service.joinCommunity(params)
                                result.successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                                rows = rows.map { current ->
                                    if (current.communityId == detailId) current.copy(isMember = !wasMember) else current
                                }
                                communityDetailsError = null
                            } catch (failure: Throwable) {
                                communityDetailsError = failure.message ?: "Не удалось изменить подписку."
                            } finally {
                                busyCommunityIds = busyCommunityIds - detailId
                            }
                        }
                    }
                ) { Text(if (currentMembership) "Отписаться" else "Подписаться") }
            },
            dismissButton = { TextButton(onClick = { selectedCommunityId = null }) { Text("Закрыть") } }
        )
    }
}
'''
write("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", screen)
print("Yagodka NEXT VK discovery hub source installed.")

# Keep the live feed and community browser on the same shared surface system.
discovery_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
discovery_source = discovery_path.read_text(encoding="utf-8")

def discovery_replace(old_text: str, new_text: str, label: str) -> None:
    global discovery_source
    count = discovery_source.count(old_text)
    if count != 1:
        raise RuntimeError(f"YagodkaDiscoveryScreen.kt: expected one {label} anchor, found {count}")
    discovery_source = discovery_source.replace(old_text, new_text, 1)

discovery_replace(
    "import androidx.compose.material3.Card\\n",
    "import androidx.compose.material3.Card\\nimport dev.meloda.fast.ui.components.YagodkaPanel\\n",
    "shared panel import"
)
discovery_replace(
    """        Card(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 10.dp),
            shape = RoundedCornerShape(24.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 5.dp)
        ) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 14.dp),
""",
    """        YagodkaPanel(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 10.dp),
            contentPadding = PaddingValues(horizontal = 16.dp, vertical = 14.dp)
        ) {
            Row(
                Modifier.fillMaxWidth(),
""",
    "discovery header panel"
)
discovery_replace(
    """                    Card(Modifier.fillMaxWidth().then(
""",
    """                    YagodkaPanel(modifier = Modifier.fillMaxWidth().then(
""",
    "feed and community item panel start"
)
discovery_replace(
    """                    ), shape = RoundedCornerShape(18.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
""",
    """                    ), contentPadding = PaddingValues(14.dp)) {
                        Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(5.dp)) {
""",
    "feed and community item panel content"
)
discovery_path.write_text(discovery_source, encoding="utf-8")
print("YAGODKA discovery uses shared panel surfaces for feed and communities.")
