package dev.meloda.fast.domain

import dev.meloda.fast.data.State
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkUser
import kotlinx.coroutines.flow.Flow

interface GroupsUseCase {
    fun getByIds(groupIds: List<String>): Flow<State<List<VkGroupDomain>>>
    fun getMembers(groupId: Long, count: Int = 100, offset: Int = 0): Flow<State<List<VkUser>>>
    fun isMember(groupId: Long, userId: Long): Flow<State<Boolean>>
    fun join(groupId: Long): Flow<State<Int>>
    fun leave(groupId: Long): Flow<State<Int>>
    fun search(query: String, count: Int = 30, offset: Int = 0, type: String? = null, cityId: Long? = null, countryId: Long? = null): Flow<State<List<VkGroupDomain>>>
}
