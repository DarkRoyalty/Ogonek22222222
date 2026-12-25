package com.vknofeelings.app.data.vk

import android.content.Context
import android.security.keystore.KeyProperties
import android.util.Base64
import dev.meloda.fast.data.SessionVault
import dev.meloda.fast.data.VkIdOAuthCredentials
import java.nio.charset.StandardCharsets
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * One-way compatibility reader for the encrypted VK ID session written by build 1090.
 * The legacy preferences are deliberately left untouched; migration writes the new vault first.
 */
class VkIdLegacySessionMigrator(context: Context, private val vault: SessionVault) {
    private val preferences = context.applicationContext.getSharedPreferences("yagodka_vk_session", Context.MODE_PRIVATE)

    fun migrateIfPresent(): Long? = runCatching {
        val token = decrypt(KEY_IV, KEY_TOKEN) ?: return null
        val refresh = decrypt(KEY_REFRESH_IV, KEY_REFRESH_TOKEN) ?: return null
        val deviceId = decrypt(KEY_DEVICE_IV, KEY_DEVICE_ID) ?: return null
        val userId = decrypt(KEY_USER_ID_IV, KEY_USER_ID)?.toLongOrNull()?.takeIf { it > 0L } ?: return null
        if (vault.readVkId(userId) != null) return userId

        val expiresAt = preferences.getLong(KEY_EXPIRES_AT, 0L)
        val scope = preferences.getString(KEY_GRANTED_SCOPES, null)?.takeIf(String::isNotBlank)
        vault.writeVkId(userId, VkIdOAuthCredentials(token, refresh, deviceId, expiresAt, scope))
        userId
    }.getOrNull()

    private fun decrypt(ivKey: String, valueKey: String): String? {
        val encodedIv = preferences.getString(ivKey, null) ?: return null
        val encodedCiphertext = preferences.getString(valueKey, null) ?: return null
        val keyStore = KeyStore.getInstance(ANDROID_KEY_STORE).apply { load(null) }
        val key = keyStore.getKey(KEY_ALIAS, null) as? SecretKey ?: return null
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.DECRYPT_MODE, key, GCMParameterSpec(TAG_LENGTH_BITS, Base64.decode(encodedIv, Base64.NO_WRAP)))
        return String(cipher.doFinal(Base64.decode(encodedCiphertext, Base64.NO_WRAP)), StandardCharsets.UTF_8)
    }

    private companion object {
        const val ANDROID_KEY_STORE = "AndroidKeyStore"
        const val KEY_ALIAS = "yagodka_vk_access_token"
        const val TRANSFORMATION = "AES/GCM/NoPadding"
        const val TAG_LENGTH_BITS = 128
        const val KEY_IV = "access_token_iv"
        const val KEY_TOKEN = "access_token_ciphertext"
        const val KEY_REFRESH_IV = "refresh_token_iv"
        const val KEY_REFRESH_TOKEN = "refresh_token_ciphertext"
        const val KEY_DEVICE_IV = "device_id_iv"
        const val KEY_DEVICE_ID = "device_id_ciphertext"
        const val KEY_USER_ID_IV = "user_id_iv"
        const val KEY_USER_ID = "user_id_ciphertext"
        const val KEY_EXPIRES_AT = "access_token_expires_at"
        const val KEY_GRANTED_SCOPES = "granted_oauth_scopes"
    }
}
