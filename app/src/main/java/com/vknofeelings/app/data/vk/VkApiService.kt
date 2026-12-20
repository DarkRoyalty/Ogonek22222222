package com.vknofeelings.app.data.vk

import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.GET
import retrofit2.http.Query

private const val VK_API_VERSION = "5.199"
private const val VK_LONG_POLL_VERSION = 3

interface VkApiService {
    @GET("method/messages.getLongPollServer")
    suspend fun getLongPollServer(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("lp_version") longPollVersion: Int = VK_LONG_POLL_VERSION,
        @Query("need_pts") needPts: Int = 1
    ): VkApiEnvelope<VkLongPollServer>
}

/** Authenticated gateway. It does not persist credentials or install request-logging interceptors. */
class VkApiGateway(
    private val service: VkApiService,
    private val tokenProvider: VkAccessTokenProvider
) {
    suspend fun getLongPollServer(needPts: Boolean = true): VkLongPollServer {
        val token = tokenProvider.getAccessToken()
            ?.takeIf { it.isNotBlank() }
            ?: throw IllegalStateException("VK access token is not configured")

        val envelope = service.getLongPollServer(
            accessToken = token,
            needPts = if (needPts) 1 else 0
        )

        envelope.error?.let { error ->
            throw VkApiException(error.error_code, error.error_msg)
        }

        return envelope.response
            ?: throw VkApiException(0, "VK API returned an empty response")
    }
}

object VkApiFactory {
    fun create(
        tokenProvider: VkAccessTokenProvider,
        okHttpClient: OkHttpClient = OkHttpClient(),
        baseUrl: String = "https://api.vk.com/"
    ): VkApiGateway {
        require(baseUrl.endsWith("/")) { "VK API base URL must end with '/'" }

        val retrofit = Retrofit.Builder()
            .baseUrl(baseUrl)
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()

        return VkApiGateway(
            service = retrofit.create(VkApiService::class.java),
            tokenProvider = tokenProvider
        )
    }
}
