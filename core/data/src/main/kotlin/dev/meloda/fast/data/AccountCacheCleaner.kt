package dev.meloda.fast.data

import dev.meloda.fast.database.dao.AccountScopedCacheDao
import dev.meloda.fast.database.dao.AccountVkConvoDao
import dev.meloda.fast.database.dao.AccountVkMessageDao
import dev.meloda.fast.database.dao.AccountVkUserDao
import dev.meloda.fast.database.dao.AccountVkGroupDao
import dev.meloda.fast.database.dao.ConvoDao
import dev.meloda.fast.database.dao.GroupDao
import dev.meloda.fast.database.dao.MessageDao
import dev.meloda.fast.database.dao.UserDao
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Removes legacy shared cache rows to prevent cross-account display while the
 * legacy tables are being migrated. Account-partitioned persistent rows are
 * retained during switching and removed only when that account is logged out.
 */
class AccountCacheCleaner(
    private val convoDao: ConvoDao,
    private val messageDao: MessageDao,
    private val userDao: UserDao,
    private val groupDao: GroupDao,
    private val accountScopedCacheDao: AccountScopedCacheDao,
    private val accountVkConvoDao: AccountVkConvoDao,
    private val accountVkMessageDao: AccountVkMessageDao,
    private val accountVkUserDao: AccountVkUserDao,
    private val accountVkGroupDao: AccountVkGroupDao
) {
    suspend fun clearForAccountSwitch(previousAccountId: Long?) = withContext(Dispatchers.IO) {
        clearLegacyTables()
        if (previousAccountId != null && previousAccountId > 0L) {
            VkMemoryCache.clearAccount(previousAccountId)
        } else {
            VkMemoryCache.clear()
        }
    }

    suspend fun clearAll(accountId: Long? = null) = withContext(Dispatchers.IO) {
        clearLegacyTables()
        if (accountId != null && accountId > 0L) {
            accountScopedCacheDao.clearAccount(accountId)
            accountVkConvoDao.clearAccount(accountId)
            accountVkMessageDao.clearAccount(accountId)
            accountVkUserDao.clearAccount(accountId)
            accountVkGroupDao.clearAccount(accountId)
            VkMemoryCache.clearAccount(accountId)
        } else {
            VkMemoryCache.clear()
        }
    }

    private suspend fun clearLegacyTables() {
        convoDao.clearAll()
        messageDao.clearAll()
        userDao.clearAll()
        groupDao.clearAll()
    }
}
