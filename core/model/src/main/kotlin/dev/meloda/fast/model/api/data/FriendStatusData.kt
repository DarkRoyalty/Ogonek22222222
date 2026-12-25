package dev.meloda.fast.model.api.data

import com.squareup.moshi.Json
import com.squareup.moshi.JsonClass
import dev.meloda.fast.model.FriendStatus

@JsonClass(generateAdapter = true)
data class FriendStatusData(
    @Json(name = "user_id") val userId: Long,
    @Json(name = "friend_status") val friendStatus: Int,
    @Json(name = "request_message") val requestMessage: String? = null,
    @Json(name = "read_state") val readState: Int? = null
) {
    fun mapToDomain() = FriendStatus(
        userId = userId,
        status = friendStatus,
        requestMessage = requestMessage,
        readState = readState
    )
}
