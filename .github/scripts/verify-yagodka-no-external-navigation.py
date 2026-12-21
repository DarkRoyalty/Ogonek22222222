#!/usr/bin/env python3
"""Fail the build if core YAGODKA screens can launch VK pages in an external browser."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
targets = (
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
    "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt",
    "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt",
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt",
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt",
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt",
)
forbidden = (
    re.compile(r"Intent\s*\(\s*Intent\.ACTION_VIEW"),
    re.compile(r"startActivity\s*\("),
    re.compile(r"WebView\s*\("),
    re.compile(r"\.loadUrl\s*\("),
    re.compile(r"CustomTabsIntent"),
    re.compile(r"uriHandler\\.openUri\\s*\\("),
    re.compile(r"LocalUriHandler"),
)
failures = []
for relative in targets:
    path = root / relative
    if not path.is_file():
        failures.append(f"missing generated screen: {relative}")
        continue
    source = path.read_text(encoding="utf-8")
    for pattern in forbidden:
        match = pattern.search(source)
        if match:
            line = source.count("\n", 0, match.start()) + 1
            failures.append(f"{relative}:{line}: forbidden external navigation ({pattern.pattern})")
if failures:
    raise SystemExit("YAGODKA external-navigation verification failed:\n- " + "\n- ".join(failures))
print("YAGODKA core screens contain no external browser/WebView navigation.")
