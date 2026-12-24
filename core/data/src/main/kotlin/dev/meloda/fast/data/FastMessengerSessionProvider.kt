package dev.meloda.fast.data

/**
 * Token type reserved for the legacy Fast Messenger session.
 *
 * A VK ID access token must never be wrapped in this type: VK ID authentication
 * and legacy VK API method permissions are separate mechanisms.
 */
@JvmInline
value class FastMessengerAccessToken private constructor(val value: String) {
    companion object {
        fun from(value: String?): FastMessengerAccessToken? =
            value?.takeIf(String::isNotBlank)?.let(::FastMessengerAccessToken)
    }
}

/**
 * Supplies credentials only for the Fast Messenger messaging data layer.
 */
fun interface FastMessengerSessionProvider {
    fun getAccessToken(): FastMessengerAccessToken?
}

/**
 * Adapter for the existing legacy session holder.
 *
 * It does not create, refresh, or obtain credentials. With legacy auth disabled,
 * this returns null unless a separately approved authentication flow populates
 * UserConfig.accessToken.
 */
class UserConfigFastMessengerSessionProvider : FastMessengerSessionProvider {
    override fun getAccessToken(): FastMessengerAccessToken? =
        FastMessengerAccessToken.from(UserConfig.accessToken)
}
