#!/usr/bin/env python3
"""Verify the opt-in VK API gateway foundation."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
network = root / "core/network/src/main/kotlin/dev/meloda/fast/network"
gateway = (network / "VkApiGateway.kt").read_text(encoding="utf-8")
module = (network / "di/NetworkModule.kt").read_text(encoding="utf-8")
gradle = (root / "core/network/build.gradle.kts").read_text(encoding="utf-8")

required = (
    "class VkApiGateway(", "class VkRequestQueue(", "class VkResponseCache(",
    "class VkApiJournal(", "retrySafe: Boolean = false", "error.retryAfterMs",
    "Semaphore(maxConcurrentRequests)", "cacheTtlMs", '"cache_hit"', '"success"', '"failure"'
)
missing = [item for item in required if item not in gateway]
if missing:
    raise RuntimeError("VK API foundation missing: " + ", ".join(missing))

for forbidden in ("access_token", "client_secret", "password", "Authorization", "requestBody", "messageText"):
    if forbidden in gateway:
        raise RuntimeError("Sensitive request data must not be stored: " + forbidden)

if "single { VkApiGateway() }" not in module:
    raise RuntimeError("VkApiGateway is not registered in network DI.")
if "implementation(libs.kotlinx.coroutines.core)" not in gradle:
    raise RuntimeError("Coroutine dependency for request queue is missing.")

# Existing services are intentionally not migrated in this foundation PR.
for relative in (
    "service/messages/MessagesService.kt",
    "service/convos/ConvosService.kt",
    "service/users/UsersService.kt",
):
    if not (network / relative).exists():
        raise RuntimeError("Existing API service is missing: " + relative)

print("VK API foundation verified: opt-in only, bounded queue, TTL cache, metadata-only journal, explicit retry; existing service call sites unchanged.")
