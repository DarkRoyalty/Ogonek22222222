package dev.meloda.fast.data

import okhttp3.Interceptor
import okhttp3.Response

class AccessTokenInterceptor : Interceptor {

    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        // Never send the account token to upload/CDN/third-party hosts.
        if (request.url.host != "api.vk.com") {
            return chain.proceed(request)
        }

        val token = UserConfig.accessToken
        val requestWithToken = if (
            request.url.queryParameter("access_token") == null &&
            token.isNotBlank()
        ) {
            request.newBuilder()
                .url(request.url.newBuilder().addQueryParameter("access_token", token).build())
                .build()
        } else {
            request
        }

        return chain.proceed(requestWithToken)
    }
}
