package com.vknofeelings.app.data

import dev.meloda.fast.data.AccountSessionContext
import dev.meloda.fast.data.SessionCredentials
import dev.meloda.fast.data.SessionVault
import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.data.db.AccountsRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Restores the selected native account from the encrypted per-account vault.
 * One-time migration imports old Room credentials into Android Keystore-backed
 * storage before clearing the plaintext legacy columns.
 */
class FastMessengerSessionRestorer(
    private val accountsRepository: AccountsRepository,
    private val sessionVault: SessionVault,
    private val accountSessionContext: AccountSessionContext
) {
    suspend fun restore(accountId: Long = UserConfig.currentUserId): Boolean = withContext(Dispatchers.IO) {
        if (accountId <= 0L) return@withContext false

        val account = accountsRepository.getAccountById(accountId)
            ?: return@withContext false
        val credentials = sessionVault.read(accountId) ?: run {
            val legacyAccessToken = account.accessToken.takeIf(String::isNotBlank)
                ?: return@withContext false

            SessionCredentials(
                accessToken = legacyAccessToken,
                fastToken = account.fastToken,
                trustedHash = account.trustedHash,
                exchangeToken = account.exchangeToken
            ).also { migrated ->
                // Persist encrypted credentials first; only then erase the legacy copy.
                sessionVault.write(accountId, migrated)
            }
        }

        accountsRepository.clearLegacyCredentials(accountId)

        UserConfig.currentUserId = accountId
        UserConfig.userId = account.userId
        UserConfig.accessToken = credentials.accessToken
        UserConfig.fastToken = credentials.fastToken
        UserConfig.trustedHash = credentials.trustedHash
        UserConfig.exchangeToken = credentials.exchangeToken
        accountSessionContext.activate(accountId)
        true
    }
}
