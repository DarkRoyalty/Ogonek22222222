package dev.meloda.fast.data.api.users

import com.slack.eithernet.ApiResult
import dev.meloda.fast.data.VkMemoryCache
import dev.meloda.fast.data.AccountOwnedEntityCache
import dev.meloda.fast.model.api.data.VkUserData
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.api.requests.UsersGetRequest
import dev.meloda.fast.model.api.requests.UsersSearchRequest
import dev.meloda.fast.model.api.requests.UsersGetSubscriptionsRequest
import dev.meloda.fast.model.api.domain.VkSubscriptions
import dev.meloda.fast.network.AccountRequestContext
import dev.meloda.fast.network.RestApiErrorDomain
import dev.meloda.fast.network.mapApiResult
import dev.meloda.fast.network.service.users.UsersService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class UsersRepositoryImpl(
    private val service: UsersService,
    private val entityCache: AccountOwnedEntityCache
) : UsersRepository {

    override suspend fun get(
        userIds: List<Long>?,
        fields: String?,
        nomCase: String?
    ): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val requestModel = UsersGetRequest(
            userIds = userIds,
            fields = fields,
            nomCase = nomCase
        )

        AccountRequestContext.withAccount(accountCache.accountId) { service.get(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                val response = apiResponse.requireResponse()

                val users = response.map(VkUserData::mapToDomain)

                launch(Dispatchers.IO) {
                    accountCache.storeUsers(users)
                }

                VkMemoryCache.appendUsers(accountCache.accountId, users)

                users
            },
            errorMapper = { error ->
                error?.toDomain()
            }
        )
    }

    override suspend fun search(
        query: String,
        count: Int,
        offset: Int,
        online: Boolean?,
        hasPhoto: Boolean?,
        sort: Int,
        cityId: Long?,
        countryId: Long?
    ): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val request = UsersSearchRequest(
            query = query,
            count = count,
            offset = offset,
            fields = dev.meloda.fast.common.VkConstants.USER_FIELDS,
            online = online,
            hasPhoto = hasPhoto,
            sort = sort,
            cityId = cityId,
            countryId = countryId
        )
        AccountRequestContext.withAccount(accountCache.accountId) { service.search(request.map) }.mapApiResult(
            successMapper = { response ->
                val users = response.requireResponse().items.map(VkUserData::mapToDomain)
                launch(Dispatchers.IO) { accountCache.storeUsers(users) }
                VkMemoryCache.appendUsers(accountCache.accountId, users)
                users
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun getSubscriptions(
        userId: Long?,
        count: Int,
        offset: Int
    ): ApiResult<VkSubscriptions, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = UsersGetSubscriptionsRequest(
            userId = userId,
            count = count,
            offset = offset,
            fields = dev.meloda.fast.common.VkConstants.USER_FIELDS
        )
        AccountRequestContext.withAccount(accountId) { service.getSubscriptions(request.map) }.mapApiResult(
            successMapper = { response ->
                val data = response.requireResponse()
                VkSubscriptions(
                    userIds = data.users?.items.orEmpty(),
                    groupIds = data.groups?.items.orEmpty(),
                    usersCount = data.users?.count ?: 0,
                    groupsCount = data.groups?.count ?: 0
                )
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun getLocalUsers(
        userIds: List<Long>
    ): List<VkUser> = withContext(Dispatchers.IO) {
        entityCache.getUsers(userIds)
    }

    override suspend fun storeUsers(users: List<VkUser>) {
        entityCache.storeUsers(users)
    }
}
