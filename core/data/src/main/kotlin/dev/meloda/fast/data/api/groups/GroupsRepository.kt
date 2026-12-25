package dev.meloda.fast.data.api.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.network.RestApiErrorDomain

interface GroupsRepository {
    suspend fun getMyGroups(
        count: Int = 100,
        offset: Int = 0
    ): ApiResult<List<VkGroupDomain>, RestApiErrorDomain>
}
