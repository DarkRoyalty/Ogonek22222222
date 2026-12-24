package com.vknofeelings.app.data.vk

import android.content.Context
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import dev.meloda.fast.data.UserConfig
import java.util.UUID

/**
 * Single coordinator for the native VK ID session.
 * Refresh is serialized so parallel screens cannot rotate the same refresh token twice.
 */
class VkAuthManager(context: Context) : VkAccessTokenProvider {
    val sessionStore = VkSessionStore(context.applicationContext)

    override fun getAccessToken(): String? =
        sessionStore.getAccessToken()?.takeIf { it.isNotBlank() }

    suspend fun getValidAccessToken(): String? = refreshMutex.withLock {
        val accessToken = getAccessToken() ?: return@withLock null
        val expiresAt = sessionStore.getAccessTokenExpiresAtMillis()
        if (expiresAt > System.currentTimeMillis() + REFRESH_EARLY_WINDOW_MS) {
            return@withLock accessToken
        }

        val refreshToken = sessionStore.getRefreshToken()
            ?.takeIf { it.isNotBlank() }
            ?: throw IllegalStateException("VK ID refresh token is missing")
        val deviceId = sessionStore.getDeviceId()
            ?.takeIf { it.isNotBlank() }
            ?: throw IllegalStateException("VK ID device identifier is missing")

        val refreshed = VkIdTokenExchangeClient().refresh(
            refreshToken = refreshToken,
            deviceId = deviceId,
            state = UUID.randomUUID().toString()
        ).getOrElse { throw it }

        sessionStore.saveOAuthSession(
            accessToken = refreshed.accessToken,
            refreshToken = refreshed.refreshToken.ifBlank { refreshToken },
            deviceId = deviceId,
            userId = sessionStore.getUserId(),
            expiresInSeconds = refreshed.expiresIn,
            grantedScopes = refreshed.scope
        )
        syncLegacySession()
        refreshed.accessToken
    }

    fun restoreLegacySession() {
        syncLegacySession()
    }

    fun clearSession() {
        sessionStore.clear()
        UserConfig.clear()
    }

    private fun syncLegacySession() {
        val token = getAccessToken() ?: return
        UserConfig.accessToken = token
        sessionStore.getUserId()?.toLongOrNull()?.let { userId ->
            UserConfig.userId = userId
            UserConfig.currentUserId = userId
        }
    }

    private companion object {
        val refreshMutex = Mutex()
        const val REFRESH_EARLY_WINDOW_MS = 60_000L
    }
}
