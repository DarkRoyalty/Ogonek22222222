#!/usr/bin/env python3
"""Verify and harden the native per-account encrypted session implementation."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    return (root / relative).read_text(encoding="utf-8")


def write(relative: str, value: str) -> None:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(value, encoding="utf-8")


vault_path = "core/data/src/main/kotlin/dev/meloda/fast/data/EncryptedSessionVault.kt"
manager_path = "app/src/main/java/com/vknofeelings/app/data/NativeAccountSessionManager.kt"
if not (root / vault_path).exists() or not (root / manager_path).exists():
    raise RuntimeError("Expected the native EncryptedSessionVault and NativeAccountSessionManager implementation.")

# This repository now owns encryption in EncryptedSessionVault and account
# lifecycle in NativeAccountSessionManager. Do not generate the older,
# conflicting AccountTokenCipher/AccountsRepository implementation.

# Keep the in-memory cache reset idempotent.
memory_path = "core/data/src/main/kotlin/dev/meloda/fast/data/VkMemoryCache.kt"
memory = read(memory_path)
if "fun clear()" not in memory:
    marker = "object VkMemoryCache {\n\n"
    if memory.count(marker) != 1:
        raise RuntimeError("Cannot locate VkMemoryCache declaration.")
    memory = memory.replace(
        marker,
        marker
        + "    fun clear() {\n"
        + "        users.clear()\n"
        + "        groups.clear()\n"
        + "        messages.clear()\n"
        + "        convos.clear()\n"
        + "        contacts.clear()\n"
        + "    }\n\n",
        1,
    )
    write(memory_path, memory)

# Account entities can be logged by exception/debug tooling; redact every
# credential field from their generated string representation.
entity_path = "core/model/src/main/kotlin/dev/meloda/fast/model/database/AccountEntity.kt"
entity = read(entity_path)
if "override fun toString()" not in entity:
    marker = "    )\n}\n"
    if entity.count(marker) != 1:
        raise RuntimeError("Cannot locate AccountEntity body for credential redaction.")
    entity = entity.replace(
        marker,
        "    )\n\n"
        "    override fun toString(): String =\n"
        '        "AccountEntity(userId=$userId, accessToken=[REDACTED], fastToken=[REDACTED], " +\n'
        '            "trustedHash=[REDACTED], exchangeToken=[REDACTED])"\n'
        "}\n",
        1,
    )
    write(entity_path, entity)

# Remove an unused legacy constant if it still exists. Do not alter active
# client identifiers or invent replacement credentials.
constants_path = "core/common/src/main/kotlin/dev/meloda/fast/common/VkConstants.kt"
constants = read(constants_path)
constants = constants.replace('    const val VK_SECRET = "hHbZxrka2uZ6jB1inYsH"\n', "")
write(constants_path, constants)

# Never use a vendor-provided local signing key in the build workspace.
legacy_keystore = root / "app/keystore/keystore.jks"
if legacy_keystore.exists():
    legacy_keystore.unlink()

print("P1 checks aligned with EncryptedSessionVault, NativeAccountSessionManager, account cache clearing, credential-safe entity logging, and CI-only signing.")
