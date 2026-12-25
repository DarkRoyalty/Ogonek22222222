#!/usr/bin/env python3
"""Apply P0-safe network logging to the generated Android source."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
target = root / path
source = target.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count == 1:
        source = source.replace(old, new, 1)
    elif count != 0 or new not in source:
        raise RuntimeError(f"{label}: expected exactly one source anchor, found {count}")

replace_once(
    "import com.chuckerteam.chucker.api.ChuckerCollector\n",
    "",
    "remove ChuckerCollector import",
)
replace_once(
    "import com.chuckerteam.chucker.api.ChuckerInterceptor\n",
    "",
    "remove ChuckerInterceptor import",
)
if "import dev.meloda.fast.network.BuildConfig\n" not in source:
    replace_once(
        "import dev.meloda.fast.common.AppConstants\n",
        "import dev.meloda.fast.common.AppConstants\nimport dev.meloda.fast.network.BuildConfig\n",
        "add network BuildConfig import",
    )
replace_once(
    "    single { ChuckerCollector(get()) }\n",
    "",
    "remove ChuckerCollector registration",
)
replace_once(
    "    single { ChuckerCollector(get(), showNotification = false) }\n",
    "",
    "remove hardened ChuckerCollector registration",
)
replace_once(
    "    single { ChuckerInterceptor.Builder(get()).collector(get()).build() }\n",
    "",
    "remove ChuckerInterceptor registration",
)
replace_once(
    "        .addInterceptor(get<ChuckerInterceptor>())\n",
    "",
    "remove Chucker from OkHttp clients",
)
replace_once(
    """        .addInterceptor(
            HttpLoggingInterceptor().apply {
                level =
                    HttpLoggingInterceptor.Level.entries[AppSettings.Debug.networkLogLevel.ordinal]
            }
        )
""",
    """        // Never attach network logging to Release or authentication/OAuth clients.
        // Auth requests may contain passwords and client secrets in their query/body.
        .apply {
            if (BuildConfig.DEBUG && !forAuth) {
                val loggingInterceptor = HttpLoggingInterceptor()
                loggingInterceptor.redactHeader("Authorization")
                loggingInterceptor.redactQueryParams(
                    "access_token",
                    "password",
                    "client_secret",
                    "trusted_hash",
                    "exchange_token",
                    "fast_token",
                    "key",
                    "token"
                )
                loggingInterceptor.level =
                    HttpLoggingInterceptor.Level.entries[AppSettings.Debug.networkLogLevel.ordinal]
                addInterceptor(loggingInterceptor)
            }
            this
        }
""",
    "gate and redact HTTP logging",
)
if "HttpLoggingInterceptor()" not in source:
    raise RuntimeError("Debug HTTP logging configuration was not installed.")
if "BuildConfig.DEBUG && !forAuth" not in source:
    raise RuntimeError("HTTP logging is not restricted to Debug non-auth clients.")
if "ChuckerInterceptor" in source or "ChuckerCollector" in source:
    raise RuntimeError("Chucker must not capture requests while sensitive query parameters are in use.")

target.write_text(source, encoding="utf-8")

settings_path = root / "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt"
settings_source = settings_path.read_text(encoding="utf-8")
old_default = "    const val DEFAULT_NETWORK_LOG_LEVEL = 3"
new_default = "    const val DEFAULT_NETWORK_LOG_LEVEL = 0"
if settings_source.count(old_default) == 1:
    settings_source = settings_source.replace(old_default, new_default, 1)
elif settings_source.count(new_default) != 1:
    raise RuntimeError("Expected exactly one default network log level setting.")
settings_path.write_text(settings_source, encoding="utf-8")

print("P0 safe network logging applied: Release/auth logging disabled, sensitive query/header fields redacted in Debug, default level NONE, Chucker capture removed.")
