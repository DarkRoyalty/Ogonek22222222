package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.data.api.groups.GroupsRepository
import dev.meloda.fast.data.mapToState
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

class GroupsUseCaseImpl(private val repository: GroupsRepository) : GroupsUseCase {
    override fun getByIds(groupIds: List<String>): Flow<State<List<VkGroupDomain>>> = flow {
        emit(State.Loading)
        emit(repository.getByIds(groupIds).mapToState())
    }

    override fun getMembers(groupId: Long, count: Int, offset: Int): Flow<State<List<VkUser>>> = flow {
        emit(State.Loading)
        emit(repository.getMembers(groupId, count, offset).mapToState())
    }

    override fun isMember(groupId: Long, userId: Long): Flow<State<Boolean>> = flow {
        emit(State.Loading)
        emit(repository.isMember(groupId, userId).mapToState())
    }


    override fun join(groupId: Long): Flow<State<Int>> = flow {
        emit(State.Loading)
        emit(repository.join(groupId).mapToState())
    }

    override fun leave(groupId: Long): Flow<State<Int>> = flow {
        emit(State.Loading)
        emit(repository.leave(groupId).mapToState())
    }

    override fun search(query: String, count: Int, offset: Int, type: String?, cityId: Long?, countryId: Long?): Flow<State<List<VkGroupDomain>>> = flow {
        emit(State.Loading)
        emit(repository.search(query, count, offset, type, cityId, countryId).mapToState())
    }
}
