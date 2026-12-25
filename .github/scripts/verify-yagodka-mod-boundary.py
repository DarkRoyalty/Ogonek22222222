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

voice_root = root / "mod/voice-studio/src/main/java/com/vknofeelings/yagodka/voice"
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
    forbidden = ("dev.meloda.fast.", "dev.meloda.yagodka.voice", "ConvoUseCase", "VkConvo", "ConvosFilter", "koinInject")
    found = [marker for marker in forbidden if marker in content]
    if found:
        raise SystemExit(f"{source.name} still depends on standalone-client internals: {found}")
module_manifest = root / "mod/voice-studio/src/main/AndroidManifest.xml"
if not module_manifest.is_file() or "android.permission.RECORD_AUDIO" not in module_manifest.read_text(encoding="utf-8"):
    raise SystemExit("Voice Studio library manifest must declare RECORD_AUDIO.")
module_build = root / "mod/voice-studio/build.gradle.kts"
if not module_build.is_file():
    raise SystemExit("Voice Studio Android library build configuration is missing.")
if 'namespace = "com.vknofeelings.yagodka.voice"' not in module_build.read_text(encoding="utf-8"):
    raise SystemExit("Voice Studio must use the YAGODKA-owned package namespace.")
if (root / "mod/voice-studio/src/main/java/dev/meloda/yagodka/voice").exists():
    raise SystemExit("Legacy Voice Studio package path still exists.")

settings = (root / "settings.gradle.kts").read_text(encoding="utf-8")
for module in (":mod:voice-studio", ":mod:yagodka-ui", ":core:yagodka-runtime", ":core:vk-host-compat"):
    if f'include("{module}")' not in settings:
        raise SystemExit(f"Required YAGODKA extension module is not registered: {module}")
for legacy_module in (":app", ":core:common", ":core:data", ":core:domain", ":core:network", ":core:database", ":core:datastore", ":core:presentation", ":core:ui", ":feature:auth", ":feature:convos", ":feature:settings"):
    if f'include("{legacy_module}")' in settings:
        raise SystemExit(f"Legacy Fast Messenger module must not participate in the YAGODKA build: {legacy_module}")
if 'includeBuild("build-logic")' in settings:
    raise SystemExit("Fast Messenger build logic must not be loaded by the YAGODKA root build")

# YAGODKA-owned modules must use independent build conventions and source boundaries.
yagodka_build_files = {
    "mod/voice-studio/build.gradle.kts": "yagodka.android.library.compose",
    "mod/yagodka-ui/build.gradle.kts": "yagodka.android.library.compose",
    "core/yagodka-runtime/build.gradle.kts": "yagodka.android.library",
    "core/vk-host-compat/build.gradle.kts": "yagodka.android.library.compose",
}
for relative, required_plugin in yagodka_build_files.items():
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"YAGODKA-owned module build file is missing: {relative}")
    build_text = path.read_text(encoding="utf-8")
    if required_plugin not in build_text:
        raise SystemExit(f"{relative} must use {required_plugin}")
    if "fast.android." in build_text or "libs.plugins.fast" in build_text:
        raise SystemExit(f"{relative} still applies a Fast Messenger build convention")

convention_source = root / "yagodka-build-logic/convention/src/main/kotlin/YagodkaAndroidLibraryConventionPlugin.kt"
if not convention_source.is_file():
    raise SystemExit("Independent YAGODKA Android library conventions are missing")
convention_text = convention_source.read_text(encoding="utf-8")
if "dev.meloda.fast" in convention_text:
    raise SystemExit("YAGODKA build conventions must not import Fast Messenger build helpers")
convention_build = (root / "yagodka-build-logic/convention/build.gradle.kts").read_text(encoding="utf-8")
root_settings = (root / "settings.gradle.kts").read_text(encoding="utf-8")
if 'includeBuild("yagodka-build-logic")' not in root_settings:
    raise SystemExit("YAGODKA build logic must be included independently from Fast build logic")
if 'includeBuild("build-logic")' in root_settings:
    raise SystemExit("Fast Messenger build logic must not be loaded by the YAGODKA root build")
for plugin_id in ("yagodka.android.library", "yagodka.android.library.compose"):
    if plugin_id not in convention_build:
        raise SystemExit(f"YAGODKA build convention is not registered: {plugin_id}")

owned_roots = (
    root / "core/yagodka-runtime/src",
    root / "core/vk-host-compat/src",
    root / "mod/yagodka-ui/src",
    root / "mod/voice-studio/src",
)
for owned_root in owned_roots:
    for source in owned_root.rglob("*.kt"):
        source_text = source.read_text(encoding="utf-8")
        forbidden_imports = (
            "import dev.meloda.fast.",
            "import dev.meloda.fast",
            "import com.vknofeelings.app.",
            "import dev.meloda.fast.settings.",
            "import dev.meloda.yagodka.voice",
        )
        found = [marker for marker in forbidden_imports if marker in source_text]
        if found:
            raise SystemExit(
                f"{source.relative_to(root)} crosses the YAGODKA/Fast source boundary: {found}"
            )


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
    "YAGODKA modules use independent build conventions and contain no Fast Messenger imports; "
    "the legacy Fast Messenger app/source pool remains explicitly isolated; "
    "no APK/DEX/signing binaries are tracked."
)
