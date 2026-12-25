package dev.meloda.fast.model.api.responses
import com.squareup.moshi.Json
import com.squareup.moshi.JsonClass
import dev.meloda.fast.model.api.data.VkUserData
@JsonClass(generateAdapter = true)
data class FriendsUsersResponse(@Json(name = "count") val count: Int = 0, @Json(name = "items") val items: List<VkUserData> = emptyList())

@JsonClass(generateAdapter = true)
data class FriendsDeleteResponse(
    @Json(name = "success") val success: Int = 0,
    @Json(name = "friend_deleted") val friendDeleted: Int = 0,
    @Json(name = "out_request_deleted") val outRequestDeleted: Int = 0,
    @Json(name = "in_request_deleted") val inRequestDeleted: Int = 0,
    @Json(name = "suggestion_deleted") val suggestionDeleted: Int = 0
)
