package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.data.api.groups.GroupsRepository
import dev.meloda.fast.data.mapToState
import dev.meloda.fast.model.api.domain.VkGroupDomain
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

class LoadMyGroupsUseCase(
    private val repository: GroupsRepository
) {
    operator fun invoke(
        count: Int = 100,
        offset: Int = 0
    ): Flow<State<List<VkGroupDomain>>> = flow {
        emit(State.Loading)
        emit(repository.getMyGroups(count, offset).mapToState())
    }
}
