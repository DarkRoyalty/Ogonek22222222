package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.data.api.friends.FriendsRepository
import dev.meloda.fast.data.mapToState
import dev.meloda.fast.model.FriendsInfo
import dev.meloda.fast.model.FriendStatus
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

class FriendsUseCaseImpl(private val repository: FriendsRepository) : FriendsUseCase {
    override fun getAllFriends(order: String, count: Int?, offset: Int?): Flow<State<FriendsInfo>> = flow {
        emit(State.Loading)
        emit(repository.getAllFriends(order, count, offset).mapToState())
    }

    override fun getFriends(order: String, count: Int?, offset: Int?): Flow<State<List<VkUser>>> = flow {
        emit(State.Loading)
        emit(repository.getFriends(order, count, offset).mapToState())
    }

    override fun getOnlineFriends(count: Int?, offset: Int?): Flow<State<List<Long>>> = flow {
        emit(State.Loading)
        emit(repository.getOnlineFriends(count, offset).mapToState())
    }

    override fun getFollowers(userId: Long?, count: Int, offset: Int): Flow<State<List<VkUser>>> = flow {
        emit(State.Loading)
        emit(repository.getFollowers(userId, count, offset).mapToState())
    }

    override fun areFriends(userIds: List<Long>): Flow<State<List<FriendStatus>>> = flow {
        emit(State.Loading)
        emit(repository.areFriends(userIds).mapToState())
    }

    override fun getMutual(sourceUid: Long, targetUid: Long, count: Int, offset: Int): Flow<State<List<Long>>> = flow {
        emit(State.Loading)
        emit(repository.getMutual(sourceUid, targetUid, count, offset).mapToState())
    }

    override fun getRequests(count: Int, offset: Int, outgoing: Boolean): Flow<State<List<VkUser>>> = flow {
        emit(State.Loading)
        emit(repository.getRequests(count, offset, outgoing).mapToState())
    }

    override fun getSuggestions(count: Int, offset: Int, filter: String?): Flow<State<List<VkUser>>> = flow {
        emit(State.Loading)
        emit(repository.getSuggestions(count, offset, filter).mapToState())
    }

    override fun addFriend(userId: Long, text: String?): Flow<State<Int>> = flow {
        emit(State.Loading)
        emit(repository.addFriend(userId, text).mapToState())
    }

    override fun deleteFriend(userId: Long): Flow<State<dev.meloda.fast.model.api.responses.FriendsDeleteResponse>> = flow {
        emit(State.Loading)
        emit(repository.deleteFriend(userId).mapToState())
    }

    override suspend fun storeUsers(users: List<VkUser>) {
        repository.storeUsers(users)
    }
}
