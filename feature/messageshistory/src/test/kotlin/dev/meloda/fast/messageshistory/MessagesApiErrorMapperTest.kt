package dev.meloda.fast.messageshistory

import dev.meloda.fast.data.State
import dev.meloda.fast.model.BaseError
import dev.meloda.fast.network.VkErrorCode
import org.junit.Assert.assertEquals
import org.junit.Test

class MessagesApiErrorMapperTest {

    @Test
    fun noRightsMapsToMessagesAccessDenied() {
        assertEquals(
            BaseError.MessagesAccessDenied,
            mapMessagesApiError(apiError(VkErrorCode.NO_RIGHTS))
        )
    }

    @Test
    fun methodPermissionDeniedMapsToMessagesAccessDenied() {
        assertEquals(
            BaseError.MessagesAccessDenied,
            mapMessagesApiError(apiError(VkErrorCode.ACCESS_DENIED, 1133))
        )
    }

    @Test
    fun appTypePermissionDeniedMapsToMessagesAccessDenied() {
        assertEquals(
            BaseError.MessagesAccessDenied,
            mapMessagesApiError(apiError(VkErrorCode.ACCESS_DENIED, 1134))
        )
    }

    @Test
    fun unknownAccessDeniedSubcodeRemainsGenericPermissionDenied() {
        assertEquals(
            BaseError.PermissionDenied,
            mapMessagesApiError(apiError(VkErrorCode.ACCESS_DENIED, 9999))
        )
    }

    @Test
    fun unrelatedApiErrorPreservesServerMessage() {
        assertEquals(
            BaseError.SimpleError("temporary error"),
            mapMessagesApiError(apiError(VkErrorCode.INTERNAL_SERVER_ERROR, message = "temporary error"))
        )
    }

    private fun apiError(
        code: VkErrorCode,
        subcode: Int? = null,
        message: String = "denied"
    ) = State.Error.ApiError(
        errorCode = code,
        errorMessage = message,
        errorSubcode = subcode
    )
}
