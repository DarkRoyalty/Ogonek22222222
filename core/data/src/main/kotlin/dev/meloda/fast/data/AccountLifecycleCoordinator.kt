package dev.meloda.fast.data

import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

/**
 * Serializes account lifecycle transitions against account-owned cache operations.
 *
 * A cache operation holds the same mutex from its active-account check through
 * the database call. Switching or logging out therefore cannot clear an account
 * while an already-approved write is still in flight.
 */
class AccountLifecycleCoordinator {
    private val mutex = Mutex()

    suspend fun <T> withLifecycleLock(block: suspend () -> T): T =
        mutex.withLock { block() }

    suspend fun <T> withAccountAccess(
        accountId: Long,
        isAccountActive: () -> Boolean,
        block: suspend () -> T
    ): T? = mutex.withLock {
        if (!isAccountActive()) null else block()
    }
}
