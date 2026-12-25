package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.data.api.groups.GroupsRepository
import dev.meloda.fast.data.mapToState
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

class UpdateGroupMembershipUseCase(
    private val repository: GroupsRepository
) {
    operator fun invoke(groupId: Long, join: Boolean): Flow<State<Int>> = flow {
        emit(State.Loading)
        val result = if (join) repository.joinGroup(groupId) else repository.leaveGroup(groupId)
        emit(result.mapToState())
    }
}
