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

data class SearchGroupsRequest(
    val query: String,
    val count: Int = 50,
    val offset: Int = 0,
    val fields: String = "members_count,is_member"
) {
    val map: Map<String, String>
        get() = mapOf(
            "q" to query.trim(),
            "count" to count.coerceIn(1, 100).toString(),
            "offset" to offset.coerceAtLeast(0).toString(),
            "fields" to fields
        )
}

data class GroupMembershipRequest(val groupId: Long) {
    val map: Map<String, String>
        get() = mapOf("group_id" to groupId.toString())
}
