package dev.meloda.fast.model.api.requests

import org.junit.Assert.assertEquals
import org.junit.Test

class FriendsAndFollowersRequestTest {

    @Test
    fun friendsAreFriendsRequestDeduplicatesIdsAndDoesNotRequestSecretSign() {
        val request = FriendsAreFriendsRequest(listOf(10L, 20L, 10L))

        assertEquals("10,20", request.map["user_ids"])
        assertEquals("0", request.map["need_sign"])
    }

    @Test(expected = IllegalArgumentException::class)
    fun friendsAreFriendsRejectsEmptyIds() {
        FriendsAreFriendsRequest(emptyList())
    }

    @Test(expected = IllegalArgumentException::class)
    fun friendsAreFriendsRejectsMoreThanOneThousandIds() {
        FriendsAreFriendsRequest((1L..1001L).toList())
    }

    @Test
    fun mutualFriendsRequestMapsBothUsersAndPagination() {
        val request = FriendsGetMutualRequest(
            sourceUid = 12L,
            targetUid = 34L,
            count = 40,
            offset = 80
        )

        assertEquals("12", request.map["source_uid"])
        assertEquals("34", request.map["target_uid"])
        assertEquals("40", request.map["count"])
        assertEquals("80", request.map["offset"])
    }

    @Test(expected = IllegalArgumentException::class)
    fun mutualFriendsRequestRejectsSameMissingIdentity() {
        FriendsGetMutualRequest(sourceUid = 0L, targetUid = 34L)
    }

    @Test
    fun followersRequestUsesPaginationAndProfileFields() {
        val request = UsersGetFollowersRequest(
            userId = 42L,
            count = 50,
            offset = 100,
            fields = "photo_100,online"
        )

        assertEquals("42", request.map["user_id"])
        assertEquals("50", request.map["count"])
        assertEquals("100", request.map["offset"])
        assertEquals("photo_100,online", request.map["fields"])
    }

    @Test(expected = IllegalArgumentException::class)
    fun followersRequestRejectsInvalidPageSize() {
        UsersGetFollowersRequest(count = 0, fields = "photo_100")
    }
}
