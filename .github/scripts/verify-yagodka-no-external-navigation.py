#!/usr/bin/env python3
"""Verify external navigation is blocked while official VK stays in the in-app WebView."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing canonical navigation source: {path}")
    return target.read_text(encoding="utf-8")

screens = (
    "app/src/main/java/com/vknofeelings/app/MainActivity.kt",
    "app/src/main/java/com/vknofeelings/app/ui/YagodkaScreens.kt",
    "app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt",
)
forbidden = ("Intent.ACTION_VIEW", "CustomTabsIntent", "uriHandler.openUri(", "LocalUriHandler")
failures = []
for relative in screens:
    source = read(relative)
    for token in forbidden:
        if token in source:
            failures.append(f"{relative}: external navigation marker {token}")

web = read("app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt")
for token in ("isAllowedVkUrl(", "uri.scheme == \"https\"", "isVkHost(uri.host)", "shouldOverrideUrlLoading"):
    if token not in web:
        failures.append("VK WebView is missing URL guard: " + token)

session = read("app/src/main/java/com/vknofeelings/app/VkWebSessionManager.kt")
if "getCookie(" in session:
    failures.append("VK website cookies must not be read as native API credentials")

if failures:
    raise SystemExit("YAGODKA navigation verification failed:\n- " + "\n- ".join(failures))
print("Navigation verified: no external browser launch in app screens; VK pages stay in a guarded HTTPS WebView.")
