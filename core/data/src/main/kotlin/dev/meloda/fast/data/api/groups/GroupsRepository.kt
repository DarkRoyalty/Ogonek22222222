package dev.meloda.fast.data.api.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.network.RestApiErrorDomain

interface GroupsRepository {
    suspend fun getMyGroups(
        count: Int = 100,
        offset: Int = 0
    ): ApiResult<List<VkGroupDomain>, RestApiErrorDomain>

    suspend fun searchGroups(
        query: String,
        count: Int = 50,
        offset: Int = 0
    ): ApiResult<List<VkGroupDomain>, RestApiErrorDomain>

    suspend fun joinGroup(groupId: Long): ApiResult<Int, RestApiErrorDomain>

    suspend fun leaveGroup(groupId: Long): ApiResult<Int, RestApiErrorDomain>
}
