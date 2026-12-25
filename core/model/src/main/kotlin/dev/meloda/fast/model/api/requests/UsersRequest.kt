package dev.meloda.fast.model.api.requests

data class UsersGetRequest(val userIds: List<Long>? = null, val fields: String? = null, val nomCase: String? = null) {
    val map get() = mutableMapOf<String, String>().apply {
        userIds?.let { this["user_ids"] = it.joinToString(",") }
        fields?.let { this["fields"] = it }
        nomCase?.let { this["name_case"] = it }
    }
}

data class UsersGetFollowersRequest(val userId: Long? = null, val count: Int = 100, val offset: Int = 0, val fields: String) {
    init { require(userId == null || userId > 0L); require(count in 1..1000); require(offset >= 0); require(fields.isNotBlank()) }
    val map: Map<String, String> get() = buildMap {
        userId?.let { put("user_id", it.toString()) }; put("count", count.toString()); put("offset", offset.toString()); put("fields", fields)
    }
}

data class UsersSearchRequest(
    val query: String, val count: Int = 30, val offset: Int = 0, val fields: String, val sort: Int = 0,
    val cityId: Long? = null, val countryId: Long? = null, val online: Boolean? = null, val hasPhoto: Boolean? = null
) {
    init {
        require(query.isNotBlank() && query.length <= 200); require(count in 1..1000); require(offset >= 0)
        require(fields.isNotBlank()); require(sort in 0..1); require(cityId == null || cityId >= 0L); require(countryId == null || countryId >= 0L)
    }
    val map: Map<String, String> get() = buildMap {
        put("q", query.trim()); put("count", count.toString()); put("offset", offset.toString()); put("fields", fields); put("sort", sort.toString())
        cityId?.let { put("city", it.toString()) }; countryId?.let { put("country", it.toString()) }
        online?.let { put("online", if (it) "1" else "0") }; hasPhoto?.let { put("has_photo", if (it) "1" else "0") }
    }
}

data class UsersGetSubscriptionsRequest(val userId: Long? = null, val count: Int = 100, val offset: Int = 0, val fields: String) {
    init { require(userId == null || userId > 0L); require(count in 1..1000); require(offset >= 0); require(fields.isNotBlank()) }
    val map: Map<String, String> get() = buildMap {
        userId?.let { put("user_id", it.toString()) }; put("extended", "0"); put("count", count.toString()); put("offset", offset.toString()); put("fields", fields)
    }
}
