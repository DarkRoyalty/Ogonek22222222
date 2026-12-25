package dev.meloda.fast.data

import dev.meloda.fast.database.dao.AccountVkConvoDao
import dev.meloda.fast.database.dao.AccountVkGroupDao
import dev.meloda.fast.database.dao.AccountVkMessageDao
import dev.meloda.fast.database.dao.AccountVkUserDao
import dev.meloda.fast.model.api.domain.VkConvo
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkMessage
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.database.asAccountEntity
import dev.meloda.fast.model.database.asExternalModel

/**
 * Typed persistence boundary for native feature caches.
 * Every write and read is bound to the active native account; legacy shared
 * tables are intentionally not used by this facade.
 */
class AccountOwnedEntityCache(
    private val sessionContext: AccountSessionContext,
    private val convoDao: AccountVkConvoDao,
    private val messageDao: AccountVkMessageDao,
    private val userDao: AccountVkUserDao,
    private val groupDao: AccountVkGroupDao
) {
    suspend fun storeConvos(values: List<VkConvo>) {
        val accountId = activeAccountId()
        if (values.isNotEmpty()) convoDao.upsertAll(values.map { it.asAccountEntity(accountId) })
    }

    suspend fun storeMessages(values: List<VkMessage>) {
        val accountId = activeAccountId()
        if (values.isNotEmpty()) messageDao.upsertAll(values.map { it.asAccountEntity(accountId) })
    }

    suspend fun storeUsers(values: List<VkUser>) {
        val accountId = activeAccountId()
        if (values.isNotEmpty()) userDao.upsertAll(values.map { it.asAccountEntity(accountId) })
    }

    suspend fun storeGroups(values: List<VkGroupDomain>) {
        val accountId = activeAccountId()
        if (values.isNotEmpty()) groupDao.upsertAll(values.map { it.asAccountEntity(accountId) })
    }

    suspend fun getUsers(ids: List<Long>): List<VkUser> {
        if (ids.isEmpty()) return emptyList()
        val accountId = activeAccountId()
        return userDao.getByIds(accountId, ids).map { it.asExternalModel() }
    }

    private fun activeAccountId(): Long =
        sessionContext.activeAccountId.takeIf { it > 0L }
            ?: error("Cannot access native entity cache without an active account")
}
