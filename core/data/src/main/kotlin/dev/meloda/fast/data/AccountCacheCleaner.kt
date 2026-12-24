package dev.meloda.fast.data

import dev.meloda.fast.database.dao.ConvoDao
import dev.meloda.fast.database.dao.GroupDao
import dev.meloda.fast.database.dao.MessageDao
import dev.meloda.fast.database.dao.UserDao
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * The current Room message/profile cache is shared between accounts.
 * Until its schema is keyed by account ID, clear it at every account boundary
 * to prevent one account's conversations from appearing under another account.
 */
class AccountCacheCleaner(
    private val convoDao: ConvoDao,
    private val messageDao: MessageDao,
    private val userDao: UserDao,
    private val groupDao: GroupDao
) {
    suspend fun clearAll() = withContext(Dispatchers.IO) {
        convoDao.clearAll()
        messageDao.clearAll()
        userDao.clearAll()
        groupDao.clearAll()
        VkMemoryCache.clear()
    }
}
