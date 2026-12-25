package com.vknofeelings.app.data.vk

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.FormBody
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.nio.charset.StandardCharsets
import java.security.MessageDigest

data class VkIdTokenResponse(
    val accessToken: String,
    val refreshToken: String,
    val userId: Long,
    val expiresIn: Long,
    val scope: String?
)

class VkIdTokenExchangeClient(private val httpClient: OkHttpClient = OkHttpClient()) {
    suspend fun exchange(callback: VkIdPkce.Callback, verifier: String): Result<VkIdTokenResponse> = withContext(Dispatchers.IO) {
        runCatching {
            require(verifier.isNotBlank() && callback.code.isNotBlank() && callback.deviceId.isNotBlank())
            val url = HttpUrl.Builder().scheme("https").host("id.vk.ru").addPathSegments("oauth2/auth")
                .addQueryParameter("grant_type", "authorization_code")
                .addQueryParameter("redirect_uri", VkIdPkce.REDIRECT_URI)
                .addQueryParameter("client_id", VkIdPkce.CLIENT_ID)
                .addQueryParameter("code_verifier", verifier)
                .addQueryParameter("state", callback.state)
                .addQueryParameter("device_id", callback.deviceId).build()
            val request = Request.Builder().url(url).post(FormBody.Builder().add("code", callback.code).build()).build()
            httpClient.newCall(request).execute().use { response ->
                val body = response.body?.string().orEmpty()
                check(response.isSuccessful) { "VK ID exchange failed (HTTP ${response.code})" }
                val json = JSONObject(body)
                check(!json.has("error")) { "VK ID rejected the authorization code" }
                check(constantTimeEquals(callback.state, json.optString("state"))) { "VK ID response state mismatch" }
                val access = json.optString("access_token")
                val refresh = json.optString("refresh_token")
                val userId = json.optString("user_id").toLongOrNull() ?: 0L
                check(access.isNotBlank() && refresh.isNotBlank() && userId > 0L) { "VK ID token response is incomplete" }
                VkIdTokenResponse(access, refresh, userId, json.optLong("expires_in"), json.optString("scope").takeIf(String::isNotBlank))
            }
        }
    }

    suspend fun refresh(refreshToken: String, deviceId: String, state: String): Result<VkIdTokenResponse> = withContext(Dispatchers.IO) {
        runCatching {
            require(refreshToken.isNotBlank() && deviceId.isNotBlank() && state.isNotBlank())
            val url = HttpUrl.Builder().scheme("https").host("id.vk.ru").addPathSegments("oauth2/auth")
                .addQueryParameter("grant_type", "refresh_token")
                .addQueryParameter("redirect_uri", VkIdPkce.REDIRECT_URI)
                .addQueryParameter("client_id", VkIdPkce.CLIENT_ID)
                .addQueryParameter("device_id", deviceId).addQueryParameter("state", state).build()
            val request = Request.Builder().url(url).post(FormBody.Builder().add("refresh_token", refreshToken).build()).build()
            httpClient.newCall(request).execute().use { response ->
                val body = response.body?.string().orEmpty()
                check(response.isSuccessful) { "VK ID refresh failed (HTTP ${response.code})" }
                val json = JSONObject(body)
                check(!json.has("error")) { "VK ID rejected token refresh" }
                check(constantTimeEquals(state, json.optString("state"))) { "VK ID refresh state mismatch" }
                val access = json.optString("access_token")
                check(access.isNotBlank()) { "VK ID refresh response has no access token" }
                VkIdTokenResponse(
                    access, json.optString("refresh_token").ifBlank { refreshToken },
                    json.optString("user_id").toLongOrNull() ?: 0L,
                    json.optLong("expires_in"), json.optString("scope").takeIf(String::isNotBlank)
                )
            }
        }
    }

    private fun constantTimeEquals(expected: String, actual: String): Boolean =
        MessageDigest.isEqual(expected.toByteArray(StandardCharsets.UTF_8), actual.toByteArray(StandardCharsets.UTF_8))
}
