package com.vknofeelings.app.data.vk

import com.google.gson.JsonArray
import com.google.gson.JsonObject
import com.google.gson.JsonParser
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.IOException

sealed class VkLongPollResult {
    data class Updates(
        val timestamp: String,
        val updates: JsonArray
    ) : VkLongPollResult()

    data class TimestampChanged(val timestamp: String) : VkLongPollResult()

    object RefreshServer : VkLongPollResult()

    data class Failure(val message: String) : VkLongPollResult()
}

/**
 * Executes one VK Long Poll request.
 * Call from a background dispatcher/thread: execute() is synchronous by design.
 * The caller owns the loop and decides when to refresh the server key.
 */
class VkLongPollClient(
    private val httpClient: OkHttpClient = OkHttpClient()
) {
    @Throws(IOException::class)
    fun poll(
        serverData: VkLongPollServer,
        waitSeconds: Int = 25
    ): VkLongPollResult {
        require(waitSeconds in 1..90) { "Long Poll wait must be between 1 and 90 seconds" }

        val baseUrl = serverData.server.trimEnd('/') + "/"
        val httpUrl = baseUrl.toHttpUrlOrNull()
            ?: return VkLongPollResult.Failure("VK returned an invalid Long Poll server URL")

        val url = httpUrl.newBuilder()
            .addQueryParameter("act", "a_check")
            .addQueryParameter("key", serverData.key)
            .addQueryParameter("ts", serverData.ts)
            .addQueryParameter("wait", waitSeconds.toString())
            .addQueryParameter("mode", "2")
            .addQueryParameter("version", "3")
            .build()

        val request = Request.Builder().url(url).get().build()

        httpClient.newCall(request).execute().use { response ->
            val body = response.body?.string()
                ?: return VkLongPollResult.Failure("VK Long Poll returned an empty response")

            if (!response.isSuccessful) {
                return VkLongPollResult.Failure("VK Long Poll HTTP " + response.code)
            }

            val payload = try {
                JsonParser.parseString(body).asJsonObject
            } catch (_: Exception) {
                return VkLongPollResult.Failure("VK Long Poll returned invalid JSON")
            }

            return parsePayload(payload, serverData.ts)
        }
    }

    private fun parsePayload(
        payload: JsonObject,
        previousTimestamp: String
    ): VkLongPollResult {
        val failed = payload.get("failed")
            ?.takeIf { it.isJsonPrimitive }
            ?.asInt ?: 0
        val timestamp = payload.get("ts")
            ?.takeIf { it.isJsonPrimitive }
            ?.asString
            ?: previousTimestamp

        return when (failed) {
            0 -> {
                val updates = payload.get("updates")
                    ?.takeIf { it.isJsonArray }
                    ?.asJsonArray
                    ?: JsonArray()
                VkLongPollResult.Updates(timestamp, updates)
            }
            1 -> VkLongPollResult.TimestampChanged(timestamp)
            2, 3 -> VkLongPollResult.RefreshServer
            else -> {
                val message = payload.get("error")
                    ?.takeIf { it.isJsonPrimitive }
                    ?.asString
                    ?: "VK Long Poll failed with code " + failed
                VkLongPollResult.Failure(message)
            }
        }
    }
}
