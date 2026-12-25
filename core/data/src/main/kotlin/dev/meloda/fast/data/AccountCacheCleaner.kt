package dev.meloda.fast.data

import dev.meloda.fast.database.dao.AccountScopedCacheDao
import dev.meloda.fast.database.dao.ConvoDao
import dev.meloda.fast.database.dao.GroupDao
import dev.meloda.fast.database.dao.MessageDao
import dev.meloda.fast.database.dao.UserDao
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Clears legacy shared Room tables until their feature repositories are moved
 * to account-keyed rows. New account-scoped cache data is only cleared for the
 * requested account, so switching accounts never erases another account's
 * isolated cache.
 */
class AccountCacheCleaner(
    private val convoDao: ConvoDao,
    private val messageDao: MessageDao,
    private val userDao: UserDao,
    private val groupDao: GroupDao,
    private val accountScopedCacheDao: AccountScopedCacheDao
) {
    suspend fun clearAll(accountId: Long? = null) = withContext(Dispatchers.IO) {
        // Legacy tables have no account key yet. Keep the existing safety
        // behavior until their rows and DAOs are migrated.
        convoDao.clearAll()
        messageDao.clearAll()
        userDao.clearAll()
        groupDao.clearAll()

        if (accountId != null && accountId > 0L) {
            accountScopedCacheDao.clearAccount(accountId)
            VkMemoryCache.clearAccount(accountId)
        } else {
            VkMemoryCache.clear()
        }
    }
}
