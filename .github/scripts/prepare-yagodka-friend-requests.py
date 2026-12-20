#!/usr/bin/env python3
"""Install incoming/outgoing VK friend requests using the existing NewsfeedService."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(
            f"{relative}: expected one anchor, found {count}: {old[:120]!r}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Discovery already registers NewsfeedService in Koin and provides friends.add.
# Extend that existing Retrofit interface instead of inventing a parallel service.
service = "core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt"
service_path = root / service
service_source = service_path.read_text(encoding="utf-8")
if "suspend fun getFriendRequests(" not in service_source:
    anchor = """    @FormUrlEncoded
    @POST("friends.add")
    suspend fun addFriend(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Int>, RestApiError>
"""
    if service_source.count(anchor) != 1:
        raise RuntimeError(f"{service}: existing friends.add API anchor missing or ambiguous")
    methods = anchor + """
    @FormUrlEncoded
    @POST("friends.getRequests")
    suspend fun getFriendRequests(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("friends.delete")
    suspend fun deleteFriendRequest(@FieldMap params: Map<String, String>): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
"""
    service_path.write_text(service_source.replace(anchor, methods, 1), encoding="utf-8")

friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"

# The screen already injects the authenticated discovery API. Reuse it.
patch(
    friends,
    "import dev.meloda.fast.network.service.yagodka.YagodkaDiscoveryService",
    "import dev.meloda.fast.network.service.newsfeed.NewsfeedService",
)
patch(
    friends,
    "val discoveryService = koinInject<YagodkaDiscoveryService>()",
    "val discoveryService = koinInject<NewsfeedService>()",
)

patch(
    friends,
    """    var requestSentIds by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<Set<Long>>(emptySet()) }
""",
    """    var requestSentIds by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<Set<Long>>(emptySet()) }
    var friendRequestTab by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf("incoming") }
    var friendRequestRows by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<List<Map<*, *>>>(emptyList()) }
    var friendRequestsLoading by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf(false) }
    var friendRequestsError by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<String?>(null) }
    var friendRequestBusyIds by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<Set<Long>>(emptySet()) }
""",
)
patch(
    friends,
    """    val loadFriendSuggestions: () -> Unit = {
""",
    """    val loadFriendRequests: () -> Unit = {
        coroutineScope.launch {
            friendRequestsLoading = true
            friendRequestsError = null
            runCatching {
                discoveryService.getFriendRequests(
                    mapOf(
                        "count" to "100",
                        "out" to if (friendRequestTab == "outgoing") "1" else "0",
                        "extended" to "1",
                        "fields" to "photo_100,online"
                    )
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            }.onSuccess { response ->
                friendRequestRows = (response["items"] as? List<*>)
                    .orEmpty()
                    .mapNotNull { it as? Map<*, *> }
            }.onFailure {
                friendRequestsError = it.message ?: "Не удалось загрузить заявки VK."
            }
            friendRequestsLoading = false
        }
    }
    val handleFriendRequest: (Long, Boolean) -> Unit = { userId, accept ->
        if (userId !in friendRequestBusyIds) {
            coroutineScope.launch {
                friendRequestBusyIds = friendRequestBusyIds + userId
                friendRequestsError = null
                runCatching {
                    if (accept) {
                        discoveryService.addFriend(mapOf("user_id" to userId.toString()))
                            .successOrElse { throw IllegalStateException(it.toString()) }
                            .requireResponse()
                    } else {
                        discoveryService.deleteFriendRequest(mapOf("user_id" to userId.toString()))
                            .successOrElse { throw IllegalStateException(it.toString()) }
                            .requireResponse()
                    }
                }.onSuccess {
                    friendRequestRows = friendRequestRows.filterNot { row ->
                        val rowId = ((row["user_id"] as? Number) ?: (row["id"] as? Number))
                            ?.toLong()
                        rowId == userId
                    }
                    requestSentIds = requestSentIds - userId
                    peopleStatus = when {
                        accept -> "Заявка принята."
                        friendRequestTab == "incoming" -> "Заявка отклонена."
                        else -> "Исходящая заявка отменена."
                    }
                }.onFailure {
                    friendRequestsError = it.message ?: "Не удалось обработать заявку."
                }
                friendRequestBusyIds = friendRequestBusyIds - userId
            }
        }
    }

    val loadFriendSuggestions: () -> Unit = {
""",
)
patch(
    friends,
    """                Text("Возможные друзья", style = androidx.compose.material3.MaterialTheme.typography.titleMedium)
""",
    """                Text("Заявки в друзья", style = androidx.compose.material3.MaterialTheme.typography.titleMedium)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    TextButton(onClick = {
                        if (friendRequestTab != "incoming") {
                            friendRequestTab = "incoming"
                            friendRequestRows = emptyList()
                            loadFriendRequests()
                        }
                    }) { Text(if (friendRequestTab == "incoming") "• Входящие" else "Входящие") }
                    TextButton(onClick = {
                        if (friendRequestTab != "outgoing") {
                            friendRequestTab = "outgoing"
                            friendRequestRows = emptyList()
                            loadFriendRequests()
                        }
                    }) { Text(if (friendRequestTab == "outgoing") "• Исходящие" else "Исходящие") }
                    TextButton(onClick = loadFriendRequests) { Text("Обновить") }
                }
                androidx.compose.runtime.LaunchedEffect(friendRequestTab) {
                    loadFriendRequests()
                }
                if (friendRequestsLoading) androidx.compose.material3.CircularProgressIndicator()
                friendRequestsError?.let {
                    Text(it, color = androidx.compose.material3.MaterialTheme.colorScheme.error)
                    TextButton(onClick = loadFriendRequests) { Text("Повторить") }
                }
                if (!friendRequestsLoading && friendRequestsError == null && friendRequestRows.isEmpty()) {
                    Text(
                        if (friendRequestTab == "incoming") "Входящих заявок нет" else "Исходящих заявок нет",
                        color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                friendRequestRows.forEach { request ->
                    val id = ((request["user_id"] as? Number) ?: (request["id"] as? Number))
                        ?.toLong() ?: 0L
                    if (id > 0L) {
                        val first = request["first_name"] as? String ?: ""
                        val last = request["last_name"] as? String ?: ""
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            AsyncImage(
                                model = request["photo_100"] as? String,
                                contentDescription = null,
                                modifier = Modifier.size(44.dp).clip(CircleShape)
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }
                                        .joinToString(" ").ifBlank { "Пользователь VK" }
                                )
                                Text(
                                    "VK ID: $id",
                                    style = androidx.compose.material3.MaterialTheme.typography.bodySmall
                                )
                            }
                            if (friendRequestTab == "incoming") {
                                TextButton(
                                    enabled = id !in friendRequestBusyIds,
                                    onClick = { handleFriendRequest(id, true) }
                                ) { Text("Принять") }
                                TextButton(
                                    enabled = id !in friendRequestBusyIds,
                                    onClick = { handleFriendRequest(id, false) }
                                ) { Text("Отклонить") }
                            } else {
                                TextButton(
                                    enabled = id !in friendRequestBusyIds,
                                    onClick = { handleFriendRequest(id, false) }
                                ) { Text("Отменить") }
                            }
                        }
                    }
                }
                Text("Возможные друзья", style = androidx.compose.material3.MaterialTheme.typography.titleMedium)
""",
)

print("VK friend requests integrated through the existing authenticated NewsfeedService.")
