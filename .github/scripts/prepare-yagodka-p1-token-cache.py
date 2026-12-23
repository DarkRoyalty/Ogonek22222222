#!/usr/bin/env python3
"""Apply P1 account-token encryption and account-scoped cache clearing."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    return (root / relative).read_text(encoding="utf-8")


def write(relative: str, value: str) -> None:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(value, encoding="utf-8")


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    source = read(relative)
    count = source.count(old)
    if count == 1:
        write(relative, source.replace(old, new, 1))
    elif count == 0 and new in source:
        return
    else:
        raise RuntimeError(f"{label}: expected one anchor in {relative}, found {count}")


# AccountsRepositoryImpl calls RoomDatabase.clearAllTables() through the
# CacheDatabase type, so core:data must see Room's inherited supertype directly.
replace_once(
    "core/data/build.gradle.kts",
    "    implementation(libs.koin.android)\n",
    "    implementation(libs.koin.android)\n"
    "    implementation(libs.room.runtime)\n",
    "add Room runtime to the direct core:data compile classpath"
)

# Tokens are encrypted before Room writes and transparently migrated when
# legacy plaintext records are read. The AES key never leaves Android Keystore.
cipher_path = "core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountTokenCipher.kt"
cipher_source = """package dev.meloda.fast.data.db

import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.nio.charset.StandardCharsets
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

internal object AccountTokenCipher {
    private const val KEY_ALIAS = "yagodka_account_tokens_v1"
    private const val PREFIX = "enc:v1:"
    private const val TRANSFORMATION = "AES/GCM/NoPadding"
    private const val IV_LENGTH = 12
    private const val TAG_LENGTH_BITS = 128
    private const val KEYSTORE = "AndroidKeyStore"

    fun encrypt(value: String?): String? {
        if (value.isNullOrEmpty() || value.startsWith(PREFIX)) return value

        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
        val encrypted = cipher.doFinal(value.toByteArray(StandardCharsets.UTF_8))
        val payload = cipher.iv + encrypted
        return PREFIX + Base64.encodeToString(payload, Base64.NO_WRAP)
    }

    fun needsEncryption(value: String?): Boolean =
        !value.isNullOrEmpty() && !value.startsWith(PREFIX)

    fun decrypt(value: String?): String? {
        if (value.isNullOrEmpty() || !value.startsWith(PREFIX)) return value

        val payload = Base64.decode(value.removePrefix(PREFIX), Base64.NO_WRAP)
        require(payload.size > IV_LENGTH) { "Encrypted account token payload is invalid" }

        val iv = payload.copyOfRange(0, IV_LENGTH)
        val ciphertext = payload.copyOfRange(IV_LENGTH, payload.size)
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(
            Cipher.DECRYPT_MODE,
            getOrCreateKey(),
            GCMParameterSpec(TAG_LENGTH_BITS, iv)
        )
        return String(cipher.doFinal(ciphertext), StandardCharsets.UTF_8)
    }

    @Synchronized
    private fun getOrCreateKey(): SecretKey {
        val keyStore = KeyStore.getInstance(KEYSTORE).apply { load(null) }
        (keyStore.getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }

        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, KEYSTORE)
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
}
"""
write(cipher_path, cipher_source)

# Repository boundary keeps plaintext DTOs in memory but stores only encrypted
# token strings in Room. Legacy plaintext rows are re-encrypted on first read.
repo_path = "core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepository.kt"
replace_once(
    repo_path,
    "    suspend fun storeAccounts(accounts: List<AccountEntity>)\n",
    "    suspend fun storeAccounts(accounts: List<AccountEntity>)\n\n"
    "    suspend fun clearAccountScopedCache()\n"
    ,
    "extend account repository contract"
)

repo_impl_path = "core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepositoryImpl.kt"
repo_impl = """package dev.meloda.fast.data.db

import dev.meloda.fast.data.VkMemoryCache
import dev.meloda.fast.database.CacheDatabase
import dev.meloda.fast.database.dao.AccountDao
import dev.meloda.fast.model.database.AccountEntity

class AccountsRepositoryImpl(
    private val accountDao: AccountDao,
    private val cacheDatabase: CacheDatabase
) : AccountsRepository {

    override suspend fun getAccounts(): List<AccountEntity> =
        accountDao.getAll().map { decryptAndMigrate(it) }

    override suspend fun getAccountById(userId: Long): AccountEntity? =
        accountDao.getById(userId)?.let { decryptAndMigrate(it) }

    override suspend fun storeAccounts(accounts: List<AccountEntity>) {
        accountDao.insertAll(accounts.map(::encryptEntity))
    }

    override suspend fun clearAccountScopedCache() {
        cacheDatabase.clearAllTables()
        VkMemoryCache.clear()
    }

    private suspend fun decryptAndMigrate(entity: AccountEntity): AccountEntity {
        val decrypted = entity.copy(
            accessToken = AccountTokenCipher.decrypt(entity.accessToken).orEmpty(),
            fastToken = AccountTokenCipher.decrypt(entity.fastToken),
            trustedHash = AccountTokenCipher.decrypt(entity.trustedHash),
            exchangeToken = AccountTokenCipher.decrypt(entity.exchangeToken)
        )
        val needsMigration =
            AccountTokenCipher.needsEncryption(entity.accessToken) ||
            AccountTokenCipher.needsEncryption(entity.fastToken) ||
            AccountTokenCipher.needsEncryption(entity.trustedHash) ||
            AccountTokenCipher.needsEncryption(entity.exchangeToken)
        if (needsMigration) {
            accountDao.insert(encryptEntity(decrypted))
        }
        return decrypted
    }

    private fun encryptEntity(entity: AccountEntity): AccountEntity = entity.copy(
        accessToken = AccountTokenCipher.encrypt(entity.accessToken).orEmpty(),
        fastToken = AccountTokenCipher.encrypt(entity.fastToken),
        trustedHash = AccountTokenCipher.encrypt(entity.trustedHash),
        exchangeToken = AccountTokenCipher.encrypt(entity.exchangeToken)
    )
}
"""
write(repo_impl_path, repo_impl)

# Clear all shared persistent and in-memory caches whenever the active account
# changes, and on logout. This prevents one account's private conversations
# from being shown under another account without changing VK/API behavior.
memory_path = "core/data/src/main/kotlin/dev/meloda/fast/data/VkMemoryCache.kt"
replace_once(
    memory_path,
    "object VkMemoryCache {\n\n",
    "object VkMemoryCache {\n\n"
    "    fun clear() {\n"
    "        users.clear()\n"
    "        groups.clear()\n"
    "        messages.clear()\n"
    "        convos.clear()\n"
    "        contacts.clear()\n"
    "    }\n\n",
    "add in-memory cache clear"
)

login_path = "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/LoginViewModel.kt"
replace_once(
    login_path,
    "                        val currentAccount = AccountDto(\n",
    "                        if (UserConfig.currentUserId != userId) {\n"
    "                            accountsRepository.clearAccountScopedCache()\n"
    "                        }\n\n"
    "                        val currentAccount = AccountDto(\n",
    "clear cache before login account switch"
)

settings_path = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt"
replace_once(
    settings_path,
    "                                UserConfig.currentUserId = user.id\n",
    "                                if (UserConfig.currentUserId != user.id) {\n"
    "                                    accountsRepository.clearAccountScopedCache()\n"
    "                                }\n"
    "                                UserConfig.currentUserId = user.id\n",
    "clear cache before imported account switch"
)
replace_once(
    settings_path,
    "    private fun onLogOutAlertPositiveClick() {\n"
    "        viewModelScope.launch(Dispatchers.IO) {\n"
    "            accountsRepository.storeAccounts(\n",
    "    private fun onLogOutAlertPositiveClick() {\n"
    "        viewModelScope.launch(Dispatchers.IO) {\n"
    "            accountsRepository.clearAccountScopedCache()\n"
    "            accountsRepository.storeAccounts(\n",
    "clear account cache on logout"
)

# Message retry/idempotency is intentionally excluded from this PR.

# Do not leave secondary credentials in the process-global config after logout.
user_config_path = "core/data/src/main/kotlin/dev/meloda/fast/data/UserConfig.kt"
replace_once(
    user_config_path,
    '        fastToken = ""\n'
    '        userId = -1\n',
    '        fastToken = ""\n'
    '        trustedHash = null\n'
    '        exchangeToken = null\n'
    '        userId = -1\n',
    "clear all in-memory account credentials on logout"
)

# Prevent accidental logging of Room account entities from exposing tokens.
entity_path = "core/model/src/main/kotlin/dev/meloda/fast/model/database/AccountEntity.kt"
replace_once(
    entity_path,
    "    )\n}\n",
    "    )\n\n"
    "    override fun toString(): String =\n"
    "        \"AccountEntity(userId=$userId, accessToken=[REDACTED], fastToken=[REDACTED], \" +\n"
    "            \"trustedHash=[REDACTED], exchangeToken=[REDACTED])\"\n"
    "}\n",
    "redact account entity string representation"
)

# VK_SECRET is unused in the pinned source. Remove the dead literal; retain the
# active OAuth client credential because moving it to Gradle would not hide it
# from an APK recipient and would break login without a replacement credential.
constants_path = "core/common/src/main/kotlin/dev/meloda/fast/common/VkConstants.kt"
replace_once(
    constants_path,
    '    const val VK_SECRET = "hHbZxrka2uZ6jB1inYsH"\n',
    "",
    "remove unused legacy VK secret"
)

# The upstream source includes an old local signing keystore. The Yagodka
# pipeline signs Release only from GitHub Actions secrets; discard the stale
# vendor copy in the build workspace. The workflow recreates the key only
# after this generator when a signed Release build is explicitly requested.
legacy_keystore = root / "app/keystore/keystore.jks"
if legacy_keystore.exists():
    legacy_keystore.unlink()

print("P1 account protections applied: Android Keystore AES-GCM token storage, transparent legacy-row migration, account cache clearing on switch/logout, credential-safe entity toString, and stale local signing key removed from build workspace.")
