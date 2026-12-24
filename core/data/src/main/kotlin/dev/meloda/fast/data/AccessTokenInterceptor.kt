package dev.meloda.fast.data

import okhttp3.Interceptor
import okhttp3.Response

class AccessTokenInterceptor : Interceptor {

    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        val url = request.url

        val requestWithToken = if (
            url.queryParameter("access_token") == null &&
            UserConfig.accessToken.isNotBlank()
        ) {
            request.newBuilder()
                .url(url.newBuilder().addQueryParameter("access_token", UserConfig.accessToken).build())
                .build()
        } else {
            request
        }

        return chain.proceed(requestWithToken)
    }
}
