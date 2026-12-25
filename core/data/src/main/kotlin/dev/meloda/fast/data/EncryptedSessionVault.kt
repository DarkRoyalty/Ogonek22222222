package dev.meloda.fast.data

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONObject
import java.nio.charset.StandardCharsets
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

data class SessionCredentials(
    val accessToken: String,
    val fastToken: String?,
    val trustedHash: String?,
    val exchangeToken: String?
)

data class VkIdOAuthCredentials(
    val accessToken: String,
    val refreshToken: String,
    val deviceId: String,
    val expiresAtMillis: Long,
    val scope: String?
)

data class PendingVkIdAuthorization(
    val codeVerifier: String,
    val state: String
)

interface SessionVault {
    fun read(accountId: Long): SessionCredentials?
    fun write(accountId: Long, credentials: SessionCredentials)
    fun remove(accountId: Long)
    fun readVkId(accountId: Long): VkIdOAuthCredentials?
    fun writeVkId(accountId: Long, credentials: VkIdOAuthCredentials)
    fun removeVkId(accountId: Long)
    fun readPendingVkIdAuthorization(): PendingVkIdAuthorization?
    fun writePendingVkIdAuthorization(attempt: PendingVkIdAuthorization)
    fun clearPendingVkIdAuthorization()
}

class EncryptedSessionVault(context: Context) : SessionVault {
    private val preferences = context.applicationContext.getSharedPreferences(PREFERENCES_NAME, Context.MODE_PRIVATE)

    override fun read(accountId: Long): SessionCredentials? {
        require(accountId > 0L)
        val json = readEncrypted(storageKey(accountId), "legacy:$accountId") ?: return null
        val accessToken = json.optString(KEY_ACCESS_TOKEN).takeIf(String::isNotBlank) ?: return null
        return SessionCredentials(accessToken, json.optNullableString(KEY_FAST_TOKEN), json.optNullableString(KEY_TRUSTED_HASH), json.optNullableString(KEY_EXCHANGE_TOKEN))
    }

    override fun write(accountId: Long, credentials: SessionCredentials) {
        require(accountId > 0L && credentials.accessToken.isNotBlank())
        val json = JSONObject().put(KEY_ACCESS_TOKEN, credentials.accessToken).put(KEY_FAST_TOKEN, credentials.fastToken)
            .put(KEY_TRUSTED_HASH, credentials.trustedHash).put(KEY_EXCHANGE_TOKEN, credentials.exchangeToken)
        writeEncrypted(storageKey(accountId), "legacy:$accountId", json)
    }

    override fun remove(accountId: Long) {
        require(accountId > 0L)
        preferences.edit().remove(storageKey(accountId)).remove(vkIdStorageKey(accountId)).commit()
    }

    override fun readVkId(accountId: Long): VkIdOAuthCredentials? {
        require(accountId > 0L)
        val json = readEncrypted(vkIdStorageKey(accountId), "vkid:$accountId") ?: return null
        val access = json.optString("access_token").takeIf(String::isNotBlank) ?: return null
        val refresh = json.optString("refresh_token").takeIf(String::isNotBlank) ?: return null
        val device = json.optString("device_id").takeIf(String::isNotBlank) ?: return null
        return VkIdOAuthCredentials(access, refresh, device, json.optLong("expires_at"), json.optNullableString("scope"))
    }

    override fun writeVkId(accountId: Long, credentials: VkIdOAuthCredentials) {
        require(accountId > 0L && credentials.accessToken.isNotBlank() && credentials.refreshToken.isNotBlank() && credentials.deviceId.isNotBlank())
        val json = JSONObject().put("access_token", credentials.accessToken).put("refresh_token", credentials.refreshToken)
            .put("device_id", credentials.deviceId).put("expires_at", credentials.expiresAtMillis).put("scope", credentials.scope)
        writeEncrypted(vkIdStorageKey(accountId), "vkid:$accountId", json)
    }

    override fun removeVkId(accountId: Long) {
        require(accountId > 0L)
        preferences.edit().remove(vkIdStorageKey(accountId)).commit()
    }

    override fun readPendingVkIdAuthorization(): PendingVkIdAuthorization? {
        val json = readEncrypted(PENDING_KEY, PENDING_AAD) ?: return null
        val verifier = json.optString("verifier").takeIf(String::isNotBlank) ?: return null
        val state = json.optString("state").takeIf(String::isNotBlank) ?: return null
        return PendingVkIdAuthorization(verifier, state)
    }

    override fun writePendingVkIdAuthorization(attempt: PendingVkIdAuthorization) {
        require(attempt.codeVerifier.isNotBlank() && attempt.state.isNotBlank())
        writeEncrypted(PENDING_KEY, PENDING_AAD, JSONObject().put("verifier", attempt.codeVerifier).put("state", attempt.state))
    }

    override fun clearPendingVkIdAuthorization() {
        preferences.edit().remove(PENDING_KEY).commit()
    }

    private fun readEncrypted(key: String, aad: String): JSONObject? {
        val encoded = preferences.getString(key, null) ?: return null
        return try {
            val payload = Base64.decode(encoded, Base64.NO_WRAP)
            if (payload.size <= GCM_IV_SIZE) return null
            val iv = payload.copyOfRange(0, GCM_IV_SIZE)
            val encrypted = payload.copyOfRange(GCM_IV_SIZE, payload.size)
            val cipher = Cipher.getInstance(TRANSFORMATION)
            cipher.init(Cipher.DECRYPT_MODE, getOrCreateKey(), GCMParameterSpec(GCM_TAG_SIZE_BITS, iv))
            cipher.updateAAD(aad.toByteArray(StandardCharsets.UTF_8))
            JSONObject(String(cipher.doFinal(encrypted), StandardCharsets.UTF_8))
        } catch (_: Exception) {
            preferences.edit().remove(key).commit()
            null
        }
    }

    private fun writeEncrypted(key: String, aad: String, json: JSONObject) {
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
        cipher.updateAAD(aad.toByteArray(StandardCharsets.UTF_8))
        val encrypted = cipher.doFinal(json.toString().toByteArray(StandardCharsets.UTF_8))
        check(preferences.edit().putString(key, Base64.encodeToString(cipher.iv + encrypted, Base64.NO_WRAP)).commit()) {
            "Unable to persist encrypted session"
        }
    }

    @Synchronized
    private fun getOrCreateKey(): SecretKey {
        val keyStore = KeyStore.getInstance(ANDROID_KEY_STORE).apply { load(null) }
        (keyStore.getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }
        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEY_STORE)
        generator.init(KeyGenParameterSpec.Builder(KEY_ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true).build())
        return generator.generateKey()
    }

    private fun storageKey(accountId: Long) = "account_session_$accountId"
    private fun vkIdStorageKey(accountId: Long) = "vkid_session_$accountId"
    private fun JSONObject.optNullableString(key: String): String? = if (isNull(key)) null else optString(key).takeIf(String::isNotEmpty)

    private companion object {
        const val PREFERENCES_NAME = "yagodka_encrypted_sessions"
        const val ANDROID_KEY_STORE = "AndroidKeyStore"
        const val KEY_ALIAS = "yagodka.account.session.aes"
        const val TRANSFORMATION = "AES/GCM/NoPadding"
        const val GCM_IV_SIZE = 12
        const val GCM_TAG_SIZE_BITS = 128
        const val KEY_ACCESS_TOKEN = "access_token"
        const val KEY_FAST_TOKEN = "fast_token"
        const val KEY_TRUSTED_HASH = "trusted_hash"
        const val KEY_EXCHANGE_TOKEN = "exchange_token"
        const val PENDING_KEY = "vkid_pending_authorization"
        const val PENDING_AAD = "vkid:pending"
    }
}
