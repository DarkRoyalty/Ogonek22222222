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
import dev.meloda.fast.network.AccountRequestContext
import kotlin.math.abs

/**
 * Typed persistence boundary for native feature caches.
 * Each operation is serialized against account lifecycle transitions, so its
 * account check and Room operation form one critical section.
 */
class AccountOwnedEntityCache(
    private val sessionContext: AccountSessionContext,
    private val lifecycleCoordinator: AccountLifecycleCoordinator,
    private val convoDao: AccountVkConvoDao,
    private val messageDao: AccountVkMessageDao,
    private val userDao: AccountVkUserDao,
    private val groupDao: AccountVkGroupDao
) {
    fun bindToActiveAccount(): AccountScope = AccountScope(activeAccountId())
    fun bindToAccount(accountId: Long): AccountScope {
        require(accountId > 0L) { "accountId must be positive" }
        return AccountScope(accountId)
    }

    suspend fun storeConvos(values: List<VkConvo>) = bindToActiveAccount().storeConvos(values)
    suspend fun storeMessages(values: List<VkMessage>) = bindToActiveAccount().storeMessages(values)
    suspend fun storeUsers(values: List<VkUser>) = bindToActiveAccount().storeUsers(values)
    suspend fun storeGroups(values: List<VkGroupDomain>) = bindToActiveAccount().storeGroups(values)
    suspend fun getUsers(ids: List<Long>): List<VkUser> = bindToActiveAccount().getUsers(ids)
    suspend fun getConvos(limit: Int, offset: Int = 0): List<VkConvo> = bindToActiveAccount().getConvos(limit, offset)
    suspend fun getConvosByIds(ids: List<Long>): List<VkConvo> = bindToActiveAccount().getConvosByIds(ids)
    suspend fun getMessages(peerId: Long, limit: Int, offset: Int = 0): List<VkMessage> = bindToActiveAccount().getMessages(peerId, limit, offset)
    suspend fun updateReadIncoming(peerId: Long, cmId: Long, unreadCount: Int) = bindToActiveAccount().updateReadIncoming(peerId, cmId, unreadCount)
    suspend fun updateReadOutgoing(peerId: Long, cmId: Long, unreadCount: Int) = bindToActiveAccount().updateReadOutgoing(peerId, cmId, unreadCount)
    suspend fun updateArchived(peerId: Long, archived: Boolean) = bindToActiveAccount().updateArchived(peerId, archived)
    suspend fun updateMessageDeleted(peerId: Long, cmId: Long, deleted: Boolean) = bindToActiveAccount().updateMessageDeleted(peerId, cmId, deleted)
    suspend fun updateMessageImportant(peerId: Long, cmId: Long, important: Boolean) = bindToActiveAccount().updateMessageImportant(peerId, cmId, important)
    suspend fun updateMessageSpam(peerId: Long, cmId: Long, spam: Boolean) = bindToActiveAccount().updateMessageSpam(peerId, cmId, spam)

    inner class AccountScope internal constructor(val accountId: Long) {
        suspend fun storeConvos(values: List<VkConvo>) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                if (values.isNotEmpty()) convoDao.upsertAll(values.map { it.asAccountEntity(accountId) })
            }
        }

        suspend fun storeMessage(value: VkMessage) = storeMessages(listOf(value))

        suspend fun isActive(): Boolean = lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) { true } ?: false

        suspend fun updateLastCmId(peerId: Long, cmId: Long) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) { convoDao.updateLastCmId(accountId, peerId, cmId) }
        }

        suspend fun updateMajorId(peerId: Long, majorId: Int) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) { convoDao.updateMajorId(accountId, peerId, majorId) }
        }

        suspend fun updateMinorId(peerId: Long, minorId: Int) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) { convoDao.updateMinorId(accountId, peerId, minorId) }
        }

        suspend fun storeMessages(values: List<VkMessage>) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                if (values.isNotEmpty()) messageDao.upsertAll(values.map { it.asAccountEntity(accountId) })
            }
        }

        suspend fun storeUsers(values: List<VkUser>) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                if (values.isNotEmpty()) userDao.upsertAll(values.map { it.asAccountEntity(accountId) })
            }
        }

        suspend fun storeGroups(values: List<VkGroupDomain>) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                if (values.isNotEmpty()) groupDao.upsertAll(values.map { it.asAccountEntity(accountId) })
            }
        }

        suspend fun updateReadIncoming(peerId: Long, cmId: Long, unreadCount: Int) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                convoDao.updateReadIncoming(accountId, peerId, cmId, unreadCount.coerceAtLeast(0))
            }
        }

        suspend fun updateReadOutgoing(peerId: Long, cmId: Long, unreadCount: Int) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                convoDao.updateReadOutgoing(accountId, peerId, cmId, unreadCount.coerceAtLeast(0))
            }
        }

        suspend fun updateArchived(peerId: Long, archived: Boolean) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                convoDao.updateArchived(accountId, peerId, archived)
            }
        }

        suspend fun updateMessageDeleted(peerId: Long, cmId: Long, deleted: Boolean) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                messageDao.updateDeleted(accountId, peerId, cmId, deleted)
            }
        }

        suspend fun updateMessageImportant(peerId: Long, cmId: Long, important: Boolean) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                messageDao.updateImportant(accountId, peerId, cmId, important)
            }
        }

        suspend fun updateMessageSpam(peerId: Long, cmId: Long, spam: Boolean) {
            lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                messageDao.updateSpam(accountId, peerId, cmId, spam)
            }
        }

        suspend fun getConvos(limit: Int, offset: Int = 0): List<VkConvo> {
            require(limit >= 0 && offset >= 0)
            return lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                val convos = convoDao.getPage(accountId, limit, offset).map { it.asExternalModel() }
                enrichConvos(convos)
            } ?: emptyList()
        }

        suspend fun getConvosByIds(ids: List<Long>): List<VkConvo> {
            if (ids.isEmpty()) return emptyList()
            return lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                val convos = convoDao.getByIds(accountId, ids).map { it.asExternalModel() }
                enrichConvos(convos)
            } ?: emptyList()
        }

        suspend fun getMessages(peerId: Long, limit: Int, offset: Int = 0): List<VkMessage> {
            require(limit >= 0 && offset >= 0)
            return lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                val messages = messageDao.getHistoryPage(accountId, peerId, limit, offset).map { it.asExternalModel() }
                val userIds = messages.flatMap { listOfNotNull(it.fromId.takeIf { id -> id > 0L }, it.actionMemberId?.takeIf { id -> id > 0L }) }.distinct()
                val groupIds = messages.flatMap { listOfNotNull(it.fromId.takeIf { id -> id < 0L }?.let(::abs), it.actionMemberId?.takeIf { id -> id < 0L }?.let(::abs)) }.distinct()
                val users = userDao.getByIds(accountId, userIds).map { it.asExternalModel() }.associateBy { it.id }
                val groups = groupDao.getByIds(accountId, groupIds).map { it.asExternalModel() }.associateBy { it.id }
                VkMemoryCache.appendUsers(accountId, users.values.toList())
                VkMemoryCache.appendGroups(accountId, groups.values.toList())
                val enrichedMessages = messages.map { message ->
                    message.copy(
                        user = users[message.fromId],
                        group = groups[abs(message.fromId)],
                        actionUser = message.actionMemberId?.let(users::get),
                        actionGroup = message.actionMemberId?.let { groups[abs(it)] }
                    )
                }
                VkMemoryCache.appendMessages(accountId, enrichedMessages)
                enrichedMessages
            } ?: emptyList()
        }

        suspend fun getUsers(ids: List<Long>): List<VkUser> {
            if (ids.isEmpty()) return emptyList()
            return lifecycleCoordinator.withAccountAccess(accountId, ::isStillActive) {
                userDao.getByIds(accountId, ids).map { it.asExternalModel() }
            } ?: emptyList()
        }

        private suspend fun enrichConvos(convos: List<VkConvo>): List<VkConvo> {
            if (convos.isEmpty()) return emptyList()
            val lastMessageIds = convos.mapNotNull { it.lastMessageId }.distinct()
            val lastMessages = if (lastMessageIds.isEmpty()) emptyList() else {
                messageDao.getByIds(accountId, lastMessageIds).map { it.asExternalModel() }
            }
            val userIds = (
                convos.mapNotNull { it.id.takeIf { id -> id > 0L } } +
                    lastMessages.flatMap { listOfNotNull(it.fromId.takeIf { id -> id > 0L }, it.actionMemberId?.takeIf { id -> id > 0L }) }
                ).distinct()
            val groupIds = (
                convos.mapNotNull { it.id.takeIf { id -> id < 0L }?.let(::abs) } +
                    lastMessages.flatMap { listOfNotNull(it.fromId.takeIf { id -> id < 0L }?.let(::abs), it.actionMemberId?.takeIf { id -> id < 0L }?.let(::abs)) }
                ).distinct()
            val users = userDao.getByIds(accountId, userIds).map { it.asExternalModel() }.associateBy { it.id }
            val groups = groupDao.getByIds(accountId, groupIds).map { it.asExternalModel() }.associateBy { it.id }
            VkMemoryCache.appendUsers(accountId, users.values.toList())
            VkMemoryCache.appendGroups(accountId, groups.values.toList())
            val enrichedMessages = lastMessages.map { message ->
                message.copy(
                    user = users[message.fromId],
                    group = groups[abs(message.fromId)],
                    actionUser = message.actionMemberId?.let(users::get),
                    actionGroup = message.actionMemberId?.let { groups[abs(it)] }
                )
            }
            VkMemoryCache.appendMessages(accountId, enrichedMessages)
            val messagesById = enrichedMessages.associateBy { it.id }
            val enrichedConvos = convos.map { convo ->
                convo.copy(
                    user = users[convo.id],
                    group = groups[abs(convo.id)],
                    lastMessage = convo.lastMessageId?.let(messagesById::get)
                )
            }
            VkMemoryCache.appendConvos(accountId, enrichedConvos)
            return enrichedConvos
        }

        private fun isStillActive(): Boolean = sessionContext.activeAccountId == accountId
    }

    private fun activeAccountId(): Long =
        (AccountRequestContext.currentAccountId() ?: sessionContext.activeAccountId)
            .takeIf { it > 0L }
            ?: error("Cannot access native entity cache without an active account")
}
