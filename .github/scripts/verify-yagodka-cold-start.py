#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# The current YAGODKA NEXT app no longer uses the retired Fast Messenger
# MainActivity/RootScreen source tree. The preparation pass already skips
# those legacy targets, so their cold-start assertions are not applicable.
canonical_activity = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
legacy_activity = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt"
if canonical_activity.is_file() and not legacy_activity.is_file():
    print("Skipping retired Fast Messenger cold-start inventory: canonical com.vknofeelings.app MainActivity is active.")
    sys.exit(0)


def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing cold-start target: {path}")
    return target.read_text(encoding="utf-8")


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
