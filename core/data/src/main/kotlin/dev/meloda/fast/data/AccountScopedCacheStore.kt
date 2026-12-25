package dev.meloda.fast.data

import dev.meloda.fast.database.dao.AccountScopedCacheDao
import dev.meloda.fast.model.database.AccountScopedCacheEntity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Account-aware persistence boundary for feature caches.
 *
 * Every operation resolves the active account at call time. A caller cannot
 * accidentally read or overwrite another account's namespace by omitting the
 * account identifier. Explicit account operations are reserved for lifecycle
 * cleanup and migrations.
 */
class AccountScopedCacheStore(
    private val dao: AccountScopedCacheDao,
    private val accountContext: AccountSessionContext
) {
    suspend fun put(namespace: String, key: String, payload: String) = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank() && key.isNotBlank())
        val accountId = requireActiveAccount()
        dao.upsert(
            AccountScopedCacheEntity(
                accountId = accountId,
                namespace = namespace,
                entityKey = key,
                payload = payload,
                updatedAtMillis = System.currentTimeMillis()
            )
        )
    }

    suspend fun putAll(namespace: String, values: Map<String, String>) = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank())
        if (values.isEmpty()) return@withContext
        require(values.keys.all(String::isNotBlank))
        val accountId = requireActiveAccount()
        val timestamp = System.currentTimeMillis()
        dao.upsertAll(values.map { (key, payload) ->
            AccountScopedCacheEntity(accountId, namespace, key, payload, timestamp)
        })
    }

    suspend fun get(namespace: String, key: String): String? = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank() && key.isNotBlank())
        dao.get(requireActiveAccount(), namespace, key)?.payload
    }

    suspend fun getNamespace(namespace: String): Map<String, String> = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank())
        dao.getNamespace(requireActiveAccount(), namespace).associate { it.entityKey to it.payload }
    }

    suspend fun clearActiveAccount() = withContext(Dispatchers.IO) {
        dao.clearAccount(requireActiveAccount())
    }

    suspend fun clearAccount(accountId: Long) = withContext(Dispatchers.IO) {
        require(accountId > 0L)
        dao.clearAccount(accountId)
    }

    private fun requireActiveAccount(): Long =
        accountContext.activeAccountId.takeIf { it > 0L }
            ?: error("No active native account for account-scoped cache operation")
}
