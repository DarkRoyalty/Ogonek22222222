package dev.meloda.fast.model.api.requests

data class GetFriendsRequest(
    val order: String?,
    val count: Int?,
    val offset: Int?,
    val fields: String?,
    val extended: Boolean?
) {

    val map
        get() = mutableMapOf<String, String>()
            .apply {
                order?.let { this["order"] = it }
                count?.let { this["count"] = it.toString() }
                offset?.let { this["offset"] = it.toString() }
                fields?.let { this["fields"] = it }
                extended?.let { this["extended"] = it.toString() }
            }
}

data class GetOnlineFriendsRequest(
    val order: String?,
    val count: Int?,
    val offset: Int?,
) {

    val map
        get() = mutableMapOf<String, String>()
            .apply {
                order?.let { this["order"] = it }
                count?.let { this["count"] = it.toString() }
                offset?.let { this["offset"] = it.toString() }
            }
}

data class FriendsAreFriendsRequest(
    val userIds: List<Long>,
    val needSign: Boolean = false
) {
    init {
        require(userIds.isNotEmpty())
        require(userIds.size <= 1000)
        require(userIds.all { it > 0L })
    }

    val map: Map<String, String>
        get() = mapOf(
            "user_ids" to userIds.distinct().joinToString(","),
            "need_sign" to if (needSign) "1" else "0"
        )
}
