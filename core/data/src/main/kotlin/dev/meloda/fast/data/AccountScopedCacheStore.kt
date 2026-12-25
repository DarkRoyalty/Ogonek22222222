package dev.meloda.fast.data

import dev.meloda.fast.database.dao.AccountScopedCacheDao
import dev.meloda.fast.model.database.AccountScopedCacheEntity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Account-aware persistence boundary for feature caches.
 *
 * Normal operations hold the shared account gate from identity resolution through
 * the DAO call. Explicit clearAccount is reserved for lifecycle cleanup while the
 * caller already owns the lifecycle gate.
 */
class AccountScopedCacheStore(
    private val dao: AccountScopedCacheDao,
    private val accountContext: AccountSessionContext,
    private val lifecycleCoordinator: AccountLifecycleCoordinator
) {
    suspend fun put(namespace: String, key: String, payload: String) = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank() && key.isNotBlank())
        val accountId = requireActiveAccount()
        lifecycleCoordinator.withAccountAccess(accountId, { accountContext.activeAccountId == accountId }) {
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
    }

    suspend fun putAll(namespace: String, values: Map<String, String>) = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank())
        if (values.isEmpty()) return@withContext
        require(values.keys.all(String::isNotBlank))
        val accountId = requireActiveAccount()
        lifecycleCoordinator.withAccountAccess(accountId, { accountContext.activeAccountId == accountId }) {
            val timestamp = System.currentTimeMillis()
            dao.upsertAll(values.map { (key, payload) ->
                AccountScopedCacheEntity(accountId, namespace, key, payload, timestamp)
            })
        }
    }

    suspend fun get(namespace: String, key: String): String? = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank() && key.isNotBlank())
        val accountId = requireActiveAccount()
        lifecycleCoordinator.withAccountAccess(accountId, { accountContext.activeAccountId == accountId }) {
            dao.get(accountId, namespace, key)?.payload
        }
    }

    suspend fun getNamespace(namespace: String): Map<String, String> = withContext(Dispatchers.IO) {
        require(namespace.isNotBlank())
        val accountId = requireActiveAccount()
        lifecycleCoordinator.withAccountAccess(accountId, { accountContext.activeAccountId == accountId }) {
            dao.getNamespace(accountId, namespace).associate { it.entityKey to it.payload }
        } ?: emptyMap()
    }

    suspend fun clearActiveAccount() = withContext(Dispatchers.IO) {
        val accountId = requireActiveAccount()
        lifecycleCoordinator.withAccountAccess(accountId, { accountContext.activeAccountId == accountId }) {
            dao.clearAccount(accountId)
        }
    }

    /**
     * Lifecycle-only operation. Call while holding AccountLifecycleCoordinator's
     * lifecycle lock to avoid deadlocking against ordinary cache operations.
     */
    suspend fun clearAccount(accountId: Long) = withContext(Dispatchers.IO) {
        require(accountId > 0L)
        dao.clearAccount(accountId)
    }

    private fun requireActiveAccount(): Long =
        accountContext.activeAccountId.takeIf { it > 0L }
            ?: error("No active native account for account-scoped cache operation")
}
