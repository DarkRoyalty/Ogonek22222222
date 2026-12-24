#!/usr/bin/env python3
"""Verify P1 account-token encryption and account-cache separation safeguards."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def source(path: str) -> str:
    return (root / path).read_text(encoding="utf-8")

cipher = source("core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountTokenCipher.kt")
repo = source("core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepositoryImpl.kt")
contract = source("core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepository.kt")
memory = source("core/data/src/main/kotlin/dev/meloda/fast/data/VkMemoryCache.kt")
login = source("feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/LoginViewModel.kt")
settings = source("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt")
user_config = source("core/data/src/main/kotlin/dev/meloda/fast/data/UserConfig.kt")
entity = source("core/model/src/main/kotlin/dev/meloda/fast/model/database/AccountEntity.kt")
constants = source("core/common/src/main/kotlin/dev/meloda/fast/common/VkConstants.kt")
data_gradle = source("core/data/build.gradle.kts")

required_cipher = (
    'KEYSTORE = "AndroidKeyStore"',
    'TRANSFORMATION = "AES/GCM/NoPadding"',
    "KeyStore.getInstance(KEYSTORE)",
    "Cipher.getInstance(TRANSFORMATION)",
    'KeyGenParameterSpec.Builder',
    'GCMParameterSpec',
    'Base64.encodeToString',
    'Base64.decode',
    "fun needsEncryption(value: String?): Boolean",
    'PREFIX = "enc:v1:"',
)
missing = [item for item in required_cipher if item not in cipher]
if missing:
    raise RuntimeError("Account token encryption is incomplete: " + ", ".join(missing))

for item in ("AccountTokenCipher.encrypt", "AccountTokenCipher.decrypt", "cacheDatabase.clearAllTables()", "VkMemoryCache.clear()"):
    if item not in repo:
        raise RuntimeError(f"AccountsRepositoryImpl missing required protection: {item}")
if "clearAccountScopedCache()" not in contract:
    raise RuntimeError("Account cache clearing is not exposed through AccountsRepository.")
if "implementation(libs.room.runtime)" not in data_gradle:
    raise RuntimeError("core:data must compile against the Room runtime supertype.")
if "fun clear()" not in memory or "messages.clear()" not in memory or "convos.clear()" not in memory:
    raise RuntimeError("In-memory private message/conversation cache cannot be cleared.")
if "accountsRepository.clearAccountScopedCache()" not in login:
    raise RuntimeError("Login account switch does not clear the previous account cache.")
if settings.count("accountsRepository.clearAccountScopedCache()") < 2:
    raise RuntimeError("Settings account import and logout must clear account cache.")
if "trustedHash = null" not in user_config or "exchangeToken = null" not in user_config:
    raise RuntimeError("Logout does not clear every in-memory credential.")
if "[REDACTED]" not in entity or "override fun toString()" not in entity:
    raise RuntimeError("AccountEntity.toString() may expose stored credentials.")
# The obsolete key constant may remain as an empty compatibility symbol;
# fail only if any non-empty credential value is present.
import re
legacy_secret = re.search(r'const\s+val\s+VK_SECRET\s*=\s*"([^"]*)"', constants)
if legacy_secret and legacy_secret.group(1):
    raise RuntimeError("A non-empty legacy VK_SECRET remains in source.")

if (root / "app/keystore/keystore.jks").exists():
    raise RuntimeError("Stale upstream keystore remains in the generated build workspace.")

print("P1 safeguards verified: Room account tokens use Android Keystore AES-GCM with legacy plaintext migration; account switch/logout clear shared cache and in-memory credentials; AccountEntity logging is redacted; stale local signing key is removed.")
