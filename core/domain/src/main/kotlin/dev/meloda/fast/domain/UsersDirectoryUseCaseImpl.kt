package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.data.api.users.UsersRepository
import dev.meloda.fast.data.mapToState
import dev.meloda.fast.model.api.domain.VkSubscriptions
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

class UsersDirectoryUseCaseImpl(private val repository: UsersRepository) : UsersDirectoryUseCase {
    override fun search(query: String, count: Int, offset: Int, online: Boolean?, hasPhoto: Boolean?, sort: Int, cityId: Long?, countryId: Long?): Flow<State<List<VkUser>>> = flow {
        emit(State.Loading)
        emit(repository.search(query, count, offset, online, hasPhoto, sort, cityId, countryId).mapToState())
    }

    override fun getSubscriptions(userId: Long?, count: Int, offset: Int): Flow<State<VkSubscriptions>> = flow {
        emit(State.Loading)
        emit(repository.getSubscriptions(userId, count, offset).mapToState())
    }
}
