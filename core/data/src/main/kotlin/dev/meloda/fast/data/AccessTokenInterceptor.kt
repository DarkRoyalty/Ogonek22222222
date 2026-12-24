package dev.meloda.fast.data

import okhttp3.Interceptor
import okhttp3.Response

class AccessTokenInterceptor(
    private val sessionProvider: FastMessengerSessionProvider
) : Interceptor {

    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        // Credentials may only be sent to VK API hosts, never upload/CDN/third-party hosts.
        if (request.url.host !in VK_API_HOSTS) {
            return chain.proceed(request)
        }

        val token = sessionProvider.getAccessToken()?.value
        val requestWithToken = if (
            request.url.queryParameter("access_token") == null &&
            !token.isNullOrBlank()
        ) {
            request.newBuilder()
                .url(request.url.newBuilder().addQueryParameter("access_token", token).build())
                .build()
        } else {
            request
        }

        return chain.proceed(requestWithToken)
    }

    private companion object {
        // Current Fast Messenger API base is api.vk.ru; retain api.vk.com for older endpoints.
        val VK_API_HOSTS = setOf("api.vk.ru", "api.vk.com")
    }
}
