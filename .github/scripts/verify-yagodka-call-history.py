#!/usr/bin/env python3
"""Guard the read-only VK call history cards and ensure no call API was added."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = (
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/"
    "messageshistory/presentation/attachments/Attachments.kt"
)
path = root / relative
if not path.is_file():
    raise SystemExit(f"Missing generated source: {relative}")
source = path.read_text(encoding="utf-8")

required = (
    "AttachmentType.CALL ->",
    "AttachmentType.GROUP_CALL_IN_PROGRESS ->",
    "item = attachment as VkCallDomain",
    "item = attachment as VkGroupCallDomain",
    "currentUserId = UserConfig.userId",
    '"Исходящий звонок"',
    '"Входящий звонок"',
    '"Видеозвонок"',
    '"Аудиозвонок"',
    "SimpleDateFormat(",
    "formatCallDuration(item.duration)",
    "formatCallState(item.state)",
    '"Групповой звонок"',
    "item.initiatorId",
    "Unsupported attachment:",
)
missing = [marker for marker in required if marker not in source]
if missing:
    raise SystemExit("Call history card verification failed: " + ", ".join(missing))

if any(method in source for method in ("calls.start", "calls.forceFinish", "calls.getAnonymousToken")):
    raise SystemExit("Call history UI must not add or invoke VK call API methods.")

service = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt"
if service.is_file():
    service_source = service.read_text(encoding="utf-8")
    forbidden = ("calls.start", "calls.forceFinish", "calls.getAnonymousToken")
    if any(method in service_source for method in forbidden):
        raise SystemExit("Unexpected VK call API method found in MessagesService.")

print("Call history cards verified: existing attachment data only; no VK call API methods.")
