package com.vknofeelings.app.data.vk

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.FormBody
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import org.json.JSONObject
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

data class VkIdTokenResponse(
    val accessToken: String,
    val refreshToken: String,
    val userId: Long,
    val expiresIn: Long,
    val scope: String?
)

/**
 * VK ID token transport is deliberately isolated from the VK API client:
 * it never receives or attaches legacy API credentials.
 *
 * OAuth token endpoints must not redirect. Redirects are rejected so a code,
 * verifier, refresh token, or token response cannot be forwarded to another host.
 */
class VkIdTokenExchangeClient(
    private val httpClient: OkHttpClient = secureClient()
) {
    suspend fun exchange(callback: VkIdPkce.Callback, verifier: String): Result<VkIdTokenResponse> = withContext(Dispatchers.IO) {
        runCatching {
            require(verifier.isNotBlank() && callback.code.isNotBlank() && callback.deviceId.isNotBlank())
            val url = tokenUrl()
                .addQueryParameter("grant_type", "authorization_code")
                .addQueryParameter("redirect_uri", VkIdPkce.REDIRECT_URI)
                .addQueryParameter("client_id", VkIdPkce.CLIENT_ID)
                .addQueryParameter("code_verifier", verifier)
                .addQueryParameter("state", callback.state)
                .addQueryParameter("device_id", callback.deviceId)
                .build()
            val request = Request.Builder()
                .url(url)
                .header("Accept", "application/json")
                .header("Cache-Control", "no-store")
                .post(FormBody.Builder().add("code", callback.code).build())
                .build()
            httpClient.newCall(request).execute().use { response ->
                val json = readJsonResponse(response, "VK ID exchange")
                check(!json.has("error")) { "VK ID rejected the authorization code" }
                check(constantTimeEquals(callback.state, json.optString("state"))) { "VK ID response state mismatch" }
                parseTokenResponse(json, requireRefreshToken = true)
            }
        }
    }

    suspend fun refresh(refreshToken: String, deviceId: String, state: String, expectedUserId: Long): Result<VkIdTokenResponse> = withContext(Dispatchers.IO) {
        runCatching {
            require(refreshToken.isNotBlank() && deviceId.isNotBlank() && state.isNotBlank() && expectedUserId > 0L)
            val url = tokenUrl()
                .addQueryParameter("grant_type", "refresh_token")
                .addQueryParameter("redirect_uri", VkIdPkce.REDIRECT_URI)
                .addQueryParameter("client_id", VkIdPkce.CLIENT_ID)
                .addQueryParameter("device_id", deviceId)
                .addQueryParameter("state", state)
                .build()
            val request = Request.Builder()
                .url(url)
                .header("Accept", "application/json")
                .header("Cache-Control", "no-store")
                .post(FormBody.Builder().add("refresh_token", refreshToken).build())
                .build()
            httpClient.newCall(request).execute().use { response ->
                val json = readJsonResponse(response, "VK ID refresh")
                check(!json.has("error")) { "VK ID rejected token refresh" }
                check(constantTimeEquals(state, json.optString("state"))) { "VK ID refresh state mismatch" }
                parseTokenResponse(json, requireRefreshToken = false, previousRefreshToken = refreshToken, expectedUserId = expectedUserId)
            }
        }
    }

    private fun tokenUrl(): HttpUrl.Builder =
        HttpUrl.Builder().scheme("https").host("id.vk.ru").addPathSegments("oauth2/auth")

    private fun readJsonResponse(response: Response, operation: String): JSONObject {
        check(response.request.url.isHttps && response.request.url.host == "id.vk.ru") {
            "$operation attempted an unexpected destination"
        }
        check(response.code !in 300..399) { "$operation rejected an unexpected redirect (HTTP ${response.code})" }
        check(response.isSuccessful) { "$operation failed (HTTP ${response.code})" }
        val body = response.body ?: error("$operation returned an empty response")
        val source = body.source()
        source.request(MAX_RESPONSE_BYTES + 1L)
        check(source.buffer.size <= MAX_RESPONSE_BYTES) { "$operation response exceeded the size limit" }
        val raw = source.readUtf8()
        check(raw.isNotBlank()) { "$operation returned an empty response" }
        return JSONObject(raw)
    }

    private fun parseTokenResponse(
        json: JSONObject,
        requireRefreshToken: Boolean,
        previousRefreshToken: String? = null,
        expectedUserId: Long? = null
    ): VkIdTokenResponse {
        val access = json.optString("access_token")
        val refresh = json.optString("refresh_token").ifBlank { previousRefreshToken.orEmpty() }
        val responseUserId = json.optString("user_id").toLongOrNull()
        val userId = responseUserId ?: expectedUserId ?: 0L
        check(access.isNotBlank() && userId > 0L) { "VK ID token response is incomplete" }
        if (expectedUserId != null) check(userId == expectedUserId) { "VK ID refresh returned a different account" }
        if (requireRefreshToken) check(refresh.isNotBlank()) { "VK ID response has no refresh token" }
        return VkIdTokenResponse(
            accessToken = access,
            refreshToken = refresh,
            userId = userId,
            expiresIn = json.optLong("expires_in"),
            scope = json.optString("scope").takeIf(String::isNotBlank)
        )
    }

    private fun constantTimeEquals(expected: String, actual: String): Boolean =
        MessageDigest.isEqual(expected.toByteArray(StandardCharsets.UTF_8), actual.toByteArray(StandardCharsets.UTF_8))

    private companion object {
        const val MAX_RESPONSE_BYTES = 64 * 1024L

        fun secureClient(): OkHttpClient = OkHttpClient.Builder()
            .connectTimeout(15, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .writeTimeout(20, TimeUnit.SECONDS)
            .callTimeout(30, TimeUnit.SECONDS)
            .followRedirects(false)
            .followSslRedirects(false)
            .retryOnConnectionFailure(false)
            .build()
    }
}
