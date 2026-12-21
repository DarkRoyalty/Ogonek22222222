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
 * Stores VK credentials encrypted with a non-exportable Android Keystore key.
 * Plaintext credentials are never written to preferences or logs.
 */
class VkSessionStore(context: Context) : VkAccessTokenProvider {
    private val preferences = context.applicationContext
        .getSharedPreferences("yagodka_vk_session", Context.MODE_PRIVATE)

    override fun getAccessToken(): String? = decrypt(KEY_IV, KEY_TOKEN)

    fun getRefreshToken(): String? = decrypt(KEY_REFRESH_IV, KEY_REFRESH_TOKEN)
    fun getDeviceId(): String? = decrypt(KEY_DEVICE_IV, KEY_DEVICE_ID)

    fun saveAccessToken(accessToken: String) {
        require(accessToken.isNotBlank()) { "Access token must not be blank" }
        encrypt(KEY_IV, KEY_TOKEN, accessToken)
    }

    fun saveOAuthSession(accessToken: String, refreshToken: String, deviceId: String) {
        require(accessToken.isNotBlank() && refreshToken.isNotBlank() && deviceId.isNotBlank()) {
            "OAuth session fields must not be blank"
        }
        encrypt(KEY_IV, KEY_TOKEN, accessToken)
        encrypt(KEY_REFRESH_IV, KEY_REFRESH_TOKEN, refreshToken)
        encrypt(KEY_DEVICE_IV, KEY_DEVICE_ID, deviceId)
    }

    fun clear() {
        preferences.edit()
            .remove(KEY_IV).remove(KEY_TOKEN)
            .remove(KEY_REFRESH_IV).remove(KEY_REFRESH_TOKEN)
            .remove(KEY_DEVICE_IV).remove(KEY_DEVICE_ID)
            .apply()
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
    }
}
