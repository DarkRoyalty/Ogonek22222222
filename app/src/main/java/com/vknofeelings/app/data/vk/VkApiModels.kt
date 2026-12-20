package com.vknofeelings.app.data.vk

import java.io.IOException

/** Common envelope returned by VK API methods. */
data class VkApiEnvelope<T>(
    val response: T? = null,
    val error: VkApiError? = null
)

data class VkApiError(
    val error_code: Int = 0,
    val error_msg: String = "Unknown VK API error"
)

data class VkLongPollServer(
    val key: String,
    val server: String,
    val ts: String
)

class VkApiException(
    val errorCode: Int,
    message: String
) : IOException(message)

/**
 * Supplies a token at call time. Implementations must not expose the token in logs.
 * Token persistence is deliberately left to a separately reviewed secure-storage layer.
 */
fun interface VkAccessTokenProvider {
    fun getAccessToken(): String?
}
