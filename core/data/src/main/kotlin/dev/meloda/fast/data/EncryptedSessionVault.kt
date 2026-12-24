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

/**
 * Per-account credential storage encrypted with an AES-GCM key held by Android Keystore.
 * Tokens are never written to preferences or Room in plaintext by this store.
 */
data class SessionCredentials(
    val accessToken: String,
    val fastToken: String?,
    val trustedHash: String?,
    val exchangeToken: String?
)

interface SessionVault {
    fun read(accountId: Long): SessionCredentials?
    fun write(accountId: Long, credentials: SessionCredentials)
    fun remove(accountId: Long)
}

class EncryptedSessionVault(context: Context) : SessionVault {

    private val preferences = context.applicationContext.getSharedPreferences(
        PREFERENCES_NAME,
        Context.MODE_PRIVATE
    )

    override fun read(accountId: Long): SessionCredentials? {
        require(accountId > 0L) { "accountId must be positive" }
        val encoded = preferences.getString(storageKey(accountId), null) ?: return null

        return try {
            val payload = Base64.decode(encoded, Base64.NO_WRAP)
            if (payload.size <= GCM_IV_SIZE) return null

            val iv = payload.copyOfRange(0, GCM_IV_SIZE)
            val encrypted = payload.copyOfRange(GCM_IV_SIZE, payload.size)
            val cipher = Cipher.getInstance(TRANSFORMATION)
            cipher.init(Cipher.DECRYPT_MODE, getOrCreateKey(), GCMParameterSpec(GCM_TAG_SIZE_BITS, iv))
            cipher.updateAAD(accountId.toString().toByteArray(StandardCharsets.UTF_8))

            val json = JSONObject(String(cipher.doFinal(encrypted), StandardCharsets.UTF_8))
            val accessToken = json.optString(KEY_ACCESS_TOKEN).takeIf(String::isNotBlank)
                ?: return null

            SessionCredentials(
                accessToken = accessToken,
                fastToken = json.optNullableString(KEY_FAST_TOKEN),
                trustedHash = json.optNullableString(KEY_TRUSTED_HASH),
                exchangeToken = json.optNullableString(KEY_EXCHANGE_TOKEN)
            )
        } catch (_: Exception) {
            // Corrupt or invalidated ciphertext must never be treated as a session.
            preferences.edit().remove(storageKey(accountId)).commit()
            null
        }
    }

    override fun write(accountId: Long, credentials: SessionCredentials) {
        require(accountId > 0L) { "accountId must be positive" }
        require(credentials.accessToken.isNotBlank()) { "accessToken must not be blank" }

        val json = JSONObject()
            .put(KEY_ACCESS_TOKEN, credentials.accessToken)
            .put(KEY_FAST_TOKEN, credentials.fastToken)
            .put(KEY_TRUSTED_HASH, credentials.trustedHash)
            .put(KEY_EXCHANGE_TOKEN, credentials.exchangeToken)

        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
        cipher.updateAAD(accountId.toString().toByteArray(StandardCharsets.UTF_8))
        val encrypted = cipher.doFinal(json.toString().toByteArray(StandardCharsets.UTF_8))
        val payload = cipher.iv + encrypted
        val saved = preferences.edit()
            .putString(storageKey(accountId), Base64.encodeToString(payload, Base64.NO_WRAP))
            .commit()

        check(saved) { "Unable to persist encrypted session" }
    }

    override fun remove(accountId: Long) {
        require(accountId > 0L) { "accountId must be positive" }
        preferences.edit().remove(storageKey(accountId)).commit()
    }

    @Synchronized
    private fun getOrCreateKey(): SecretKey {
        val keyStore = KeyStore.getInstance(ANDROID_KEY_STORE).apply { load(null) }
        (keyStore.getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }

        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEY_STORE)
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build()
        )
        return generator.generateKey()
    }

    private fun storageKey(accountId: Long) = "account_session_$accountId"

    private fun JSONObject.optNullableString(key: String): String? =
        if (isNull(key)) null else optString(key).takeIf(String::isNotEmpty)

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
    }
}
