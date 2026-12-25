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
 * Supplies credentials only for the Fast Messenger messaging data layer.
 */
fun interface FastMessengerSessionProvider {
    fun getAccessToken(): FastMessengerAccessToken?
}

/**
 * Resolves the active account's credential from the encrypted per-account vault.
 * The legacy UserConfig token remains only as a temporary compatibility value
 * for code paths that have not yet been moved to account-scoped session context.
 */
class VaultFastMessengerSessionProvider(
    private val sessionVault: SessionVault,
    private val accountSessionContext: AccountSessionContext
) : FastMessengerSessionProvider {
    override fun getAccessToken(): FastMessengerAccessToken? {
        val accountId = accountSessionContext.activeAccountId
        if (accountId <= 0L) return null
        return FastMessengerAccessToken.from(sessionVault.read(accountId)?.accessToken)
    }
}
