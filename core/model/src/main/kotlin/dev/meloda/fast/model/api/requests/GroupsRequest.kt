package dev.meloda.fast.model.api.requests

data class GetGroupsRequest(
    val userId: Long? = null,
    val extended: Boolean = true,
    val count: Int = 100,
    val offset: Int = 0,
    val filter: String? = null,
    val fields: String = "members_count"
) {
    val map: Map<String, String>
        get() = buildMap {
            userId?.let { put("user_id", it.toString()) }
            put("extended", if (extended) "1" else "0")
            put("count", count.toString())
            put("offset", offset.toString())
            filter?.let { put("filter", it) }
            put("fields", fields)
        }
}
