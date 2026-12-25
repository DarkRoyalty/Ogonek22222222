package dev.meloda.fast.data.api.friends

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.FriendsInfo
import dev.meloda.fast.model.FriendStatus
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.network.RestApiErrorDomain

interface FriendsRepository {
    suspend fun getAllFriends(order: String, count: Int?, offset: Int?): ApiResult<FriendsInfo, RestApiErrorDomain>
    suspend fun getFriends(order: String, count: Int?, offset: Int?): ApiResult<List<VkUser>, RestApiErrorDomain>
    suspend fun getOnlineFriends(count: Int?, offset: Int?): ApiResult<List<Long>, RestApiErrorDomain>
    suspend fun getFollowers(userId: Long?, count: Int, offset: Int): ApiResult<List<VkUser>, RestApiErrorDomain>
    suspend fun areFriends(userIds: List<Long>): ApiResult<List<FriendStatus>, RestApiErrorDomain>
    suspend fun getMutual(sourceUid: Long, targetUid: Long, count: Int, offset: Int): ApiResult<List<Long>, RestApiErrorDomain>
    suspend fun getRequests(count: Int, offset: Int, outgoing: Boolean): ApiResult<List<VkUser>, RestApiErrorDomain>
    suspend fun getSuggestions(count: Int, offset: Int, filter: String?): ApiResult<List<VkUser>, RestApiErrorDomain>
    suspend fun addFriend(userId: Long, text: String? = null): ApiResult<Int, RestApiErrorDomain>
    suspend fun deleteFriend(userId: Long): ApiResult<dev.meloda.fast.model.api.responses.FriendsDeleteResponse, RestApiErrorDomain>
    suspend fun storeUsers(users: List<VkUser>)
}
