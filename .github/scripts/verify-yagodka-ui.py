#!/usr/bin/env python3
"""Verify the canonical YAGODKA NEXT app shell and active feature surfaces."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Required YAGODKA source is missing: {relative}")
    return path.read_text(encoding="utf-8")


checks = {
    "canonical application shell": (
        "app/src/main/java/com/vknofeelings/app/MainActivity.kt",
        (
            "private fun YagodkaRoot()",
            "NativeAccountSessionManager",
            "YagodkaPage.MESSAGES -> VkWebLoginScreen(",
            "YagodkaPage.CHAT -> VkWebLoginScreen(",
            'initialUrl = lastMessagesUrl',
            'onUrlChanged = { url ->',
            "YagodkaNativeProfileScreen(",
            "NavigationBar",
            "YagodkaPage.MESSAGES",
            "VkWebLoginScreen(",
        ),
    ),
    "native conversations and messages": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt",
        (
            "fun YagodkaNativeMessagesScreen(",
            "fun YagodkaNativeChatScreen(",
            "ConvoUseCase",
            "MessagesUseCase",
            "onOpenWebMessages",
            "processState",
        ),
    ),
    "YAGODKA Home, Services and Voice Studio": (
        "app/src/main/java/com/vknofeelings/app/ui/YagodkaScreens.kt",
        (
            "fun YagodkaHomeScreen(",
            "fun YagodkaServicesScreen(",
            "VoiceStudioPanel",
            "YagodkaVoiceScreen(",
        ),
    ),
    "dark berry theme and readable contrast": (
        "app/src/main/java/com/vknofeelings/app/ui/NoFeelingsTheme.kt",
        (
            "fun NoFeelingsTheme(",
            "darkColorScheme(",
            "Color(0xFF100916)",
            "Color(0xFFFFF7FC)",
            "onBackground = NFText",
            "onSurface = NFText",
        ),
    ),
    "official VK website session isolation": (
        "app/src/main/java/com/vknofeelings/app/VkWebSessionManager.kt",
        (
            "CookieManager.getInstance()",
            "setAcceptCookie(true)",
            "flush()",
            "removeAllCookies",
            "WebStorage.getInstance().deleteAllData()",
        ),
    ),
    "encrypted native per-account session vault": (
        "core/data/src/main/kotlin/dev/meloda/fast/data/EncryptedSessionVault.kt",
        (
            'ANDROID_KEY_STORE = "AndroidKeyStore"',
            'TRANSFORMATION = "AES/GCM/NoPadding"',
            "KeyGenParameterSpec.Builder",
            "GCMParameterSpec",
            "cipher.updateAAD(aad.toByteArray(StandardCharsets.UTF_8))",
            '"legacy:$accountId"',
            '"vkid:$accountId"',
        ),
    ),
    "native account lifecycle": (
        "app/src/main/java/com/vknofeelings/app/data/NativeAccountSessionManager.kt",
        (
            "restoreActive()",
            "switchTo(accountId: Long)",
            "logout(",
            "cacheCleaner.clearAll(accountId.takeIf { it > 0L })",
            "LongPollingService.runningState",
        ),
    ),
    "account-keyed native Room cache": (
        "core/database/src/main/kotlin/dev/meloda/fast/database/CacheDatabase.kt",
        (
            "AccountVkConvoEntity::class",
            "AccountVkMessageEntity::class",
            "AccountVkUserEntity::class",
            "AccountVkGroupEntity::class",
            "version = 14",
            "accountVkConvoDao()",
            "accountVkMessageDao()",
            "accountVkUserDao()",
            "accountVkGroupDao()",
        ),
    ),
    "account-owned cache migration and repository boundary": (
        "core/data/src/main/kotlin/dev/meloda/fast/data/AccountOwnedEntityCache.kt",
        (
            "sessionContext.activeAccountId",
            "convoDao.upsertAll",
            "messageDao.upsertAll",
            "userDao.upsertAll",
            "groupDao.upsertAll",
            "Cannot access native entity cache without an active account",
        ),
    ),
    "offline account-owned conversation and message reads": (
        "core/data/src/main/kotlin/dev/meloda/fast/data/AccountOwnedEntityCache.kt",
        (
            "convoDao.getPage(accountId, limit, offset)",
            "convoDao.getByIds(accountId, ids)",
            "messageDao.getHistoryPage(accountId, peerId, limit, offset)",
            "VkMemoryCache.appendConvos(accountId, enrichedConvos)",
            "VkMemoryCache.appendMessages(accountId, enrichedMessages)",
            "lastMessageIds = convos.mapNotNull { it.lastMessageId }",
            "lastMessage = convo.lastMessageId?.let(messagesById::get)",
            "suspend fun updateMessageDeleted(peerId: Long, cmId: Long, deleted: Boolean)",
            "suspend fun updateMessageImportant(peerId: Long, cmId: Long, important: Boolean)",
            "suspend fun updateMessageSpam(peerId: Long, cmId: Long, spam: Boolean)",
            "updateArchived(accountId, peerId, archived)",
        ),
    ),
    "native UI local-cache fallback": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
        (
            "convoUseCase.getCachedConvosByIds",
            "messagesUseCase.getCachedHistory",
        ),
    ),
    "conversation list local-cache fallback": (
        "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
        (
            "convoUseCase.getCachedConvos(LOAD_COUNT, offset)",
            "isPaginationExhausted = true",
        ),
    ),
    "safe legacy credential migration": (
        "app/src/main/java/com/vknofeelings/app/data/FastMessengerSessionRestorer.kt",
        (
            "sessionVault.read(accountId)",
            "sessionVault.write(accountId, migrated)",
            "clearLegacyCredentials(accountId)",
        ),
    ),
    "account-boundary message cache clearing": (
        "core/data/src/main/kotlin/dev/meloda/fast/data/AccountCacheCleaner.kt",
        (
            "convoDao.clearAll()",
            "messageDao.clearAll()",
            "userDao.clearAll()",
            "groupDao.clearAll()",
            "VkMemoryCache.clear()",
        ),
    ),
}

missing = []
for label, (relative, anchors) in checks.items():
    source = read(relative)
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{label} ({relative}): {', '.join(absent)}")

web_session = read("app/src/main/java/com/vknofeelings/app/VkWebSessionManager.kt")
if "getCookie(" in web_session or "CookieManager.getInstance().getCookie" in web_session:
    missing.append("WebView cookies must never be read or exposed as native API credentials")

voice_template = root / ".github/templates/voice-studio/dev/meloda/yagodka/voice"
for filename in ("VoiceStudioPanel.kt", "VoiceRecorder.kt", "OggOpusWriter.kt", "PcmAudioProcessor.kt"):
    if not (voice_template / filename).is_file():
        missing.append(f"Voice Studio source template missing: {filename}")

workflow = read(".github/workflows/build.yml")
required_steps = (
    "prepare-yagodka-neon-ui.py",
    "verify-yagodka-ui.py",
    "prepare-yagodka-p1-token-cache.py",
    "verify-yagodka-p1-token-cache.py",
    "Compile YAGODKA app Kotlin sources",
    "Run full unit tests across modules",
    "Build Yagodka APKs",
)
positions = [workflow.find(step) for step in required_steps]
if any(position < 0 for position in positions) or positions != sorted(positions):
    missing.append("workflow must apply the canonical UI and session checks before Kotlin compilation, tests and APK packaging")

if missing:
    raise RuntimeError("Canonical YAGODKA NEXT verification failed:\n- " + "\n- ".join(missing))

print("Canonical YAGODKA NEXT verification passed: app shell, native messaging implementation retained, official VK WebView message routing, isolated session, encrypted native accounts, cache boundaries, dark berry theme and Voice Studio.")
