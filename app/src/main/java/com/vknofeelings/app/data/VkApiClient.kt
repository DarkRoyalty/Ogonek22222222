package com.vknofeelings.app.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.FormBody
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.io.IOException
import java.util.concurrent.TimeUnit

/**
 * Minimal VK API transport for methods that VK permits without user authorization.
 *
 * This client deliberately does not read WebView cookies, extract tokens, or embed
 * application secrets. A user access token may be supplied only when obtained through
 * a supported official authorization flow.
 */
class VkApiClient(
    private val accessTokenProvider: (() -> String?)? = null,
    private val httpClient: OkHttpClient = defaultHttpClient,
    private val apiVersion: String = VkApiConfig.API_VERSION
) {
    init {
        require(apiVersion.matches(Regex("\\d+\\.\\d+"))) {
            "Invalid VK API version"
        }
    }

    /**
     * Calls a VK API method. If no token is available, the request is anonymous;
     * VK may reject methods that require authorization.
     */
    suspend fun call(
        method: String,
        parameters: Map<String, String> = emptyMap()
    ): Any = withContext(Dispatchers.IO) {
        require(method.matches(Regex("[a-zA-Z][a-zA-Z0-9.]*"))) {
            "Invalid VK API method"
        }
        require(parameters.keys.none { it.equals("access_token", ignoreCase = true) }) {
            "Pass credentials through the official token provider, not parameters"
        }

        val body = FormBody.Builder().apply {
            parameters.forEach { (key, value) -> add(key, value) }
            accessTokenProvider?.invoke()
                ?.takeIf(String::isNotBlank)
                ?.let { add("access_token", it) }
            add("v", apiVersion)
        }.build()

        val request = Request.Builder()
            .url("${VkApiConfig.API_BASE_URL}/$method")
            .post(body)
            .header("Accept", "application/json")
            .build()

        httpClient.newCall(request).execute().use { response ->
            val payload = response.body?.string()
                ?: throw IOException("VK API returned an empty response (HTTP ${response.code})")
            if (!response.isSuccessful) {
                throw IOException("VK API HTTP error ${response.code}: ${payload.take(300)}")
            }

            val json = try {
                JSONObject(payload)
            } catch (error: Exception) {
                throw IOException("VK API returned invalid JSON", error)
            }

            if (json.has("error")) {
                val error = json.optJSONObject("error")
                val code = error?.optInt("error_code", -1) ?: -1
                val message = error?.optString("error_msg").orEmpty()
                throw VkApiException(code, message.ifBlank { "Unknown VK API error" })
            }

            if (!json.has("response") || json.isNull("response")) {
                throw IOException("VK API response does not contain a response value")
            }
            json.get("response")
        }
    }

    companion object {
        private val defaultHttpClient: OkHttpClient by lazy {
            OkHttpClient.Builder()
                .connectTimeout(15, TimeUnit.SECONDS)
                .readTimeout(20, TimeUnit.SECONDS)
                .writeTimeout(20, TimeUnit.SECONDS)
                .callTimeout(30, TimeUnit.SECONDS)
                .build()
        }
    }
}

object VkApiConfig {
    const val APP_ID = "54943948"
    const val API_VERSION = "5.199"
    const val API_BASE_URL = "https://api.vk.com/method"
}

class VkApiException(
    val errorCode: Int,
    override val message: String
) : IOException("VK API error $errorCode: $message")
