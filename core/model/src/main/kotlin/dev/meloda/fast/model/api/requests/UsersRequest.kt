package dev.meloda.fast.model.api.requests

data class UsersGetRequest(
    val userIds: List<Long>? = null,
    val fields: String? = null,
    val nomCase: String? = null
) {

    val map
        get() = mutableMapOf<String, String>()
            .apply {
                userIds?.let { this["user_ids"] = it.joinToString(",") }
                fields?.let { this["fields"] = it }
                nomCase?.let { this["nom_case"] = it }
            }
}

data class UsersGetFollowersRequest(
    val userId: Long? = null,
    val count: Int = 100,
    val offset: Int = 0,
    val fields: String
) {
    init {
        require(userId == null || userId > 0L)
        require(count in 1..1000)
        require(offset >= 0)
        require(fields.isNotBlank())
    }

    val map: Map<String, String>
        get() = buildMap {
            userId?.let { put("user_id", it.toString()) }
            put("count", count.toString())
            put("offset", offset.toString())
            put("fields", fields)
        }
}
