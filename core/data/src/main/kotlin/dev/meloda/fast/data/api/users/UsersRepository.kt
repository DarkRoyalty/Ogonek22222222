package dev.meloda.fast.data.api.users

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.api.domain.VkSubscriptions
import dev.meloda.fast.network.RestApiErrorDomain

interface UsersRepository {

    suspend fun get(
        userIds: List<Long>?,
        fields: String?,
        nomCase: String?
    ): ApiResult<List<VkUser>, RestApiErrorDomain>

    suspend fun search(query: String, count: Int, offset: Int, online: Boolean?, hasPhoto: Boolean?, sort: Int, cityId: Long?, countryId: Long?): ApiResult<List<VkUser>, RestApiErrorDomain>

    suspend fun getSubscriptions(userId: Long?, count: Int, offset: Int): ApiResult<VkSubscriptions, RestApiErrorDomain>

    suspend fun getLocalUsers(userIds: List<Long>): List<VkUser>

    suspend fun storeUsers(users: List<VkUser>)
}
