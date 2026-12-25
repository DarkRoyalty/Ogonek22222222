#!/usr/bin/env python3
"""Verify encrypted native sessions and account-boundary cache protections."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def source(path: str) -> str:
    return (root / path).read_text(encoding="utf-8")


vault = source("core/data/src/main/kotlin/dev/meloda/fast/data/EncryptedSessionVault.kt")
provider = source("core/data/src/main/kotlin/dev/meloda/fast/data/FastMessengerSessionProvider.kt")
restorer = source("app/src/main/java/com/vknofeelings/app/data/FastMessengerSessionRestorer.kt")
manager = source("app/src/main/java/com/vknofeelings/app/data/NativeAccountSessionManager.kt")
cleaner = source("core/data/src/main/kotlin/dev/meloda/fast/data/AccountCacheCleaner.kt")
memory = source("core/data/src/main/kotlin/dev/meloda/fast/data/VkMemoryCache.kt")
interceptor = source("core/data/src/main/kotlin/dev/meloda/fast/data/AccessTokenInterceptor.kt")
request_context = source("core/network/src/main/kotlin/dev/meloda/fast/network/AccountRequestContext.kt")
request_provider_module = source("core/data/src/main/kotlin/dev/meloda/fast/data/di/DataModule.kt")
long_poll = source("app/src/main/kotlin/dev/meloda/fast/service/longpolling/LongPollingService.kt")
user_config = source("core/data/src/main/kotlin/dev/meloda/fast/data/UserConfig.kt")
entity = source("core/model/src/main/kotlin/dev/meloda/fast/model/database/AccountEntity.kt")
constants = source("core/common/src/main/kotlin/dev/meloda/fast/common/VkConstants.kt")

required_vault = (
    'ANDROID_KEY_STORE = "AndroidKeyStore"',
    'TRANSFORMATION = "AES/GCM/NoPadding"',
    "KeyStore.getInstance(ANDROID_KEY_STORE)",
    "Cipher.getInstance(TRANSFORMATION)",
    "KeyGenParameterSpec.Builder",
    "GCMParameterSpec",
    "cipher.updateAAD(aad.toByteArray(StandardCharsets.UTF_8))",
    '"legacy:$accountId"',
    '"vkid:$accountId"',
    "readEncrypted(storageKey(accountId), \"legacy:$accountId\")",
    "writeEncrypted(storageKey(accountId), \"legacy:$accountId\", json)",
    "fun read(accountId: Long)",
    "fun write(accountId: Long",
    "fun remove(accountId: Long)",
)
missing = [item for item in required_vault if item not in vault]
if missing:
    raise RuntimeError("EncryptedSessionVault is incomplete: " + ", ".join(missing))

for item in ("sessionVault.read(accountId)", "sessionVault.write(accountId, migrated)", "clearLegacyCredentials(accountId)"):
    if item not in restorer:
        raise RuntimeError(f"Session migration missing: {item}")
if restorer.index("sessionVault.write(accountId, migrated)") > restorer.index("clearLegacyCredentials(accountId)"):
    raise RuntimeError("Legacy Room credentials are cleared before encrypted vault persistence.")

for item in ("suspend fun restoreActive()", "suspend fun switchTo(accountId: Long)", "suspend fun logout(", "sessionRestorer.restore(accountId)", "cacheCleaner.clearAll(accountId.takeIf { it > 0L })"):
    if item not in manager:
        raise RuntimeError(f"Native account lifecycle missing: {item}")

for item in ("convoDao.clearAll()", "messageDao.clearAll()", "userDao.clearAll()", "groupDao.clearAll()", "VkMemoryCache.clear()"):
    if item not in cleaner:
        raise RuntimeError(f"Account cache isolation missing: {item}")
if "fun clear()" not in memory or "messages.clear()" not in memory or "convos.clear()" not in memory:
    raise RuntimeError("In-memory private message/conversation cache cannot be cleared.")

owned_cache = source("core/data/src/main/kotlin/dev/meloda/fast/data/AccountOwnedEntityCache.kt")
for item in ("bindToActiveAccount()", "sessionContext.activeAccountId", "isStillActive()", "convoDao.upsertAll", "messageDao.upsertAll", "userDao.upsertAll", "groupDao.upsertAll"):
    if item not in owned_cache:
        raise RuntimeError(f"Account-owned cache boundary missing: {item}")

memory_cache = source("core/data/src/main/kotlin/dev/meloda/fast/data/VkMemoryCache.kt")
if "AccountSessionContext.processActiveAccountId" not in memory_cache:
    raise RuntimeError("In-memory cache is not partitioned by canonical active account identity.")

if (
    "request.tag(AccountRequestTag::class.java)" not in interceptor
    or "sessionProvider.getAccessToken(accountId)" not in interceptor
):
    raise RuntimeError("API interceptor is not resolving the token for the originating account.")
for item in ("asContextElement", "withContext(accountId.asContextElement(originatingAccountId))"):
    if item not in request_context:
        raise RuntimeError(f"Coroutine request identity propagation missing: {item}")
if "AccountRequestContext.currentAccountId()" not in request_provider_module:
    raise RuntimeError("Retrofit request identity provider ignores the originating coroutine account.")
for path in (
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/users/UsersRepositoryImpl.kt",
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/friends/FriendsRepositoryImpl.kt",
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/convos/ConvosRepositoryImpl.kt",
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt",
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/photos/PhotosRepository.kt",
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt",
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/account/AccountRepositoryImpl.kt",
):
    if "AccountRequestContext.withAccount(" not in source(path):
        raise RuntimeError(f"Repository API calls are not bound to their originating account: {path}")
if "sessionProvider.getAccessToken(pollingAccountId)" not in long_poll:
    raise RuntimeError("Long Poll is not resolving credentials for its captured account.")
if "sessionProvider.getAccessToken(accountId)" not in source("app/src/main/kotlin/dev/meloda/fast/service/OnlineService.kt"):
    raise RuntimeError("Online presence is not resolving credentials for its captured account.")
if "trustedHash = null" not in user_config or "exchangeToken = null" not in user_config:
    raise RuntimeError("Logout does not clear all in-memory credential fields.")
if "override fun toString()" not in entity or "[REDACTED]" not in entity:
    raise RuntimeError("AccountEntity.toString() may expose credentials.")

import re
legacy_secret = re.search(r'const\s+val\s+VK_SECRET\s*=\s*"([^"]*)"', constants)
if legacy_secret and legacy_secret.group(1):
    raise RuntimeError("A non-empty legacy VK_SECRET remains in source.")

if (root / "app/keystore/keystore.jks").exists():
    raise RuntimeError("A stale vendor signing keystore remains in the build workspace.")

print("P1 verified: AES-GCM/Android Keystore vault, safe legacy migration, account lifecycle, Long Poll/API shared provider, account-boundary cache clearing, and redacted credentials.")
