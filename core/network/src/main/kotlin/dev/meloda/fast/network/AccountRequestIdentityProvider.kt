package dev.meloda.fast.network

/**
 * Supplies the selected native account identity at Retrofit call creation time.
 * The identity is attached to the OkHttp request as an in-process tag and is
 * never serialized into an HTTP header or query parameter.
 */
fun interface AccountRequestIdentityProvider {
    fun currentAccountId(): Long?
}

/** Immutable in-process marker identifying the account that created a request. */
data class AccountRequestTag(val accountId: Long) {
    init {
        require(accountId > 0L) { "accountId must be positive" }
    }
}
\n/** Marks only a request on which this client injected its own VK API token. */\nobject ApiTokenAttachedTag\n