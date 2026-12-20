package com.vknofeelings.app.data.vk

import com.google.gson.JsonElement
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.GET
import retrofit2.http.Query

private const val VK_API_VERSION = "5.199"
private const val VK_LONG_POLL_VERSION = 3

interface VkApiService {
    @GET("method/users.get")
    suspend fun getUsers(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("fields") fields: String = "photo_200,online,verified,screen_name,status,counters"
    ): VkApiEnvelope<JsonElement>

    @GET("method/messages.getConversations")
    suspend fun getConversations(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("count") count: Int = 30,
        @Query("filter") filter: String = "all",
        @Query("extended") extended: Int = 1
    ): VkApiEnvelope<JsonElement>

    @GET("method/messages.getHistory")
    suspend fun getMessageHistory(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("peer_id") peerId: Long,
        @Query("count") count: Int = 50,
        @Query("rev") reverse: Int = 0
    ): VkApiEnvelope<JsonElement>

    @GET("method/messages.send")
    suspend fun sendMessage(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("peer_id") peerId: Long,
        @Query("random_id") randomId: Int,
        @Query("message") message: String
    ): VkApiEnvelope<JsonElement>

    @GET("method/newsfeed.get")
    suspend fun getNewsfeed(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("filters") filters: String = "post,photo,video",
        @Query("count") count: Int = 30
    ): VkApiEnvelope<JsonElement>

    @GET("method/friends.get")
    suspend fun getFriends(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("count") count: Int = 100,
        @Query("fields") fields: String = "photo_100,online,screen_name"
    ): VkApiEnvelope<JsonElement>

    @GET("method/groups.get")
    suspend fun getGroups(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("extended") extended: Int = 1,
        @Query("count") count: Int = 100,
        @Query("fields") fields: String = "description,members_count,activity"
    ): VkApiEnvelope<JsonElement>

    @GET("method/photos.getAlbums")
    suspend fun getPhotoAlbums(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("need_covers") needCovers: Int = 1,
        @Query("photo_sizes") photoSizes: Int = 1,
        @Query("count") count: Int = 50
    ): VkApiEnvelope<JsonElement>

    @GET("method/video.get")
    suspend fun getVideos(
        @Query("access_token") accessToken: String,
        @Query("v") apiVersion: String = VK_API_VERSION,
        @Query("count") count: Int = 30
    ): VkApiEnvelope<JsonElement>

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
    private fun requireToken(): String =
        tokenProvider.getAccessToken()?.takeIf { it.isNotBlank() }
            ?: throw IllegalStateException("VK access token is not configured")

    private suspend fun unwrap(
        request: suspend (String) -> VkApiEnvelope<JsonElement>
    ): JsonElement {
        val envelope = request(requireToken())
        envelope.error?.let { throw VkApiException(it.error_code, it.error_msg) }
        return envelope.response ?: throw VkApiException(0, "VK API returned an empty response")
    }

    suspend fun getProfile(): JsonElement = unwrap { service.getUsers(it) }
    suspend fun getConversations(count: Int = 30): JsonElement =
        unwrap { service.getConversations(it, count = count) }
    suspend fun getMessageHistory(peerId: Long, count: Int = 50): JsonElement =
        unwrap { service.getMessageHistory(it, peerId = peerId, count = count) }
    suspend fun sendMessage(peerId: Long, randomId: Int, message: String): JsonElement =
        unwrap { service.sendMessage(it, peerId = peerId, randomId = randomId, message = message) }
    suspend fun getNewsfeed(count: Int = 30): JsonElement =
        unwrap { service.getNewsfeed(it, count = count) }
    suspend fun getFriends(count: Int = 100): JsonElement =
        unwrap { service.getFriends(it, count = count) }
    suspend fun getGroups(count: Int = 100): JsonElement =
        unwrap { service.getGroups(it, count = count) }
    suspend fun getPhotoAlbums(count: Int = 50): JsonElement =
        unwrap { service.getPhotoAlbums(it, count = count) }
    suspend fun getVideos(count: Int = 30): JsonElement =
        unwrap { service.getVideos(it, count = count) }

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
