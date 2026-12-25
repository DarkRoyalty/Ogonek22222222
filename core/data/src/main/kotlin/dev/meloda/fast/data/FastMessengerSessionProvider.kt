package dev.meloda.fast.data

/**
 * Token type reserved for the legacy Fast Messenger session.
 *
 * A VK ID access token must never be wrapped in this type: VK ID authentication
 * and legacy VK API method permissions are separate mechanisms.
 */
@JvmInline
value class FastMessengerAccessToken private constructor(val value: String) {
    companion object {
        fun from(value: String?): FastMessengerAccessToken? =
            value?.takeIf(String::isNotBlank)?.let(::FastMessengerAccessToken)
    }
}

/**
 * Resolves credentials for an explicit account identity.
 * The no-argument method is retained only for old call sites during migration.
 */
fun interface FastMessengerSessionProvider {
    fun getAccessToken(): FastMessengerAccessToken?

    /** Must never fall back to whichever account happens to be active now. */
    fun getAccessToken(accountId: Long): FastMessengerAccessToken? = null
}

/** Resolves legacy credentials only from the encrypted vault entry for that account. */
class VaultFastMessengerSessionProvider(
    private val sessionVault: SessionVault,
    private val accountSessionContext: AccountSessionContext
) : FastMessengerSessionProvider {
    override fun getAccessToken(): FastMessengerAccessToken? {
        val accountId = accountSessionContext.activeAccountId
        if (accountId <= 0L) return null
        return getAccessToken(accountId)
    }

    override fun getAccessToken(accountId: Long): FastMessengerAccessToken? {
        if (accountId <= 0L) return null
        return FastMessengerAccessToken.from(sessionVault.read(accountId)?.accessToken)
    }
}
