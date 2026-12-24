package com.vknofeelings.app.account

import android.content.Context
import android.content.SharedPreferences
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.nio.charset.StandardCharsets
import java.security.KeyStore
import java.security.MessageDigest
import java.util.UUID
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Account metadata never contains credentials. */
data class VkAccountSummary(
    val accountId: String,
    val vkUserId: Long?,
    val displayName: String,
    val avatarUrl: String?,
    val createdAtEpochMillis: Long,
)

data class VkOfficialTokenBundle(
    val accessToken: String,
    val refreshToken: String?,
    /** Unix epoch seconds; null means the official provider supplied no expiry. */
    val expiresAtEpochSeconds: Long?,
)

sealed interface VkTokenState {
    data class Available(val accessToken: String) : VkTokenState
    data object Missing : VkTokenState
    data object Expired : VkTokenState
    data object RefreshUnavailable : VkTokenState
}

/**
 * Implement only when the configured official VK OAuth flow explicitly
 * supports refresh tokens. This interface does not define an OAuth endpoint.
 */
fun interface VkOfficialTokenRefresher {
    suspend fun refresh(refreshToken: String): VkOfficialTokenBundle?
}

/**
 * AES-GCM token storage backed by an Android Keystore key.
 * Account ID is authenticated as additional data, so ciphertext cannot be
 * copied between account entries. WebView cookies/tokens never enter this store.
 */
class VkOfficialTokenStore(context: Context) {
    private val preferences: SharedPreferences =
        context.applicationContext.getSharedPreferences(PREFERENCES_NAME, Context.MODE_PRIVATE)

    @Synchronized
    fun put(accountId: String, bundle: VkOfficialTokenBundle) {
        require(accountId.isNotBlank())
        require(bundle.accessToken.isNotBlank())

        val plainText = JSONObject()
            .put("access_token", bundle.accessToken)
            .put("refresh_token", bundle.refreshToken)
            .put("expires_at", bundle.expiresAtEpochSeconds)
            .toString()
            .toByteArray(StandardCharsets.UTF_8)

        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
        cipher.updateAAD(accountId.toByteArray(StandardCharsets.UTF_8))
        val encrypted = cipher.doFinal(plainText)
        val encoded = Base64.encodeToString(cipher.iv, Base64.NO_WRAP) + "." +
            Base64.encodeToString(encrypted, Base64.NO_WRAP)

        check(preferences.edit().putString(tokenKey(accountId), encoded).commit()) {
            "Unable to persist encrypted VK token"
        }
    }

    @Synchronized
    fun get(accountId: String): VkOfficialTokenBundle? {
        require(accountId.isNotBlank())
        val encoded = preferences.getString(tokenKey(accountId), null) ?: return null

        return try {
            val parts = encoded.split('.', limit = 2)
            require(parts.size == 2)
            val iv = Base64.decode(parts[0], Base64.NO_WRAP)
            val ciphertext = Base64.decode(parts[1], Base64.NO_WRAP)
            val cipher = Cipher.getInstance(TRANSFORMATION)
            cipher.init(Cipher.DECRYPT_MODE, getOrCreateKey(), GCMParameterSpec(TAG_LENGTH_BITS, iv))
            cipher.updateAAD(accountId.toByteArray(StandardCharsets.UTF_8))
            val json = JSONObject(String(cipher.doFinal(ciphertext), StandardCharsets.UTF_8))
            val accessToken = json.optString("access_token").takeIf(String::isNotBlank)
            if (accessToken == null) {
                delete(accountId)
                null
            } else {
                VkOfficialTokenBundle(
                    accessToken = accessToken,
                    refreshToken = json.optString("refresh_token").takeIf(String::isNotBlank),
                    expiresAtEpochSeconds = if (json.isNull("expires_at")) null else json.optLong("expires_at"),
                )
            }
        } catch (_: Exception) {
            // Corrupt or invalidated ciphertext never falls back to plaintext.
            delete(accountId)
            null
        }
    }

    @Synchronized
    fun delete(accountId: String) {
        preferences.edit().remove(tokenKey(accountId)).commit()
    }

    private fun getOrCreateKey(): SecretKey {
        val keyStore = KeyStore.getInstance(ANDROID_KEY_STORE).apply { load(null) }
        (keyStore.getEntry(KEY_ALIAS, null) as? KeyStore.SecretKeyEntry)?.let { return it.secretKey }

        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEY_STORE)
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT,
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build(),
        )
        return generator.generateKey()
    }

    private fun tokenKey(accountId: String) = "vk_official_token:$accountId"

    private companion object {
        const val PREFERENCES_NAME = "yagodka_vk_official_tokens"
        const val ANDROID_KEY_STORE = "AndroidKeyStore"
        const val KEY_ALIAS = "yagodka_vk_official_token_v1"
        const val TRANSFORMATION = "AES/GCM/NoPadding"
        const val TAG_LENGTH_BITS = 128
    }
}

/** Owns account metadata and the active account pointer. */
class VkAccountManager(context: Context, private val tokenStore: VkOfficialTokenStore) {
    private val preferences: SharedPreferences =
        context.applicationContext.getSharedPreferences(PREFERENCES_NAME, Context.MODE_PRIVATE)

    @Synchronized
    fun getAccounts(): List<VkAccountSummary> = readAccounts()

    @Synchronized
    fun getActiveAccount(): VkAccountSummary? {
        val activeId = preferences.getString(KEY_ACTIVE_ACCOUNT, null) ?: return null
        return readAccounts().firstOrNull { it.accountId == activeId }
    }

    @Synchronized
    fun upsertAccount(
        vkUserId: Long?,
        displayName: String,
        avatarUrl: String? = null,
    ): VkAccountSummary {
        require(displayName.isNotBlank())
        val existing = vkUserId?.let { id -> readAccounts().firstOrNull { it.vkUserId == id } }
        val account = VkAccountSummary(
            accountId = existing?.accountId ?: UUID.randomUUID().toString(),
            vkUserId = vkUserId,
            displayName = displayName,
            avatarUrl = avatarUrl,
            createdAtEpochMillis = existing?.createdAtEpochMillis ?: System.currentTimeMillis(),
        )
        writeAccounts(readAccounts().filterNot { it.accountId == account.accountId } + account)
        if (preferences.getString(KEY_ACTIVE_ACCOUNT, null) == null) {
            preferences.edit().putString(KEY_ACTIVE_ACCOUNT, account.accountId).apply()
        }
        return account
    }

    @Synchronized
    fun activate(accountId: String): Boolean {
        if (readAccounts().none { it.accountId == accountId }) return false
        preferences.edit().putString(KEY_ACTIVE_ACCOUNT, accountId).apply()
        return true
    }

    @Synchronized
    fun remove(accountId: String) {
        val remaining = readAccounts().filterNot { it.accountId == accountId }
        writeAccounts(remaining)
        tokenStore.delete(accountId)
        if (preferences.getString(KEY_ACTIVE_ACCOUNT, null) == accountId) {
            preferences.edit()
                .putString(KEY_ACTIVE_ACCOUNT, remaining.firstOrNull()?.accountId)
                .apply()
        }
    }

    private fun readAccounts(): List<VkAccountSummary> {
        val json = preferences.getString(KEY_ACCOUNTS, null) ?: return emptyList()
        return runCatching {
            val array = JSONArray(json)
            buildList {
                for (index in 0 until array.length()) {
                    val item = array.getJSONObject(index)
                    add(
                        VkAccountSummary(
                            accountId = item.getString("account_id"),
                            vkUserId = if (item.isNull("vk_user_id")) null else item.getLong("vk_user_id"),
                            displayName = item.getString("display_name"),
                            avatarUrl = item.optString("avatar_url").takeIf(String::isNotBlank),
                            createdAtEpochMillis = item.getLong("created_at"),
                        ),
                    )
                }
            }
        }.getOrDefault(emptyList())
    }

    private fun writeAccounts(accounts: List<VkAccountSummary>) {
        val array = JSONArray()
        accounts.forEach { account ->
            array.put(
                JSONObject()
                    .put("account_id", account.accountId)
                    .put("vk_user_id", account.vkUserId)
                    .put("display_name", account.displayName)
                    .put("avatar_url", account.avatarUrl)
                    .put("created_at", account.createdAtEpochMillis),
            )
        }
        check(preferences.edit().putString(KEY_ACCOUNTS, array.toString()).commit()) {
            "Unable to persist VK account metadata"
        }
    }

    private companion object {
        const val PREFERENCES_NAME = "yagodka_vk_accounts"
        const val KEY_ACCOUNTS = "accounts"
        const val KEY_ACTIVE_ACCOUNT = "active_account_id"
    }
}

/**
 * Resolves only the official token stored for the selected account.
 * It never consults UserConfig, Fast Messenger credentials, or WebView state.
 */
class VkTokenManager(private val tokenStore: VkOfficialTokenStore) {
    suspend fun resolve(
        accountId: String,
        refresher: VkOfficialTokenRefresher? = null,
        nowEpochSeconds: Long = System.currentTimeMillis() / 1_000L,
    ): VkTokenState {
        val bundle = tokenStore.get(accountId) ?: return VkTokenState.Missing
        if (bundle.expiresAtEpochSeconds == null ||
            bundle.expiresAtEpochSeconds > nowEpochSeconds + EXPIRY_SKEW_SECONDS
        ) {
            return VkTokenState.Available(bundle.accessToken)
        }

        val refreshToken = bundle.refreshToken ?: return VkTokenState.Expired
        val officialRefresher = refresher ?: return VkTokenState.RefreshUnavailable
        val refreshed = runCatching { officialRefresher.refresh(refreshToken) }.getOrNull()
            ?: return VkTokenState.Expired
        if (refreshed.accessToken.isBlank()) return VkTokenState.Expired

        tokenStore.put(accountId, refreshed)
        return VkTokenState.Available(refreshed.accessToken)
    }

    private companion object {
        const val EXPIRY_SKEW_SECONDS = 60L
    }
}

/**
 * Namespaced preferences for newly migrated account-owned local data.
 * Existing global stores are not silently re-keyed by this helper.
 */
class AccountScopedPreferences(context: Context) {
    private val appContext = context.applicationContext

    fun get(accountId: String): SharedPreferences {
        require(accountId.isNotBlank())
        val digest = MessageDigest.getInstance("SHA-256")
            .digest(accountId.toByteArray(StandardCharsets.UTF_8))
        val suffix = digest.take(12).joinToString("") { "%02x".format(it) }
        return appContext.getSharedPreferences("yagodka_account_$suffix", Context.MODE_PRIVATE)
    }
}
