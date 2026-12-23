#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(path):
    p = root / path
    if not p.is_file(): raise RuntimeError(f"Missing performance target: {path}")
    return p.read_text(encoding="utf-8")

main = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt")
if "startDestination = YagodkaHome," not in main:
    raise SystemExit("MainGraph must start from the stable YagodkaHome route")
if "startDestination = navigationItems[selectedItemIndex].route" in main:
    raise SystemExit("Dynamic selected-tab startDestination can rebuild the nested graph")
if main.count("recordTabNavigation(") < 6:
    raise SystemExit("Tab, drawer and Home shortcut navigation telemetry is incomplete")
if main.count("saveState = true") < 5 or main.count("restoreState = true") < 5:
    raise SystemExit("Existing save/restore behavior for the five-tab navigation was lost")
for token in ("tab_first_frame_ms=", "tab_transition_settled_ms=", "tab_vk_api_requests_1s=", "YagodkaNetworkMetrics.snapshot()"):
    if token not in main: raise SystemExit(f"Missing transition metric: {token}")

metrics = read("core/network/src/main/kotlin/dev/meloda/fast/network/YagodkaNetworkMetrics.kt")
network = read("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt")
if 'startsWith("/method/")' not in metrics or "YagodkaMetricsInterceptor()" not in network:
    raise SystemExit("VK REST request counter is not installed")
convos = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt")
friends_screen = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt")
friends_vm = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/FriendsViewModel.kt")
if ("imagesToPreload.forEach" in convos and "imagesToPreload.take(6).forEach" not in convos) or "imagesToPreload.take(6).forEach" not in friends_screen:
    raise SystemExit("Any existing eager avatar preload must be bounded to six items")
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

print("YAGODKA performance verification passed: stable graph, saved tab stacks, metrics, bounded preloads, keyed lazy lists, VK/media components preserved.")
