package dev.meloda.fast.network

import org.junit.Assert.assertEquals
import org.junit.Test

class RestApiErrorTest {

    @Test
    fun mapsErrorSubcodeIntoDomainModel() {
        val domain = RestApiError(
            errorCode = 15,
            errorMsg = "Access denied",
            errorSubcode = 1133
        ).toDomain()

        assertEquals(15, domain.code)
        assertEquals("Access denied", domain.message)
        assertEquals(1133, domain.subcode)
    }

    @Test
    fun missingErrorSubcodeRemainsNull() {
        val domain = RestApiError(
            errorCode = 7,
            errorMsg = "Permission denied"
        ).toDomain()

        assertEquals(null, domain.subcode)
    }
}
