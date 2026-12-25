package com.vknofeelings.app.data.vk

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class VkIdPkceTest {

    @Test
    fun acceptsCallbackOnlyWhenStateMatches() {
        val attempt = VkIdPkce.createAttempt()
        val callback = "vk54994063://vk.ru/blank.html?code=sample-code&device_id=device-123&state=${attempt.credentials.state}"

        val result = VkIdPkce.parseCallback(callback, attempt.credentials.state)

        assertTrue(result is VkIdPkce.CallbackResult.Success)
        val value = (result as VkIdPkce.CallbackResult.Success).value
        assertEquals("sample-code", value.code)
        assertEquals("device-123", value.deviceId)
    }

    @Test
    fun rejectsCallbackWithWrongState() {
        val result = VkIdPkce.parseCallback(
            "vk54994063://vk.ru/blank.html?code=sample-code&device_id=device-123&state=attacker-state",
            "expected-state"
        )

        assertEquals(
            VkIdPkce.CallbackResult.Failure("state_mismatch"),
            result
        )
    }

    @Test
    fun rejectsDuplicateStateParameters() {
        val result = VkIdPkce.parseCallback(
            "vk54994063://vk.ru/blank.html?code=sample-code&device_id=device-123&state=first&state=second",
            "first"
        )

        assertEquals(
            VkIdPkce.CallbackResult.Failure("duplicate_or_invalid_query_parameter"),
            result
        )
    }

    @Test
    fun rejectsCallbackFromUnexpectedScheme() {
        val result = VkIdPkce.parseCallback(
            "https://vk.ru/blank.html?code=sample-code&device_id=device-123&state=expected",
            "expected"
        )

        assertEquals(
            VkIdPkce.CallbackResult.Failure("redirect_uri_mismatch"),
            result
        )
    }

    @Test
    fun createsS256ChallengeWithoutExposingVerifierInUrl() {
        val attempt = VkIdPkce.createAttempt()

        assertTrue(attempt.authorizationUrl.contains("code_challenge_method=s256"))
        assertTrue(attempt.authorizationUrl.contains("code_challenge="))
        assertTrue(!attempt.authorizationUrl.contains(attempt.credentials.codeVerifier))
    }
}
