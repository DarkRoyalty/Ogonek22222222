package dev.meloda.fast.data

import dev.meloda.fast.network.AccountRequestTag
import dev.meloda.fast.network.ApiTokenAttachedTag
import okhttp3.Interceptor
import okhttp3.Response
import java.io.IOException

/**
 * Adds the credential belonging to the account captured when the Retrofit call
 * was created. It deliberately does not consult the currently active account.
 *
 * This is a network interceptor so redirects are checked again against the
 * destination host; credentials are never appended to non-VK destinations.
 */
class AccessTokenInterceptor(
    private val sessionProvider: FastMessengerSessionProvider
) : Interceptor {

    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()

        // Upload/CDN/third-party destinations must never receive API credentials.
        if (request.url.host !in VK_API_HOSTS) {
            // A redirected request may still carry the originating account tag.
            // Strip the API token added on the previous VK exchange before proceeding.
            val safeRequest = if (request.tag(ApiTokenAttachedTag::class.java) != null) {
                request.newBuilder()
                    .url(request.url.newBuilder().removeAllQueryParameters("access_token").build())
                    .build()
            } else {
                request
            }
            return chain.proceed(safeRequest)
        }

        val accountId = request.tag(AccountRequestTag::class.java)?.accountId
            ?: throw IOException("VK API request has no originating account identity")

        val token = sessionProvider.getAccessToken(accountId)?.value
            ?.takeIf(String::isNotBlank)
            ?: throw IOException("No Fast Messenger session is stored for the originating account")

        // Never allow a caller-provided token to override the encrypted vault.
        val authenticatedRequest = request.newBuilder()
            .url(
                request.url.newBuilder()
                    .removeAllQueryParameters("access_token")
                    .addQueryParameter("access_token", token)
                    .build()
            )
            .tag(ApiTokenAttachedTag::class.java, ApiTokenAttachedTag)
            .build()

        return chain.proceed(authenticatedRequest)
    }

    private companion object {
        val VK_API_HOSTS = setOf("api.vk.ru", "api.vk.com")
    }
}
