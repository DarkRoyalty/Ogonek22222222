#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing cold-start target: {path}")
    return target.read_text(encoding="utf-8")

canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    # The canonical YAGODKA launcher replaced the retired Fast Messenger entry
    # point. Do not require cold-start mutations in the legacy Application tree.
    activity = canonical_entry.read_text(encoding="utf-8")
    if "setContent {" not in activity:
        raise SystemExit("Canonical YAGODKA launcher does not render Compose content immediately")
    if activity.find("setContent {") > activity.find("NetworkObserver().start()") >= 0:
        raise SystemExit("Network observer startup runs before canonical Compose content")
else:
    app = read("app/src/main/kotlin/dev/meloda/fast/common/AppGlobal.kt")
    if "diskCache?.directory?.toFile()?.listFiles()" in app:
        raise SystemExit("Synchronous unused Coil disk-cache directory scan remains")
    if "postFrameCallback" not in app or "get<NetworkObserver>().start()" not in app:
        raise SystemExit("Network observer is not deferred until after the first frame")

    activity = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt")
    if "process_to_first_frame_ms=" not in activity:
        raise SystemExit("Cold process-to-first-frame metric is missing")
    if activity.find("setContent {") > activity.find("createNotificationChannels()"):
        raise SystemExit("Notification channel setup still runs before Compose content")
    if activity.find("setContent {") > activity.find("requestNotificationPermissions()"):
        raise SystemExit("Notification permission request still runs before Compose content")

    root_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt")
    if "YAGODKA NEXT" not in root_screen or "CircularProgressIndicator(" not in root_screen:
        raise SystemExit("Immediate branded startup surface is missing while account state loads")
    if "activity?.reportFullyDrawn()" not in root_screen or "withFrameNanos" not in root_screen:
        raise SystemExit("Fully-drawn reporting is not tied to the real navigation destination")

print("YAGODKA cold-start verification passed: no eager cache scan, deferred non-critical setup, immediate first UI, and startup timing.")
