package dev.meloda.fast.network

import kotlinx.coroutines.asContextElement
import kotlinx.coroutines.withContext

/**
 * Coroutine-propagated origin identity for native API calls.
 *
 * Retrofit creates OkHttp calls synchronously while invoking a suspend
 * service method. A ThreadLocal alone is insufficient because repository
 * coroutines can move between dispatchers; asContextElement restores the
 * originating account on every coroutine thread before the call is created.
 */
object AccountRequestContext {
    private val accountId = ThreadLocal<Long?>()

    fun currentAccountId(): Long? = accountId.get()?.takeIf { it > 0L }

    suspend fun <T> withAccount(
        originatingAccountId: Long,
        block: suspend () -> T
    ): T {
        require(originatingAccountId > 0L) { "originatingAccountId must be positive" }
        return withContext(accountId.asContextElement(originatingAccountId)) {
            block()
        }
    }
}
