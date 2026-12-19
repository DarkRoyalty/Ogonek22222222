#!/usr/bin/env python3
"""Messages 2.0: add VK's documented message-reaction API contract."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def replace_once(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

urls = "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesUrls.kt"
replace_once(
    urls,
    '    const val GET_MESSAGE_READ_PEERS = "$URL/messages.getMessageReadPeers"\n',
    '    const val GET_MESSAGE_READ_PEERS = "$URL/messages.getMessageReadPeers"\n'
    '    const val GET_MESSAGES_REACTIONS = "$URL/messages.getMessagesReactions"\n'
    '    const val SEND_REACTION = "$URL/messages.sendReaction"\n'
    '    const val DELETE_REACTION = "$URL/messages.deleteReaction"\n'
    '    const val GET_REACTED_PEERS = "$URL/messages.getReactedPeers"\n'
)

service = "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt"
replace_once(
    service,
    'import dev.meloda.fast.model.api.responses.MessagesSendResponse\n',
    'import dev.meloda.fast.model.api.responses.MessagesSendResponse\n'
    'import dev.meloda.fast.model.api.responses.MessagesGetMessagesReactionsResponse\nimport dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n'
)
replace_once(
    service,
    '}\n',
    '''
    @FormUrlEncoded
    @POST(MessagesUrls.GET_MESSAGES_REACTIONS)
    suspend fun getMessagesReactions(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetMessagesReactionsResponse>, RestApiError>

    @FormUrlEncoded
    @POST(MessagesUrls.SEND_REACTION)
    suspend fun sendReaction(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Int>, RestApiError>

    @FormUrlEncoded
    @POST(MessagesUrls.DELETE_REACTION)
    suspend fun deleteReaction(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Int>, RestApiError>

    @FormUrlEncoded
    @POST(MessagesUrls.GET_REACTED_PEERS)
    suspend fun getReactedPeers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetReactedPeersResponse>, RestApiError>
}
'''
)

responses = root / "core/model/src/main/kotlin/dev/meloda/fast/model/api/responses/MessagesReactionsResponses.kt"
if responses.exists():
    raise RuntimeError("MessagesReactionsResponses.kt already exists; refusing to overwrite")
responses.write_text('''package dev.meloda.fast.model.api.responses

import com.squareup.moshi.Json
import com.squareup.moshi.JsonClass
import dev.meloda.fast.model.api.data.VkUserData
import dev.meloda.fast.model.api.data.VkGroupData

@JsonClass(generateAdapter = true)
data class MessagesGetMessagesReactionsResponse(
    @Json(name = "items") val items: List<MessageReactionCountersItem> = emptyList()
)

@JsonClass(generateAdapter = true)
data class MessageReactionCountersItem(
    @Json(name = "cmid") val cmId: Long,
    @Json(name = "counters") val counters: List<MessageReactionCounter> = emptyList()
)

@JsonClass(generateAdapter = true)
data class MessageReactionCounter(
    @Json(name = "reaction_id") val reactionId: Int,
    @Json(name = "count") val count: Int,
    @Json(name = "user_ids") val userIds: List<Long> = emptyList()
)

@JsonClass(generateAdapter = true)
data class MessagesGetReactedPeersResponse(
    @Json(name = "count") val count: Int = 0,
    @Json(name = "reactions") val reactions: List<MessageReactedPeer> = emptyList(),
    @Json(name = "counters") val counters: List<MessageReactionCounter> = emptyList(),
    @Json(name = "profiles") val profiles: List<VkUserData> = emptyList(),
    @Json(name = "groups") val groups: List<VkGroupData> = emptyList()
)

@JsonClass(generateAdapter = true)
data class MessageReactedPeer(
    @Json(name = "user_id") val userId: Long = 0,
    @Json(name = "reaction_id") val reactionId: Int = 0
)
''', encoding="utf-8")

print("VK message reaction endpoints and response models added.")
