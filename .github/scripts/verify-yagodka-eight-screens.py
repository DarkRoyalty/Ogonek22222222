#!/usr/bin/env python3
"""Verify the eight canonical YAGODKA NEXT app areas; not a visual acceptance test."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Required YAGODKA screen source is missing: {relative}")
    return path.read_text(encoding="utf-8")


screens = {
    "01 Home": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaScreens.kt",
        ("fun YagodkaHomeScreen(", "YAGODKA", "onSignIn", "YagodkaPage.SERVICES", "YagodkaPage.MESSAGES"),
    ),
    "02 Messages list": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt",
        ("fun YagodkaNativeMessagesScreen(", "ConvoUseCase", "getConvos(", "onOpenConversation"),
    ),
    "03 Conversation": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt",
        ("fun YagodkaNativeChatScreen(", "MessagesUseCase", "sendMessage", "onOpenWebMessages"),
    ),
    "04 Profile and account state": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt",
        ("fun YagodkaNativeProfileScreen(", "UserConfig.userId", "NativeAuthRequired"),
    ),
    "05 VK feed and communities routes": (
        "app/src/main/java/com/vknofeelings/app/MainActivity.kt",
        ('initialUrl = "https://vk.com/feed"', 'initialUrl = "https://vk.com/groups"', "YagodkaPage.FEED", "YagodkaPage.COMMUNITIES"),
    ),
    "06 Voice Studio": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaScreens.kt",
        ("fun YagodkaVoiceScreen(", "VoiceStudioPanel"),
    ),
    "07 Settings": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaScreens.kt",
        ("fun YagodkaSettingsScreen(", "Голосовые сообщения", "Настройки"),
    ),
    "08 Native friends and VK website login fallback": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt",
        ("fun YagodkaNativeFriendsScreen(", "friendsUseCase.getFriends(", "FRIENDS_NATIVE"),
    ),
}

missing = []
for label, (relative, anchors) in screens.items():
    source = read(relative)
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{label}: missing {', '.join(absent)}")

main = read("app/src/main/java/com/vknofeelings/app/MainActivity.kt")
web = read("app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt")
if "YagodkaPage.FRIENDS -> YagodkaNativeFriendsScreen(" not in main:
    missing.append("Friends route must use the native friends screen")
if "YagodkaPage.MESSAGES_WEB" not in main or "https://vk.com/im" not in main:
    missing.append("Official VK messages WebView fallback must remain available")
web_session = read("app/src/main/java/com/vknofeelings/app/VkWebSessionManager.kt")
theme = read("app/src/main/java/com/vknofeelings/app/ui/NoFeelingsTheme.kt")
voice_template = root / ".github/templates/voice-studio/dev/meloda/yagodka/voice"

if "NativeAccountSessionManager" not in main:
    missing.append("Application shell does not use the native account lifecycle manager")
if "shouldOverrideUrlLoading" not in web or "isAllowedVkUrl" not in web:
    missing.append("VK WebView must restrict navigation to HTTPS VK hosts")
if "getCookie(" in web_session or "getCookie(" in web:
    missing.append("WebView cookies must not be read into native credentials")
if "removeAllCookies" not in web_session or "flush()" not in web_session:
    missing.append("VK website session must support explicit clear and persistence")
for token in ("darkColorScheme(", "Color(0xFF100916)", "Color(0xFFFFF7FC)"):
    if token not in theme:
        missing.append("YAGODKA dark berry palette missing " + token)
for filename in ("VoiceStudioPanel.kt", "VoiceRecorder.kt", "OggOpusWriter.kt", "PcmAudioProcessor.kt"):
    if not (voice_template / filename).is_file():
        missing.append("Voice Studio source template missing: " + filename)

if ("Akane" + " VK") in main:
    missing.append("Legacy Akane branding remains in the YAGODKA app shell")

if missing:
    raise RuntimeError("Canonical YAGODKA screen verification failed:\n- " + "\n- ".join(missing))

print("Canonical screen markers passed: Home, Messages, Chat, Profile, Feed, Voice Studio, Settings, Communities/Friends. This is not visual acceptance; inspect the APK on-device.")
