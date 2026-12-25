package dev.meloda.fast.data.api.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.common.VkConstants
import dev.meloda.fast.data.AccountOwnedEntityCache
import dev.meloda.fast.data.VkMemoryCache
import dev.meloda.fast.model.api.data.VkUserData
import dev.meloda.fast.model.api.requests.GroupsGetByIdRequest
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.api.requests.GroupsGetMembersRequest
import dev.meloda.fast.model.api.requests.GroupsIsMemberRequest
import dev.meloda.fast.model.api.requests.GroupsSearchRequest
import dev.meloda.fast.model.api.requests.GroupsJoinRequest
import dev.meloda.fast.model.api.requests.GroupsLeaveRequest
import dev.meloda.fast.network.mapApiDefault
import dev.meloda.fast.network.AccountRequestContext
import dev.meloda.fast.network.RestApiErrorDomain
import dev.meloda.fast.network.mapApiResult
import dev.meloda.fast.network.service.groups.GroupsService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class GroupsRepositoryImpl(
    private val service: GroupsService,
    private val entityCache: AccountOwnedEntityCache
) : GroupsRepository {

    override suspend fun getByIds(groupIds: List<String>): ApiResult<List<VkGroupDomain>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = GroupsGetByIdRequest(groupIds, "members_count,verified,description")
        AccountRequestContext.withAccount(accountId) { service.getById(request.map) }.mapApiResult(
            successMapper = { response -> response.requireResponse().map { it.mapToDomain() } },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun getMembers(
        groupId: Long,
        count: Int,
        offset: Int
    ): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val request = GroupsGetMembersRequest(
            groupId = groupId,
            count = count,
            offset = offset,
            fields = VkConstants.USER_FIELDS
        )
        AccountRequestContext.withAccount(accountCache.accountId) { service.getMembers(request.map) }.mapApiResult(
            successMapper = { response ->
                val users = response.requireResponse().items.map(VkUserData::mapToDomain)
                launch(Dispatchers.IO) { accountCache.storeUsers(users) }
                VkMemoryCache.appendUsers(accountCache.accountId, users)
                users
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun isMember(groupId: Long, userId: Long): ApiResult<Boolean, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = GroupsIsMemberRequest(groupId = groupId, userId = userId)
        AccountRequestContext.withAccount(accountId) { service.isMember(request.map) }.mapApiResult(
            successMapper = { response -> response.requireResponse() == 1 },
            errorMapper = { error -> error?.toDomain() }
        )
    }


    override suspend fun join(groupId: Long): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = GroupsJoinRequest(groupId)
        AccountRequestContext.withAccount(accountId) { service.join(request.map) }.mapApiDefault()
    }

    override suspend fun leave(groupId: Long): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = GroupsLeaveRequest(groupId)
        AccountRequestContext.withAccount(accountId) { service.leave(request.map) }.mapApiDefault()
    }

    override suspend fun search(
        query: String,
        count: Int,
        offset: Int,
        type: String?,
        cityId: Long?,
        countryId: Long?
    ): ApiResult<List<VkGroupDomain>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = GroupsSearchRequest(query = query, count = count, offset = offset, type = type, cityId = cityId, countryId = countryId)
        AccountRequestContext.withAccount(accountId) { service.search(request.map) }.mapApiResult(
            successMapper = { response ->
                response.requireResponse().items.map { it.mapToDomain() }
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }
}
