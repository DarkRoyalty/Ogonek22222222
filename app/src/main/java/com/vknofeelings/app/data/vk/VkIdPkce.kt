package com.vknofeelings.app.data.vk

import dev.meloda.fast.data.PendingVkIdAuthorization
import java.net.URI
import java.net.URLDecoder
import java.net.URLEncoder
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64

object VkIdPkce {
    const val CLIENT_ID = "54994063"
    const val REDIRECT_URI = "vk54994063://vk.ru/blank.html"
    const val AUTHORIZATION_ENDPOINT = "https://id.vk.ru/authorize"

    data class Attempt(val credentials: PendingVkIdAuthorization, val authorizationUrl: String)
    data class Callback(val code: String, val deviceId: String, val state: String)

    sealed interface CallbackResult {
        data class Success(val value: Callback) : CallbackResult
        data class Failure(val reason: String) : CallbackResult
    }

    fun createAttempt(random: SecureRandom = SecureRandom()): Attempt {
        val verifier = randomToken(random, 32)
        val state = randomToken(random, 32)
        val challenge = Base64.getUrlEncoder().withoutPadding().encodeToString(
            MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray(StandardCharsets.US_ASCII))
        )
        val parameters = linkedMapOf(
            "response_type" to "code",
            "client_id" to CLIENT_ID,
            "redirect_uri" to REDIRECT_URI,
            "state" to state,
            "code_challenge" to challenge,
            "code_challenge_method" to "s256",
            "app_id" to CLIENT_ID,
            "sdk_type" to "vkid"
        )
        val query = parameters.entries.joinToString("&") { (key, value) -> "${encode(key)}=${encode(value)}" }
        return Attempt(PendingVkIdAuthorization(verifier, state), "$AUTHORIZATION_ENDPOINT?$query")
    }

    fun parseCallback(rawUri: String, expectedState: String): CallbackResult {
        if (expectedState.isBlank()) return CallbackResult.Failure("missing_expected_state")
        val uri = runCatching { URI(rawUri) }.getOrNull() ?: return CallbackResult.Failure("invalid_uri")
        if (uri.scheme != "vk54994063" || uri.host != "vk.ru" || uri.path != "/blank.html") {
            return CallbackResult.Failure("redirect_uri_mismatch")
        }
        val values = parseQuery(uri.rawQuery.orEmpty())
            ?: return CallbackResult.Failure("duplicate_or_invalid_query_parameter")
        val returnedState = values["state"].orEmpty()
        if (!MessageDigest.isEqual(returnedState.toByteArray(StandardCharsets.UTF_8), expectedState.toByteArray(StandardCharsets.UTF_8))) {
            return CallbackResult.Failure("state_mismatch")
        }
        values["error"]?.takeIf(String::isNotBlank)?.let { return CallbackResult.Failure("authorization_error:$it") }
        val code = values["code"].orEmpty()
        val deviceId = values["device_id"].orEmpty()
        if (code.isBlank()) return CallbackResult.Failure("missing_code")
        if (deviceId.isBlank()) return CallbackResult.Failure("missing_device_id")
        return CallbackResult.Success(Callback(code, deviceId, returnedState))
    }

    private fun randomToken(random: SecureRandom, byteCount: Int): String =
        ByteArray(byteCount).also(random::nextBytes).let { Base64.getUrlEncoder().withoutPadding().encodeToString(it) }

    private fun encode(value: String): String = URLEncoder.encode(value, StandardCharsets.UTF_8.name()).replace("+", "%20")

    private fun parseQuery(query: String): Map<String, String>? {
        val result = linkedMapOf<String, String>()
        return runCatching {
            query.split("&").forEach { part ->
                if (part.isBlank()) return@forEach
                val separator = part.indexOf('=')
                if (separator <= 0) return null
                val key = URLDecoder.decode(part.substring(0, separator), StandardCharsets.UTF_8.name())
                val value = URLDecoder.decode(part.substring(separator + 1), StandardCharsets.UTF_8.name())
                if (key.isBlank() || result.containsKey(key)) return null
                result[key] = value
            }
            result
        }.getOrNull()
    }
}
