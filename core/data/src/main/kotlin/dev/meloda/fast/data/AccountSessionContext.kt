package dev.meloda.fast.data

import java.util.concurrent.atomic.AtomicLong

/**
 * Process-wide identity of the currently selected native account.
 *
 * The context contains no credentials. It is the single source of truth used by
 * native API token resolution and Long Poll. Account switching is serialized by
 * NativeAccountSessionManager; callers must stop account-bound work before
 * changing this value.
 */
class AccountSessionContext {
    private val activeId = AtomicLong(NO_ACCOUNT)

    val activeAccountId: Long
        get() = activeId.get().takeIf { it > 0L } ?: NO_ACCOUNT

    val hasActiveAccount: Boolean
        get() = activeAccountId > 0L

    @Synchronized
    fun activate(accountId: Long) {
        require(accountId > 0L) { "accountId must be positive" }
        activeId.set(accountId)
    }

    @Synchronized
    fun clear(expectedAccountId: Long? = null): Boolean {
        val current = activeId.get()
        if (expectedAccountId != null && current != expectedAccountId) return false
        activeId.set(NO_ACCOUNT)
        return true
    }

    companion object {
        const val NO_ACCOUNT = -1L
    }
}
