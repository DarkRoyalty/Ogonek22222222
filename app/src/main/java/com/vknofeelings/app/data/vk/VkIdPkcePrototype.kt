package com.vknofeelings.app.data.vk

import java.net.URI
import java.net.URLDecoder
import java.net.URLEncoder
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64

/**
 * Isolated VK ID OAuth 2.1 + PKCE prototype.
 *
 * This class only creates an authorization request and validates its redirect.
 * It deliberately does NOT exchange the authorization code for tokens: support
 * for a public Android client without client_secret has not been confirmed by VK.
 */
object VkIdPkcePrototype {
    const val CLIENT_ID = "54943948"
    const val REDIRECT_URI = "vk54943948://vk.ru/blank.html"
    const val AUTHORIZATION_ENDPOINT = "https://id.vk.ru/authorize"
    const val SCOPE = "vkid.personal_info"

    data class Attempt(
        val codeVerifier: String,
        val state: String,
        val authorizationUrl: String
    )

    data class Callback(
        val code: String,
        val deviceId: String,
        val state: String
    )

    sealed interface CallbackResult {
        data class Success(val callback: Callback) : CallbackResult
        data class Failure(val reason: String) : CallbackResult
    }

    fun createAttempt(random: SecureRandom = SecureRandom()): Attempt {
        val verifier = randomToken(random, 32)
        val state = randomToken(random, 32)
        val challenge = Base64.getUrlEncoder().withoutPadding()
            .encodeToString(MessageDigest.getInstance("SHA-256")
                .digest(verifier.toByteArray(StandardCharsets.US_ASCII)))

        val parameters = linkedMapOf(
            "response_type" to "code",
            "client_id" to CLIENT_ID,
            "redirect_uri" to REDIRECT_URI,
            "scope" to SCOPE,
            "state" to state,
            "code_challenge" to challenge,
            "code_challenge_method" to "S256"
        )
        val query = parameters.entries.joinToString("&") { (key, value) ->
            "${encode(key)}=${encode(value)}"
        }
        return Attempt(verifier, state, "$AUTHORIZATION_ENDPOINT?$query")
    }

    fun parseCallback(rawUri: String, expectedState: String): CallbackResult {
        if (expectedState.isBlank()) return CallbackResult.Failure("missing_expected_state")

        val uri = runCatching { URI(rawUri) }.getOrNull()
            ?: return CallbackResult.Failure("invalid_uri")

        if (uri.scheme != "vk54943948" || uri.host != "vk.ru" || uri.path != "/blank.html") {
            return CallbackResult.Failure("redirect_uri_mismatch")
        }

        val values = parseQuery(uri.rawQuery.orEmpty())
        val returnedState = values["state"].orEmpty()
        val stateMatches = MessageDigest.isEqual(
            returnedState.toByteArray(StandardCharsets.UTF_8),
            expectedState.toByteArray(StandardCharsets.UTF_8)
        )
        if (!stateMatches) return CallbackResult.Failure("state_mismatch")

        values["error"]?.takeIf { it.isNotBlank() }?.let {
            return CallbackResult.Failure("authorization_error:$it")
        }

        val code = values["code"].orEmpty()
        val deviceId = values["device_id"].orEmpty()
        if (code.isBlank()) return CallbackResult.Failure("missing_code")
        if (deviceId.isBlank()) return CallbackResult.Failure("missing_device_id")

        return CallbackResult.Success(Callback(code, deviceId, returnedState))
    }

    private fun randomToken(random: SecureRandom, byteCount: Int): String {
        val bytes = ByteArray(byteCount)
        random.nextBytes(bytes)
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes)
    }

    private fun encode(value: String): String =
        URLEncoder.encode(value, StandardCharsets.UTF_8.name()).replace("+", "%20")

    private fun parseQuery(query: String): Map<String, String> {
        if (query.isBlank()) return emptyMap()
        return query.split("&").mapNotNull { part ->
            val separator = part.indexOf('=')
            if (separator < 0) return@mapNotNull null
            val key = URLDecoder.decode(part.substring(0, separator), StandardCharsets.UTF_8.name())
            val value = URLDecoder.decode(part.substring(separator + 1), StandardCharsets.UTF_8.name())
            key to value
        }.toMap()
    }
}
