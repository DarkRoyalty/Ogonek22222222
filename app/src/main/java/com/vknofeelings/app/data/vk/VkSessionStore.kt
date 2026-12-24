package com.vknofeelings.app.data.vk

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * Stores VK credentials and pending OAuth values encrypted with Android Keystore.
 */
class VkSessionStore(context: Context) : VkAccessTokenProvider {
    private val preferences = context.applicationContext
        .getSharedPreferences("yagodka_vk_session", Context.MODE_PRIVATE)

    override fun getAccessToken(): String? = decrypt(KEY_IV, KEY_TOKEN)
    fun getRefreshToken(): String? = decrypt(KEY_REFRESH_IV, KEY_REFRESH_TOKEN)
    fun getDeviceId(): String? = decrypt(KEY_DEVICE_IV, KEY_DEVICE_ID)
    fun getUserId(): String? = decrypt(KEY_USER_ID_IV, KEY_USER_ID)
    fun getAccessTokenExpiresAtMillis(): Long = preferences.getLong(KEY_EXPIRES_AT, 0L)
    fun getPendingVerifier(): String? = decrypt(KEY_PENDING_VERIFIER_IV, KEY_PENDING_VERIFIER)
    fun getPendingState(): String? = decrypt(KEY_PENDING_STATE_IV, KEY_PENDING_STATE)

    fun saveAccessToken(accessToken: String) {
        require(accessToken.isNotBlank()) { "Access token must not be blank" }
        encrypt(KEY_IV, KEY_TOKEN, accessToken)
    }

    fun savePendingAttempt(verifier: String, state: String) {
        require(verifier.isNotBlank() && state.isNotBlank()) { "Pending OAuth values must not be blank" }
        encrypt(KEY_PENDING_VERIFIER_IV, KEY_PENDING_VERIFIER, verifier)
        encrypt(KEY_PENDING_STATE_IV, KEY_PENDING_STATE, state)
    }

    fun clearPendingAttempt() {
        preferences.edit()
            .remove(KEY_PENDING_VERIFIER_IV).remove(KEY_PENDING_VERIFIER)
            .remove(KEY_PENDING_STATE_IV).remove(KEY_PENDING_STATE)
            .apply()
    }

    fun saveOAuthSession(
        accessToken: String,
        refreshToken: String,
        deviceId: String,
        userId: String? = null,
        expiresInSeconds: Long = 0L,
        grantedScopes: String? = null
    ) {
        require(accessToken.isNotBlank() && refreshToken.isNotBlank() && deviceId.isNotBlank()) {
            "OAuth session fields must not be blank"
        }
        encrypt(KEY_IV, KEY_TOKEN, accessToken)
        encrypt(KEY_REFRESH_IV, KEY_REFRESH_TOKEN, refreshToken)
        encrypt(KEY_DEVICE_IV, KEY_DEVICE_ID, deviceId)
        if (!userId.isNullOrBlank()) encrypt(KEY_USER_ID_IV, KEY_USER_ID, userId)
        preferences.edit().putLong(
            KEY_EXPIRES_AT,
            if (expiresInSeconds > 0L) System.currentTimeMillis() + expiresInSeconds * 1_000L else 0L
        ).apply()
        grantedScopes?.takeIf { it.isNotBlank() }?.let { scopes ->
            preferences.edit().putString(KEY_GRANTED_SCOPES, scopes).apply()
        }
        clearPendingAttempt()
    }

    fun getGrantedScopes(): String? =
        preferences.getString(KEY_GRANTED_SCOPES, null)?.takeIf { it.isNotBlank() }

    fun clear() {
        preferences.edit().clear().apply()
    }

    private fun encrypt(ivKey: String, valueKey: String, value: String) {
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
        val encrypted = cipher.doFinal(value.toByteArray(Charsets.UTF_8))
        preferences.edit()
            .putString(ivKey, Base64.encodeToString(cipher.iv, Base64.NO_WRAP))
            .putString(valueKey, Base64.encodeToString(encrypted, Base64.NO_WRAP))
            .apply()
    }

    private fun decrypt(ivKey: String, valueKey: String): String? = runCatching {
        val encodedIv = preferences.getString(ivKey, null) ?: return null
        val encodedCiphertext = preferences.getString(valueKey, null) ?: return null
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(
            Cipher.DECRYPT_MODE,
            getOrCreateKey(),
            GCMParameterSpec(TAG_LENGTH_BITS, Base64.decode(encodedIv, Base64.NO_WRAP))
        )
        String(cipher.doFinal(Base64.decode(encodedCiphertext, Base64.NO_WRAP)), Charsets.UTF_8)
    }.getOrNull()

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
        const val KEY_PENDING_VERIFIER_IV = "pending_verifier_iv"
        const val KEY_PENDING_VERIFIER = "pending_verifier_ciphertext"
        const val KEY_PENDING_STATE_IV = "pending_state_iv"
        const val KEY_PENDING_STATE = "pending_state_ciphertext"
    }
}
