package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.model.FriendsInfo
import dev.meloda.fast.model.FriendStatus
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.Flow

interface FriendsUseCase {
    fun getAllFriends(order: String = "hints", count: Int?, offset: Int?): Flow<State<FriendsInfo>>
    fun getFriends(order: String = "hints", count: Int?, offset: Int?): Flow<State<List<VkUser>>>
    fun getOnlineFriends(count: Int?, offset: Int?): Flow<State<List<Long>>>
    fun getFollowers(userId: Long?, count: Int, offset: Int): Flow<State<List<VkUser>>>
    fun areFriends(userIds: List<Long>): Flow<State<List<FriendStatus>>>
    fun getMutual(sourceUid: Long, targetUid: Long, count: Int = 100, offset: Int = 0): Flow<State<List<Long>>>
    fun getRequests(count: Int = 100, offset: Int = 0, outgoing: Boolean = false): Flow<State<List<VkUser>>>
    fun getSuggestions(count: Int = 30, offset: Int = 0, filter: String? = null): Flow<State<List<VkUser>>>
    fun addFriend(userId: Long, text: String? = null): Flow<State<Int>>
    fun deleteFriend(userId: Long): Flow<State<dev.meloda.fast.model.api.responses.FriendsDeleteResponse>>
    suspend fun storeUsers(users: List<VkUser>)
}
