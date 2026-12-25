package dev.meloda.fast.model.api.requests

import org.junit.Assert.assertEquals
import org.junit.Test

class VkDirectoryRequestsTest {
    @Test
    fun usersSearchMapsQueryAndOptionalFilters() {
        val request = UsersSearchRequest("  alice  ", count = 40, offset = 80, fields = "photo_100,online", online = true, hasPhoto = false)
        assertEquals("alice", request.map["q"])
        assertEquals("40", request.map["count"])
        assertEquals("80", request.map["offset"])
        assertEquals("1", request.map["online"])
        assertEquals("0", request.map["has_photo"])
    }

    @Test(expected = IllegalArgumentException::class)
    fun usersSearchRejectsBlankQuery() {
        UsersSearchRequest(" ", fields = "photo_100")
    }

    @Test
    fun subscriptionsRequestUsesSeparatedListsMode() {
        val request = UsersGetSubscriptionsRequest(userId = 12L, count = 50, offset = 100, fields = "photo_100")
        assertEquals("12", request.map["user_id"])
        assertEquals("0", request.map["extended"])
        assertEquals("50", request.map["count"])
        assertEquals("100", request.map["offset"])
    }

    @Test
    fun groupsMembersRequestMapsPaginationAndSort() {
        val request = GroupsGetMembersRequest(groupId = 44L, count = 250, offset = 500, sort = "id_desc", fields = "photo_100")
        assertEquals("44", request.map["group_id"])
        assertEquals("250", request.map["count"])
        assertEquals("500", request.map["offset"])
        assertEquals("id_desc", request.map["sort"])
    }

    @Test(expected = IllegalArgumentException::class)
    fun groupsMembersRejectsUnsupportedSort() {
        GroupsGetMembersRequest(groupId = 44L, sort = "random", fields = "photo_100")
    }

    @Test
    fun groupsSearchMapsTypeAndLocationFilters() {
        val request = GroupsSearchRequest("developers", type = "group", cityId = 2L, countryId = 1L)
        assertEquals("developers", request.map["q"])
        assertEquals("group", request.map["type"])
        assertEquals("2", request.map["city_id"])
        assertEquals("1", request.map["country_id"])
    }
}
