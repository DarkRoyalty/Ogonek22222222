package dev.meloda.fast.data

import dev.meloda.fast.datastore.AppSettings

object UserConfig {

    private const val ARG_CURRENT_USER_ID = "current_user_id"

    var currentUserId: Long = -1
        get() = AppSettings.getLong(ARG_CURRENT_USER_ID, -1)
        set(value) {
            field = value
            AppSettings.edit { putLong(ARG_CURRENT_USER_ID, value) }
        }

    var userId: Long = -1
    var accessToken: String = ""
    var fastToken: String? = ""
    var trustedHash: String? = null
    var exchangeToken: String? = null

    /**
     * Clears all in-memory legacy credentials and the persisted active account id.
     * This does not delete the account row from the local accounts database.
     */
    fun clear() {
        currentUserId = -1
        userId = -1
        accessToken = ""
        fastToken = null
        trustedHash = null
        exchangeToken = null
    }

    fun isLoggedIn(): Boolean {
        return currentUserId > 0 && userId > 0 && accessToken.isNotBlank()
    }
}
