package dev.meloda.fast.model.api.requests

import org.junit.Assert.assertEquals
import org.junit.Test

class VkDirectoryRequestsTest {
    @Test
    fun friendRequestsMapsIncomingAndOutgoingModes() {
        val incoming = FriendsGetRequestsRequest(count = 25, offset = 50, fields = "photo_100")
        val outgoing = FriendsGetRequestsRequest(outgoing = true, fields = "photo_100")
        assertEquals("0", incoming.map["out"])
        assertEquals("1", outgoing.map["out"])
        assertEquals("1", incoming.map["extended"])
        assertEquals("25", incoming.map["count"])
    }

    @Test
    fun friendSuggestionsMapsFilterAndPagination() {
        val request = FriendsGetSuggestionsRequest(count = 40, offset = 20, filter = "mutual", fields = "photo_100")
        assertEquals("mutual", request.map["filter"])
        assertEquals("40", request.map["count"])
        assertEquals("20", request.map["offset"])
    }

    @Test
    fun groupsGetByIdDeduplicatesIdsAndMapsFields() {
        val request = GroupsGetByIdRequest(listOf("club1", "club2", "club1"), "members_count,verified")
        assertEquals("club1,club2", request.map["group_ids"])
        assertEquals("members_count,verified", request.map["fields"])
    }

    @Test(expected = IllegalArgumentException::class)
    fun groupsGetByIdRejectsEmptyIds() {
        GroupsGetByIdRequest(emptyList())
    }
    @Test
    fun usersSearchMapsQueryAndOptionalFilters() {
        val request = UsersSearchRequest("  alice  ", count = 40, offset = 80, fields = "photo_100,online", sort = 1, cityId = 2L, countryId = 31L, online = true, hasPhoto = false)
        assertEquals("alice", request.map["q"])
        assertEquals("40", request.map["count"])
        assertEquals("80", request.map["offset"])
        assertEquals("1", request.map["online"])
        assertEquals("0", request.map["has_photo"])
        assertEquals("1", request.map["sort"])
        assertEquals("2", request.map["city"])
        assertEquals("31", request.map["country"])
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
