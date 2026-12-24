package com.vknofeelings.app.data.vk

import androidx.annotation.WorkerThread
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.FormBody
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.security.MessageDigest
import java.nio.charset.StandardCharsets

data class VkIdTokenResponse(
    val accessToken: String,
    val refreshToken: String,
    val idToken: String?,
    val userId: String,
    val expiresIn: Long,
    val scope: String,
    val state: String
)

/**
 * Authorization-code exchange matching VKCOM/vkid-web-sdk Auth.exchangeCode().
 * It intentionally sends no client_secret.
 */
class VkIdTokenExchangeClient(
    private val httpClient: OkHttpClient = OkHttpClient()
) {
    suspend fun exchange(
        callback: VkIdPkcePrototype.Callback,
        codeVerifier: String
    ): Result<VkIdTokenResponse> = withContext(Dispatchers.IO) {
        runCatching {
            require(codeVerifier.isNotBlank()) { "Missing PKCE verifier" }
            require(callback.code.isNotBlank()) { "Missing authorization code" }
            require(callback.deviceId.isNotBlank()) { "Missing device identifier" }
            require(callback.state.isNotBlank()) { "Missing OAuth state" }

            val url = HttpUrl.Builder()
                .scheme("https")
                .host("id.vk.ru")
                .addPathSegments("oauth2/auth")
                .addQueryParameter("grant_type", "authorization_code")
                .addQueryParameter("redirect_uri", VkIdPkcePrototype.REDIRECT_URI)
                .addQueryParameter("client_id", VkIdPkcePrototype.CLIENT_ID)
                .addQueryParameter("code_verifier", codeVerifier)
                .addQueryParameter("state", callback.state)
                .addQueryParameter("device_id", callback.deviceId)
                .build()

            val body = FormBody.Builder()
                .add("code", callback.code)
                .build()
            val request = Request.Builder().url(url).post(body).build()

            httpClient.newCall(request).execute().use { response ->
                val responseText = response.body?.string().orEmpty()
                if (!response.isSuccessful) {
                    throw IllegalStateException("VK ID token exchange failed (HTTP ${response.code})")
                }
                val json = JSONObject(responseText)
                if (json.has("error")) {
                    throw IllegalStateException("VK ID rejected token exchange: ${json.optString("error")}")
                }

                val responseState = json.optString("state")
                if (!constantTimeEquals(callback.state, responseState)) {
                    throw SecurityException("VK ID token response state mismatch")
                }

                val accessToken = json.optString("access_token")
                val refreshToken = json.optString("refresh_token")
                if (accessToken.isBlank() || refreshToken.isBlank()) {
                    throw IllegalStateException("VK ID token response is incomplete")
                }

                VkIdTokenResponse(
                    accessToken = accessToken,
                    refreshToken = refreshToken,
                    idToken = json.optString("id_token").takeIf { it.isNotBlank() },
                    userId = json.optString("user_id"),
                    expiresIn = json.optLong("expires_in"),
                    scope = json.optString("scope"),
                    state = responseState
                )
            }
        }
    }

    /** Refreshes the OAuth session using the VK ID SDK-compatible refresh_token grant. */
    suspend fun refresh(
        refreshToken: String,
        deviceId: String,
        state: String
    ): Result<VkIdTokenResponse> = withContext(Dispatchers.IO) {
        runCatching {
            require(refreshToken.isNotBlank()) { "Missing refresh token" }
            require(deviceId.isNotBlank()) { "Missing device identifier" }
            require(state.isNotBlank()) { "Missing OAuth state" }

            val url = HttpUrl.Builder()
                .scheme("https")
                .host("id.vk.ru")
                .addPathSegments("oauth2/auth")
                .addQueryParameter("grant_type", "refresh_token")
                .addQueryParameter("redirect_uri", VkIdPkcePrototype.REDIRECT_URI)
                .addQueryParameter("client_id", VkIdPkcePrototype.CLIENT_ID)
                .addQueryParameter("device_id", deviceId)
                .addQueryParameter("state", state)
                .build()

            val body = FormBody.Builder().add("refresh_token", refreshToken).build()
            val request = Request.Builder().url(url).post(body).build()

            httpClient.newCall(request).execute().use { response ->
                val responseText = response.body?.string().orEmpty()
                if (!response.isSuccessful) {
                    throw IllegalStateException("VK ID token refresh failed (HTTP ${response.code})")
                }
                val json = JSONObject(responseText)
                if (json.has("error")) {
                    throw IllegalStateException("VK ID rejected token refresh: ${json.optString("error")}")
                }
                val responseState = json.optString("state")
                if (!constantTimeEquals(state, responseState)) {
                    throw SecurityException("VK ID refresh state mismatch")
                }
                val accessToken = json.optString("access_token")
                if (accessToken.isBlank()) {
                    throw IllegalStateException("VK ID refresh response has no access token")
                }
                VkIdTokenResponse(
                    accessToken = accessToken,
                    refreshToken = json.optString("refresh_token").ifBlank { refreshToken },
                    idToken = json.optString("id_token").takeIf { it.isNotBlank() },
                    userId = json.optString("user_id"),
                    expiresIn = json.optLong("expires_in"),
                    scope = json.optString("scope"),
                    state = responseState
                )
            }
        }
    }

    private fun constantTimeEquals(expected: String, actual: String): Boolean =
        MessageDigest.isEqual(
            expected.toByteArray(StandardCharsets.UTF_8),
            actual.toByteArray(StandardCharsets.UTF_8)
        )
}
