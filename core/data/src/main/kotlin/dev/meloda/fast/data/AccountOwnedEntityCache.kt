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
 * A request binds once to its initiating account; a late response from an old
 * account is discarded instead of being written into the newly active account.
 */
class AccountOwnedEntityCache(
    private val sessionContext: AccountSessionContext,
    private val convoDao: AccountVkConvoDao,
    private val messageDao: AccountVkMessageDao,
    private val userDao: AccountVkUserDao,
    private val groupDao: AccountVkGroupDao
) {
    fun bindToActiveAccount(): AccountScope = AccountScope(activeAccountId())

    suspend fun storeConvos(values: List<VkConvo>) = bindToActiveAccount().storeConvos(values)
    suspend fun storeMessages(values: List<VkMessage>) = bindToActiveAccount().storeMessages(values)
    suspend fun storeUsers(values: List<VkUser>) = bindToActiveAccount().storeUsers(values)
    suspend fun storeGroups(values: List<VkGroupDomain>) = bindToActiveAccount().storeGroups(values)
    suspend fun getUsers(ids: List<Long>): List<VkUser> = bindToActiveAccount().getUsers(ids)
    suspend fun getConvos(limit: Int, offset: Int = 0): List<VkConvo> = bindToActiveAccount().getConvos(limit, offset)
    suspend fun getConvosByIds(ids: List<Long>): List<VkConvo> = bindToActiveAccount().getConvosByIds(ids)
    suspend fun getMessages(peerId: Long, limit: Int, offset: Int = 0): List<VkMessage> = bindToActiveAccount().getMessages(peerId, limit, offset)

    inner class AccountScope internal constructor(private val accountId: Long) {
        suspend fun storeConvos(values: List<VkConvo>) {
            if (isStillActive() && values.isNotEmpty()) convoDao.upsertAll(values.map { it.asAccountEntity(accountId) })
        }

        suspend fun storeMessages(values: List<VkMessage>) {
            if (isStillActive() && values.isNotEmpty()) messageDao.upsertAll(values.map { it.asAccountEntity(accountId) })
        }

        suspend fun storeUsers(values: List<VkUser>) {
            if (isStillActive() && values.isNotEmpty()) userDao.upsertAll(values.map { it.asAccountEntity(accountId) })
        }

        suspend fun storeGroups(values: List<VkGroupDomain>) {
            if (isStillActive() && values.isNotEmpty()) groupDao.upsertAll(values.map { it.asAccountEntity(accountId) })
        }

        suspend fun getConvos(limit: Int, offset: Int = 0): List<VkConvo> {
            require(limit >= 0 && offset >= 0)
            if (!isStillActive()) return emptyList()
            return convoDao.getPage(accountId, limit, offset).map { it.asExternalModel() }
        }

        suspend fun getConvosByIds(ids: List<Long>): List<VkConvo> {
            if (ids.isEmpty() || !isStillActive()) return emptyList()
            return convoDao.getByIds(accountId, ids).map { it.asExternalModel() }
        }

        suspend fun getMessages(peerId: Long, limit: Int, offset: Int = 0): List<VkMessage> {
            require(limit >= 0 && offset >= 0)
            if (!isStillActive()) return emptyList()
            return messageDao.getHistoryPage(accountId, peerId, limit, offset).map { it.asExternalModel() }
        }

        suspend fun getUsers(ids: List<Long>): List<VkUser> {
            if (ids.isEmpty() || !isStillActive()) return emptyList()
            return userDao.getByIds(accountId, ids).map { it.asExternalModel() }
        }

        private fun isStillActive(): Boolean = sessionContext.activeAccountId == accountId
    }

    private fun activeAccountId(): Long =
        sessionContext.activeAccountId.takeIf { it > 0L }
            ?: error("Cannot access native entity cache without an active account")
}
