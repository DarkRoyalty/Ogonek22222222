package com.vknofeelings.app.data.vk

import dev.meloda.fast.data.SessionVault
import dev.meloda.fast.data.VkIdOAuthCredentials
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import java.util.UUID

class VkIdAuthManager(private val sessionVault: SessionVault) {
    fun hasSession(userId: Long): Boolean = sessionVault.readVkId(userId) != null

    fun saveSession(userId: Long, accessToken: String, refreshToken: String, deviceId: String, expiresIn: Long, scope: String?) {
        require(userId > 0L)
        sessionVault.writeVkId(userId, VkIdOAuthCredentials(
            accessToken = accessToken,
            refreshToken = refreshToken,
            deviceId = deviceId,
            expiresAtMillis = if (expiresIn > 0L) System.currentTimeMillis() + expiresIn * 1_000L else 0L,
            scope = scope
        ))
    }

    suspend fun getValidAccessToken(userId: Long): String? = refreshMutex.withLock {
        val session = sessionVault.readVkId(userId) ?: return@withLock null
        if (session.expiresAtMillis == 0L || session.expiresAtMillis > System.currentTimeMillis() + REFRESH_EARLY_WINDOW_MS) {
            return@withLock session.accessToken
        }
        val refreshed = VkIdTokenExchangeClient().refresh(
            refreshToken = session.refreshToken,
            deviceId = session.deviceId,
            state = UUID.randomUUID().toString(),
            expectedUserId = userId
        ).getOrElse { throw it }
        sessionVault.writeVkId(userId, VkIdOAuthCredentials(
            accessToken = refreshed.accessToken,
            refreshToken = refreshed.refreshToken,
            deviceId = session.deviceId,
            expiresAtMillis = if (refreshed.expiresIn > 0L) System.currentTimeMillis() + refreshed.expiresIn * 1_000L else 0L,
            scope = refreshed.scope ?: session.scope
        ))
        refreshed.accessToken
    }

    fun clearSession(userId: Long) = sessionVault.removeVkId(userId)

    private companion object {
        val refreshMutex = Mutex()
        const val REFRESH_EARLY_WINDOW_MS = 60_000L
    }
}
