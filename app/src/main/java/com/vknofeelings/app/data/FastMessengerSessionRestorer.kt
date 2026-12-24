package com.vknofeelings.app.data

import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.db.AccountsRepository

/**
 * Rehydrates a previously persisted Fast Messenger account for the existing
 * native messaging repositories. It only restores a locally stored account;
 * it never acquires, refreshes, or manufactures credentials.
 */
class FastMessengerSessionRestorer(
    private val accountsRepository: AccountsRepository
) {
    suspend fun restore(): Boolean {
        val currentUserId = UserConfig.currentUserId
        if (currentUserId <= 0L) return false

        val account = accountsRepository.getAccountById(currentUserId) ?: return false
        val accessToken = account.accessToken.takeIf(String::isNotBlank) ?: return false

        UserConfig.userId = account.userId
        UserConfig.accessToken = accessToken
        UserConfig.fastToken = account.fastToken
        UserConfig.trustedHash = account.trustedHash
        UserConfig.exchangeToken = account.exchangeToken
        return true
    }
}
