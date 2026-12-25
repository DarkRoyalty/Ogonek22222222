package dev.meloda.fast.data.api.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.requests.GetGroupsRequest
import dev.meloda.fast.model.api.requests.SearchGroupsRequest
import dev.meloda.fast.model.api.requests.GroupMembershipRequest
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

    override suspend fun searchGroups(
        query: String,
        count: Int,
        offset: Int
    ): ApiResult<List<VkGroupDomain>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val request = SearchGroupsRequest(
            query = query,
            count = count,
            offset = offset
        )
        service.searchGroups(request.map).mapApiResult(
            successMapper = { response ->
                response.requireResponse().items.map { it.mapToDomain() }
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun joinGroup(groupId: Long): ApiResult<Int, RestApiErrorDomain> =
        withContext(Dispatchers.IO) {
            service.joinGroup(GroupMembershipRequest(groupId).map).mapApiResult(
                successMapper = { response -> response.requireResponse() },
                errorMapper = { error -> error?.toDomain() }
            )
        }

    override suspend fun leaveGroup(groupId: Long): ApiResult<Int, RestApiErrorDomain> =
        withContext(Dispatchers.IO) {
            service.leaveGroup(GroupMembershipRequest(groupId).map).mapApiResult(
                successMapper = { response -> response.requireResponse() },
                errorMapper = { error -> error?.toDomain() }
            )
        }
}
