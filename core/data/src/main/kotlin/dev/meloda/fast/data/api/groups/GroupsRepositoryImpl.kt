package dev.meloda.fast.data.api.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.requests.GetGroupsRequest
import dev.meloda.fast.network.RestApiErrorDomain
import dev.meloda.fast.network.mapApiResult
import dev.meloda.fast.network.service.groups.GroupsService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class GroupsRepositoryImpl(
    private val service: GroupsService
) : GroupsRepository {
    override suspend fun getMyGroups(
        count: Int,
        offset: Int
    ): ApiResult<List<VkGroupDomain>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val request = GetGroupsRequest(
            count = count.coerceIn(1, 1000),
            offset = offset.coerceAtLeast(0)
        )
        service.getGroups(request.map).mapApiResult(
            successMapper = { response ->
                response.requireResponse().items.map { it.mapToDomain() }
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }
}
