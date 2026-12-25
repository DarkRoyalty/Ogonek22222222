#!/usr/bin/env python3
"""Guard the repository against drifting back into a standalone VK client build."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()


def require_file(relative: str, markers: tuple[str, ...]) -> None:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source/document is missing: {relative}")
    content = path.read_text(encoding="utf-8")
    missing = [marker for marker in markers if marker not in content]
    if missing:
        raise SystemExit(f"{relative}: missing architecture markers: {missing}")


require_file(
    "docs/YAGODKA_HOST_EXTENSION_ARCHITECTURE.md",
    (
        "The supplied official VK APK is the application base",
        "Keep the original VK implementation unchanged",
        "Voice Studio integration contract",
        "A changed APK cannot be signed with VK's private signing key",
    ),
)
require_file(
    "docs/YAGODKA_OFFICIAL_AUTH_INTEGRATION.md",
    (
        "superseded",
        "Keep the original VK authentication UI and implementation",
        "Do not add a separate VK ID SDK authorization flow",
    ),
)
require_file(
    "docs/ORIGINAL_VK_AKANE_COMPARATIVE_AUDIT.md",
    (
        "Current YAGODKA decision",
        "Transfer only YAGODKA-owned functionality",
    ),
)

voice_root = root / "mod/voice-studio/src/main/java/dev/meloda/yagodka/voice"
voice_files = (
    "VoiceStudioPanel.kt",
    "VoiceRecorder.kt",
    "VoiceConfigStore.kt",
    "VoiceRecordingProfile.kt",
    "VoiceStudioPreferences.kt",
    "PcmAudioProcessor.kt",
    "OggOpusWriter.kt",
    "VoiceStudioConversation.kt",
    "VoiceStudioContract.kt",
)
missing_voice = [name for name in voice_files if not (voice_root / name).is_file()]
if missing_voice:
    raise SystemExit(f"Isolated YAGODKA Voice Studio module is incomplete: {missing_voice}")

for source in voice_root.glob("*.kt"):
    content = source.read_text(encoding="utf-8")
    forbidden = ("dev.meloda.fast.", "ConvoUseCase", "VkConvo", "ConvosFilter", "koinInject")
    found = [marker for marker in forbidden if marker in content]
    if found:
        raise SystemExit(f"{source.name} still depends on standalone-client internals: {found}")
module_manifest = root / "mod/voice-studio/src/main/AndroidManifest.xml"
if not module_manifest.is_file() or "android.permission.RECORD_AUDIO" not in module_manifest.read_text(encoding="utf-8"):
    raise SystemExit("Voice Studio library manifest must declare RECORD_AUDIO.")
module_build = root / "mod/voice-studio/build.gradle.kts"
if not module_build.is_file():
    raise SystemExit("Voice Studio Android library build configuration is missing.")

settings = (root / "settings.gradle.kts").read_text(encoding="utf-8")
for module in (":mod:voice-studio", ":mod:yagodka-ui", ":core:vk-host-compat"):
    if f'include("{module}")' not in settings:
        raise SystemExit(f"Required YAGODKA extension module is not registered: {module}")

ui_root = root / "mod/yagodka-ui/src/main/kotlin/dev/yagodka/ui"
ui_files = (
    "YagodkaTheme.kt",
    "YagodkaComponents.kt",
    "YagodkaSettingsCatalog.kt",
    "YagodkaSettingsOverview.kt",
    "YagodkaLocalSettingsStore.kt",
    "YagodkaLocalSettingsState.kt",
    "YagodkaSettingsHostScreen.kt",
    "YagodkaSettingsActivity.kt",
    "YagodkaSettingsContract.kt",
)
missing_ui = [name for name in ui_files if not (ui_root / name).is_file()]
if missing_ui:
    raise SystemExit(f"YAGODKA UI extension source pool is incomplete: {missing_ui}")
ui_manifest = (root / "mod/yagodka-ui/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
if "dev.yagodka.ui.YagodkaSettingsActivity" not in ui_manifest:
    raise SystemExit("YAGODKA Settings Activity is not declared in its library manifest.")

workflow = (root / ".github/workflows/build.yml").read_text(encoding="utf-8")
for forbidden in (
    "python3 .github/scripts/prepare-yagodka.py .",
    "./gradlew assembleDebug",
    "./gradlew assembleRelease",
    "prepare-yagodka-auth-design.py",
):
    if forbidden in workflow:
        raise SystemExit(f"Legacy standalone-client build step remains active: {forbidden}")

# Proprietary host binaries and signing material must stay out of the public repository.
blocked_suffixes = {".apk", ".aab", ".dex", ".jks", ".keystore"}
blocked = []
for path in root.rglob("*"):
    if not path.is_file() or ".git" in path.parts:
        continue
    if path.suffix.lower() in blocked_suffixes:
        blocked.append(path.relative_to(root).as_posix())
if blocked:
    raise SystemExit(f"Proprietary binaries/signing files must not be committed: {blocked}")

adapter_root = root / "core/vk-host-compat/src/main/kotlin/com/vknofeelings/yagodka/hostcompat"
adapter_files = (
    "YagodkaVkHostPort.kt",
    "YagodkaVkHostAdapter.kt",
    "YagodkaHostSettings.kt",
)
missing_adapter = [name for name in adapter_files if not (adapter_root / name).is_file()]
if missing_adapter:
    raise SystemExit(f"VK host adapter source is incomplete: {missing_adapter}")
adapter_build = (root / "core/vk-host-compat/build.gradle.kts").read_text(encoding="utf-8")
for dependency in ('projects.mod.voiceStudio', 'projects.mod.yagodkaUi', 'libs.compose.activity'):
    if dependency not in adapter_build:
        raise SystemExit(f"VK host adapter is missing required dependency: {dependency}")
adapter_source = (adapter_root / "YagodkaVkHostAdapter.kt").read_text(encoding="utf-8")
for forbidden in ("CookieManager", "access_token", "refresh_token", "VK ID", "Class.forName", "getDeclaredMethod"):
    if forbidden in adapter_source:
        raise SystemExit(f"VK host adapter must not access credentials or guessed private APIs: {forbidden}")
if "openYagodkaSettings" not in adapter_source or "YagodkaSettingsContract" not in adapter_source:
    raise SystemExit("VK host adapter does not expose the YAGODKA settings route.")

print(
    "YAGODKA MOD boundary OK: original VK remains host; VK ID replacement and standalone-client "
    "packaging are inactive; YAGODKA Settings and Voice Studio Activities are present; "
    "no APK/DEX/signing binaries are tracked."
)
