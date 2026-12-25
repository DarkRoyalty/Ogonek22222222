package dev.meloda.fast.data.api.friends

import com.slack.eithernet.ApiResult
import com.slack.eithernet.successOrElse
import dev.meloda.fast.common.VkConstants
import dev.meloda.fast.data.VkMemoryCache
import dev.meloda.fast.data.AccountOwnedEntityCache
import dev.meloda.fast.model.FriendsInfo
import dev.meloda.fast.model.FriendStatus
import dev.meloda.fast.model.api.data.VkContactData
import dev.meloda.fast.model.api.data.VkUserData
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.api.requests.GetFriendsRequest
import dev.meloda.fast.model.api.requests.GetOnlineFriendsRequest
import dev.meloda.fast.model.api.requests.FriendsAreFriendsRequest
import dev.meloda.fast.model.api.requests.FriendsGetMutualRequest
import dev.meloda.fast.model.api.requests.FriendsGetRequestsRequest
import dev.meloda.fast.model.api.requests.FriendsGetSuggestionsRequest
import dev.meloda.fast.model.api.requests.FriendsAddRequest
import dev.meloda.fast.model.api.requests.FriendsDeleteRequest
import dev.meloda.fast.model.api.responses.FriendsDeleteResponse
import dev.meloda.fast.model.api.requests.UsersGetFollowersRequest
import dev.meloda.fast.model.api.data.FriendStatusData
import dev.meloda.fast.network.AccountRequestContext
import dev.meloda.fast.network.RestApiErrorDomain
import dev.meloda.fast.network.mapApiDefault
import dev.meloda.fast.network.mapApiResult
import dev.meloda.fast.network.service.friends.FriendsService
import dev.meloda.fast.network.service.users.UsersService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class FriendsRepositoryImpl(
    private val service: FriendsService,
    private val usersService: UsersService,
    private val entityCache: AccountOwnedEntityCache
) : FriendsRepository {
    override suspend fun getAllFriends(order: String, count: Int?, offset: Int?): ApiResult<FriendsInfo, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val friends = async { getFriends(order, count, offset) }.await().successOrElse { return@withContext it }
        val onlineFriends = async { getOnlineFriends(count, offset) }.await().successOrElse { return@withContext it }
        ApiResult.success(FriendsInfo(friends, onlineFriends))
    }

    override suspend fun getFriends(order: String, count: Int?, offset: Int?): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val requestModel = GetFriendsRequest(order, count, offset, VkConstants.USER_FIELDS, true)
        AccountRequestContext.withAccount(accountCache.accountId) { service.getFriends(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                val response = apiResponse.requireResponse()
                val users = response.items.map(VkUserData::mapToDomain)
                val contactsList = response.contacts.orEmpty().map(VkContactData::mapToDomain)
                VkMemoryCache.appendUsers(accountCache.accountId, users)
                VkMemoryCache.appendContacts(accountCache.accountId, contactsList)
                users
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun getOnlineFriends(count: Int?, offset: Int?): ApiResult<List<Long>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = GetOnlineFriendsRequest("hints", count, offset)
        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { service.getOnlineFriends(requestModel.map) }.mapApiDefault()
    }

    override suspend fun getFollowers(userId: Long?, count: Int, offset: Int): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val request = UsersGetFollowersRequest(userId, count, offset, VkConstants.USER_FIELDS)
        AccountRequestContext.withAccount(accountCache.accountId) { usersService.getFollowers(request.map) }.mapApiResult(
            successMapper = { apiResponse ->
                val users = apiResponse.requireResponse().items.map(VkUserData::mapToDomain)
                launch(Dispatchers.IO) { accountCache.storeUsers(users) }
                VkMemoryCache.appendUsers(accountCache.accountId, users)
                users
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun areFriends(userIds: List<Long>): ApiResult<List<FriendStatus>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = FriendsAreFriendsRequest(userIds)
        AccountRequestContext.withAccount(accountId) { service.areFriends(request.map) }.mapApiResult(
            successMapper = { apiResponse -> apiResponse.requireResponse().map(FriendStatusData::mapToDomain) },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun getMutual(sourceUid: Long, targetUid: Long, count: Int, offset: Int): ApiResult<List<Long>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = FriendsGetMutualRequest(sourceUid, targetUid, count = count, offset = offset)
        AccountRequestContext.withAccount(accountId) { service.getMutual(request.map) }.mapApiDefault()
    }

    override suspend fun getRequests(count: Int, offset: Int, outgoing: Boolean): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val request = FriendsGetRequestsRequest(count, offset, outgoing, VkConstants.USER_FIELDS)
        AccountRequestContext.withAccount(accountCache.accountId) { service.getRequests(request.map) }.mapApiResult(
            successMapper = { response ->
                val users = response.requireResponse().items.map(VkUserData::mapToDomain)
                launch(Dispatchers.IO) { accountCache.storeUsers(users) }
                VkMemoryCache.appendUsers(accountCache.accountId, users)
                users
            }, errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun getSuggestions(count: Int, offset: Int, filter: String?): ApiResult<List<VkUser>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val request = FriendsGetSuggestionsRequest(count, offset, filter, VkConstants.USER_FIELDS)
        AccountRequestContext.withAccount(accountCache.accountId) { service.getSuggestions(request.map) }.mapApiResult(
            successMapper = { response ->
                val users = response.requireResponse().items.map(VkUserData::mapToDomain)
                launch(Dispatchers.IO) { accountCache.storeUsers(users) }
                VkMemoryCache.appendUsers(accountCache.accountId, users)
                users
            }, errorMapper = { error -> error?.toDomain() }
        )
    }


    override suspend fun addFriend(userId: Long, text: String?): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = FriendsAddRequest(userId, text)
        AccountRequestContext.withAccount(accountId) { service.add(request.map) }.mapApiDefault()
    }

    override suspend fun deleteFriend(userId: Long): ApiResult<FriendsDeleteResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountId = entityCache.bindToActiveAccount().accountId
        val request = FriendsDeleteRequest(userId)
        AccountRequestContext.withAccount(accountId) { service.delete(request.map) }.mapApiResult(
            successMapper = { response -> response.requireResponse() },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun storeUsers(users: List<VkUser>) = withContext(Dispatchers.IO) {
        entityCache.storeUsers(users)
    }
}
