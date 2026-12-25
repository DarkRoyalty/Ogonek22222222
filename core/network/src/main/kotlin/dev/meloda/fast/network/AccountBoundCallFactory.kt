package dev.meloda.fast.network

import okhttp3.Call
import okhttp3.Request

/**
 * Captures account identity synchronously when Retrofit creates an OkHttp call.
 *
 * OkHttp interceptors execute later and must not consult a mutable "active
 * account" value: the user may have switched accounts in the meantime.
 */
class AccountBoundCallFactory(
    private val delegate: Call.Factory,
    private val identityProvider: AccountRequestIdentityProvider
) : Call.Factory {
    override fun newCall(request: Request): Call {
        val accountId = identityProvider.currentAccountId()
        val taggedRequest = request.newBuilder()
            .tag(AccountRequestTag::class.java, accountId?.takeIf { it > 0L }?.let(::AccountRequestTag))
            .build()
        return delegate.newCall(taggedRequest)
    }
}
