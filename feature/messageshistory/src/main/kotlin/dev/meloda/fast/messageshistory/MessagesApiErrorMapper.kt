package dev.meloda.fast.messageshistory

import dev.meloda.fast.data.State
import dev.meloda.fast.model.BaseError
import dev.meloda.fast.network.VkErrorCode

internal fun mapMessagesApiError(error: State.Error.ApiError): BaseError =
    when (error.errorCode) {
        VkErrorCode.USER_AUTHORIZATION_FAILED -> BaseError.SessionExpired
        VkErrorCode.NO_RIGHTS -> BaseError.MessagesAccessDenied
        VkErrorCode.ACCESS_DENIED -> when (error.errorSubcode) {
            1133, 1134 -> BaseError.MessagesAccessDenied
            else -> BaseError.PermissionDenied
        }
        else -> BaseError.SimpleError(error.errorMessage)
    }
