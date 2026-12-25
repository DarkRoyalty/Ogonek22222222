package dev.meloda.fast.data.api.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.network.RestApiErrorDomain

interface GroupsRepository {
    suspend fun getByIds(groupIds: List<String>): ApiResult<List<VkGroupDomain>, RestApiErrorDomain>
    suspend fun getMembers(groupId: Long, count: Int, offset: Int): ApiResult<List<VkUser>, RestApiErrorDomain>
    suspend fun isMember(groupId: Long, userId: Long): ApiResult<Boolean, RestApiErrorDomain>
    suspend fun join(groupId: Long): ApiResult<Int, RestApiErrorDomain>
    suspend fun leave(groupId: Long): ApiResult<Int, RestApiErrorDomain>
    suspend fun search(query: String, count: Int, offset: Int, type: String?, cityId: Long? = null, countryId: Long? = null): ApiResult<List<VkGroupDomain>, RestApiErrorDomain>
}
