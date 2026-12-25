package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.model.api.domain.VkSubscriptions
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.Flow

interface UsersDirectoryUseCase {
    fun search(query: String, count: Int = 30, offset: Int = 0, online: Boolean? = null, hasPhoto: Boolean? = null, sort: Int = 0, cityId: Long? = null, countryId: Long? = null): Flow<State<List<VkUser>>>
    fun getSubscriptions(userId: Long? = null, count: Int = 100, offset: Int = 0): Flow<State<VkSubscriptions>>
}
