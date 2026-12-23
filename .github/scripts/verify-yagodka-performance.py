#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(path):
    p = root / path
    if not p.is_file(): raise RuntimeError(f"Missing performance target: {path}")
    return p.read_text(encoding="utf-8")

main = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt")
if "startDestination = ConvoGraph" not in main or "startDestination = navigationItems[selectedItemIndex].route" in main:
    raise SystemExit("MainGraph must have a stable start destination")
if main.count("popUpTo(route = MainGraph) { saveState = true }") != 2:
    raise SystemExit("Both tab switching and BackHandler must save nested graph state")
if main.count("restoreState = true") != 2 or main.count("launchSingleTop = true") != 2:
    raise SystemExit("Both tab navigation paths must restore state and avoid duplicate destinations")
for token in ("tab_first_frame_ms=", "tab_transition_settled_ms=", "tab_vk_api_requests_1s=", "YagodkaNetworkMetrics.snapshot()"):
    if token not in main: raise SystemExit(f"Missing transition metric: {token}")
if "SubcomposeAsyncImage" in main: raise SystemExit("Profile tab still uses SubcomposeAsyncImage")

metrics = read("core/network/src/main/kotlin/dev/meloda/fast/network/YagodkaNetworkMetrics.kt")
network = read("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt")
if 'startsWith("/method/")' not in metrics or "YagodkaMetricsInterceptor()" not in network:
    raise SystemExit("VK REST request counter is not installed")
convos = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt")
friends = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt")
friends_vm = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/FriendsViewModel.kt")
if "imagesToPreload.take(6).forEach" not in convos or "imagesToPreload.take(6).forEach" not in friends:
    raise SystemExit("Avatar preloading must be bounded to six items")
if "conversations_load_ms=" not in convos or "friends_load_ms=" not in friends_vm or "online_friends_load_ms=" not in friends_vm:
    raise SystemExit("List load timing metrics are incomplete")
for path, marker in (
    ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt", "key = UiConvo::id"),
    ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", "key = UiFriend::userId"),
    ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt", "key = MessageUiItem::id"),
):
    src = read(path)
    if "LazyColumn(" not in src or marker not in src:
        raise SystemExit(f"Primary list lost LazyColumn/stable keys: {path}")
for path in (
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/convos/ConvosService.kt",
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/friends/FriendsService.kt",
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoicePlayer.kt",
    "app/src/main/kotlin/dev/meloda/fast/yagodka/media/YagodkaMusicCenter.kt",
):
    if not (root / path).is_file(): raise SystemExit(f"Existing API/media component missing: {path}")
print("YAGODKA performance verification passed: saved tab state, metrics, bounded preloads, keyed lazy lists, VK/media components preserved.")
