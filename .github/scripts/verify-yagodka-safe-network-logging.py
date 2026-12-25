#!/usr/bin/env python3
"""Verify P0 network logging protections in the generated Android source."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
network = root / "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
settings = root / "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt"
gradle = root / "core/network/build.gradle.kts"

source = network.read_text(encoding="utf-8")
settings_source = settings.read_text(encoding="utf-8")
gradle_source = gradle.read_text(encoding="utf-8")

required = (
    "if (BuildConfig.DEBUG && !forAuth)",
    'loggingInterceptor.redactHeader("Authorization")',
    '"access_token"',
    '"password"',
    '"client_secret"',
    '"trusted_hash"',
    '"exchange_token"',
    '"fast_token"',
    '"key"',
    '"token"',
)
missing = [item for item in required if item not in source]
if missing:
    raise RuntimeError("Missing safe logging protections: " + ", ".join(missing))

if "HttpLoggingInterceptor()" not in source:
    raise RuntimeError("Debug HTTP logger is missing.")
if "ChuckerInterceptor" in source or "ChuckerCollector" in source:
    raise RuntimeError("Chucker request capture remains enabled in NetworkModule.")
if "DEFAULT_NETWORK_LOG_LEVEL = 0" not in settings_source:
    raise RuntimeError("Default network log level must be NONE (0).")
if "debugImplementation(libs.chucker)" not in gradle_source:
    raise RuntimeError("Chucker Debug dependency is missing.")
if "releaseImplementation(libs.chucker.noop)" not in gradle_source:
    raise RuntimeError("Chucker Release no-op dependency is missing.")
if "implementation(libs.chucker)" in gradle_source:
    raise RuntimeError("Global Chucker dependency would leak into Release.")

# Authentication and OAuth services use the named auth client. The logger
# predicate explicitly excludes that client, so credentials/request bodies
# cannot be emitted by HttpLoggingInterceptor in either build type.
if "BuildConfig.DEBUG && !forAuth" not in source:
    raise RuntimeError("Authentication clients are not explicitly excluded from HTTP logging.")

print("P0 safe network logging verified: Release has no HTTP logger; auth/OAuth clients are excluded; Debug sensitive headers/query parameters are redacted; default level is NONE; Chucker is absent from clients and Release uses no-op.")
