package dev.meloda.fast.model.api.requests

data class GetFriendsRequest(
    val order: String?,
    val count: Int?,
    val offset: Int?,
    val fields: String?,
    val extended: Boolean?
) {
    val map
        get() = mutableMapOf<String, String>().apply {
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
        get() = mutableMapOf<String, String>().apply {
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

data class FriendsGetMutualRequest(
    val sourceUid: Long,
    val targetUid: Long,
    val order: String? = null,
    val count: Int = 100,
    val offset: Int = 0
) {
    init {
        require(sourceUid > 0L)
        require(targetUid > 0L)
        require(order == null || order in setOf("hints", "random"))
        require(count in 1..1000)
        require(offset >= 0)
    }

    val map: Map<String, String>
        get() = buildMap {
            put("source_uid", sourceUid.toString())
            put("target_uid", targetUid.toString())
            order?.let { put("order", it) }
            put("count", count.toString())
            put("offset", offset.toString())
        }
}
