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
 * This client never reads WebView cookies or embeds application secrets.
 */
class VkApiClient(
    private val accessTokenProvider: (() -> String?)? = null,
    private val httpClient: OkHttpClient = defaultHttpClient,
    private val apiVersion: String = VkApiConfig.API_VERSION
) {
    init {
        require(apiVersion.matches(Regex("\\d+\\.\\d+"))) { "Invalid VK API version" }
    }

    /** Keeps the original throwing API for existing callers. */
    suspend fun call(
        method: String,
        parameters: Map<String, String> = emptyMap()
    ): Any {
        val result = callWithDiagnostics(method, parameters)
        if (result.errorCategory != null) {
            if (result.errorCategory == "vk_api" && result.vkErrorCode != null) {
                throw VkApiException(result.vkErrorCode, result.errorMessage ?: "Unknown VK API error")
            }
            throw IOException(result.errorMessage ?: "VK API request failed")
        }
        return result.response
            ?: throw IOException("VK API response is empty")
    }

    /**
     * Returns transport diagnostics without throwing for network, HTTP, JSON or VK errors.
     * Programming/configuration errors (invalid method or credential parameter) still throw.
     */
    suspend fun callWithDiagnostics(
        method: String,
        parameters: Map<String, String> = emptyMap()
    ): VkApiCallResult = withContext(Dispatchers.IO) {
        require(method.matches(Regex("[a-zA-Z][a-zA-Z0-9.]*"))) { "Invalid VK API method" }
        require(parameters.keys.none { it.equals("access_token", ignoreCase = true) }) {
            "Pass credentials through the official token provider, not parameters"
        }

        val startedAt = System.nanoTime()
        var httpStatus: Int? = null

        fun failure(
            category: String,
            message: String,
            code: Int? = null,
            subcode: Int? = null
        ) = VkApiCallResult(null, httpStatus, elapsedMs(startedAt), category, message, code, subcode)

        try {
            val body = FormBody.Builder().apply {
                parameters.forEach { (key, value) -> add(key, value) }
                accessTokenProvider?.invoke()?.takeIf(String::isNotBlank)?.let {
                    add("access_token", it)
                }
                add("v", apiVersion)
            }.build()

            val request = Request.Builder()
                .url("${VkApiConfig.API_BASE_URL}/$method")
                .post(body)
                .header("Accept", "application/json")
                .build()

            httpClient.newCall(request).execute().use { response ->
                httpStatus = response.code
                val payload = response.body?.string()
                    ?: return@withContext failure("http", "VK API returned an empty response")
                if (!response.isSuccessful) {
                    return@withContext failure("http", "HTTP ${response.code}: ${payload.take(300)}")
                }

                val json = try {
                    JSONObject(payload)
                } catch (error: Exception) {
                    return@withContext failure("parse", "VK API returned invalid JSON")
                }

                if (json.has("error")) {
                    val error = json.optJSONObject("error")
                    val code = error?.optInt("error_code", -1)?.takeIf { it >= 0 }
                    val subcode = error?.optInt("error_subcode", -1)?.takeIf { it >= 0 }
                    val message = error?.optString("error_msg").orEmpty()
                        .ifBlank { "Unknown VK API error" }
                    return@withContext failure("vk_api", message, code, subcode)
                }

                if (!json.has("response") || json.isNull("response")) {
                    return@withContext failure("parse", "VK API response does not contain a response value")
                }

                VkApiCallResult(
                    response = json.get("response"),
                    httpStatus = httpStatus,
                    elapsedMs = elapsedMs(startedAt),
                    errorCategory = null,
                    errorMessage = null,
                    vkErrorCode = null,
                    vkErrorSubcode = null
                )
            }
        } catch (error: Exception) {
            failure("network", error.message?.take(300) ?: error.javaClass.simpleName)
        }
    }

    private fun elapsedMs(startedAt: Long): Long =
        (System.nanoTime() - startedAt) / 1_000_000L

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

data class VkApiCallResult(
    val response: Any?,
    val httpStatus: Int?,
    val elapsedMs: Long,
    /** One of: network, http, parse, vk_api; null means success. */
    val errorCategory: String?,
    val errorMessage: String?,
    val vkErrorCode: Int?,
    val vkErrorSubcode: Int? = null
)

object VkApiConfig {
    const val API_VERSION = "5.199"
    const val API_BASE_URL = "https://api.vk.com/method"
}

class VkApiException(
    val errorCode: Int,
    override val message: String
) : IOException("VK API error $errorCode: $message")
