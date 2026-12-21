package com.vknofeelings.app.data.vk

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.URI
import java.net.URLDecoder
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.util.Base64

class VkIdPkcePrototypeTest {
    @Test
    fun createsAuthorizationUrlWithS256ChallengeAndVkSdkParameters() {
        val attempt = VkIdPkcePrototype.createAttempt()
        val uri = URI(attempt.authorizationUrl)
        val query = uri.rawQuery.split("&").associate {
            val pair = it.split("=", limit = 2)
            URLDecoder.decode(pair[0], StandardCharsets.UTF_8.name()) to
                URLDecoder.decode(pair[1], StandardCharsets.UTF_8.name())
        }
        val expectedChallenge = Base64.getUrlEncoder().withoutPadding()
            .encodeToString(MessageDigest.getInstance("SHA-256")
                .digest(attempt.codeVerifier.toByteArray(StandardCharsets.US_ASCII)))

        assertEquals("https", uri.scheme)
        assertEquals("id.vk.ru", uri.host)
        assertEquals("code", query["response_type"])
        assertEquals(VkIdPkcePrototype.CLIENT_ID, query["client_id"])
        assertEquals(VkIdPkcePrototype.CLIENT_ID, query["app_id"])
        assertEquals("vkid", query["sdk_type"])
        assertEquals(VkIdPkcePrototype.REDIRECT_URI, query["redirect_uri"])
        assertEquals("s256", query["code_challenge_method"])
        assertEquals(expectedChallenge, query["code_challenge"])
        assertFalse(query.containsKey("client_secret"))
    }

    @Test
    fun acceptsCallbackOnlyWhenStateAndRequiredFieldsMatch() {
        val attempt = VkIdPkcePrototype.createAttempt()
        val result = VkIdPkcePrototype.parseCallback(
            "${VkIdPkcePrototype.REDIRECT_URI}?code=sample-code&device_id=sample-device&state=${attempt.state}",
            attempt.state
        )
        assertTrue(result is VkIdPkcePrototype.CallbackResult.Success)
        val callback = (result as VkIdPkcePrototype.CallbackResult.Success).callback
        assertEquals("sample-code", callback.code)
        assertEquals("sample-device", callback.deviceId)
    }

    @Test
    fun rejectsStateMismatch() {
        val result = VkIdPkcePrototype.parseCallback(
            "${VkIdPkcePrototype.REDIRECT_URI}?code=sample-code&device_id=sample-device&state=wrong",
            "expected"
        )
        assertEquals(VkIdPkcePrototype.CallbackResult.Failure("state_mismatch"), result)
    }

    @Test
    fun rejectsWrongRedirectAndMissingDeviceId() {
        assertEquals(
            VkIdPkcePrototype.CallbackResult.Failure("redirect_uri_mismatch"),
            VkIdPkcePrototype.parseCallback("https://example.com/callback?state=s", "s")
        )
        assertEquals(
            VkIdPkcePrototype.CallbackResult.Failure("missing_device_id"),
            VkIdPkcePrototype.parseCallback("${VkIdPkcePrototype.REDIRECT_URI}?code=c&state=s", "s")
        )
    }
}
