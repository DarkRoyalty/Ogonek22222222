#!/usr/bin/env python3
"""Install Yagodka NEXT local-data and backup foundations into the pinned app source."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def write(relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

write(
    "app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt",
    r'''package dev.meloda.fast.yagodka.data

import android.content.Context
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.decodeFromString
import kotlinx.serialization.json.Json

/** Device-only metadata for a VK conversation. It never changes VK server state. */
@Serializable
data class ConversationMetadata(
    val peerId: Long,
    val category: String? = null,
    val labels: List<String> = emptyList(),
    val locallyArchived: Boolean = false,
    val alias: String? = null,
    val updatedAt: Long = System.currentTimeMillis()
)

@Serializable
data class YagodkaBackup(
    val format: String = FORMAT,
    val schemaVersion: Int = CURRENT_SCHEMA,
    val createdAt: String,
    val appVersion: String,
    val settings: Map<String, String> = emptyMap(),
    val conversations: List<ConversationMetadata> = emptyList()
) {
    companion object {
        const val FORMAT = "yagodka-backup"
        const val CURRENT_SCHEMA = 1
    }
}

sealed interface BackupValidation {
    data class Valid(val backup: YagodkaBackup) : BackupValidation
    data class Invalid(val reason: String) : BackupValidation
}

/** Only explicitly allow-listed preferences are exportable. Authentication secrets are excluded. */
object YagodkaBackupCodec {
    private val json = Json {
        ignoreUnknownKeys = false
        prettyPrint = true
        encodeDefaults = true
    }

    private val allowedSettings = setOf(
        "appearance_color_scheme",
        "appearance_appearance_dark_mode",
        "appearance_amoled_theme",
        "appearance_use_dynamic_colors",
        "appearance_language",
        "appearance_multiline",
        "use_system_font",
        "use_blur",
        "more_animations",
        "yagodka_font_scale",
        "yagodka_interface_scale",
        "yagodka_animations_enabled",
        "yagodka_animation_style",
        "yagodka_animation_duration",
        "yagodka_privacy_notification_preview",
        "yagodka_privacy_lock_enabled",
        "yagodka_privacy_lock_timeout"
    )

    fun create(
        createdAt: String,
        appVersion: String,
        settings: Map<String, String>,
        conversations: List<ConversationMetadata>
    ): YagodkaBackup = YagodkaBackup(
        createdAt = createdAt,
        appVersion = appVersion,
        settings = settings.filterKeys { it in allowedSettings },
        conversations = conversations.distinctBy { it.peerId }
    )

    fun encode(backup: YagodkaBackup): String = json.encodeToString(backup)

    fun validateAndDecode(raw: String, maxBytes: Int = 2 * 1024 * 1024): BackupValidation {
        if (raw.toByteArray(Charsets.UTF_8).size > maxBytes) {
            return BackupValidation.Invalid("Backup file is too large")
        }
        return try {
            val decoded = json.decodeFromString<YagodkaBackup>(raw)
            when {
                decoded.format != YagodkaBackup.FORMAT ->
                    BackupValidation.Invalid("Unknown backup format")
                decoded.schemaVersion != YagodkaBackup.CURRENT_SCHEMA ->
                    BackupValidation.Invalid("Unsupported backup schema version")
                decoded.createdAt.isBlank() || decoded.appVersion.isBlank() ->
                    BackupValidation.Invalid("Required backup metadata is missing")
                decoded.conversations.any { it.peerId <= 0L } ->
                    BackupValidation.Invalid("Conversation metadata contains an invalid peer ID")
                else -> BackupValidation.Valid(
                    decoded.copy(settings = decoded.settings.filterKeys { it in allowedSettings })
                )
            }
        } catch (_: Exception) {
            BackupValidation.Invalid("Backup file is malformed")
        }
    }
}

/** Persistent local metadata store. This class does not call VK API. */
class YagodkaConversationStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        "yagodka_local_conversations",
        Context.MODE_PRIVATE
    )
    private val codec = Json { ignoreUnknownKeys = true }

    fun getAll(): List<ConversationMetadata> {
        val raw = preferences.getString(KEY_DATA, null) ?: return emptyList()
        return runCatching {
            codec.decodeFromString<List<ConversationMetadata>>(raw)
        }.getOrDefault(emptyList())
    }

    fun get(peerId: Long): ConversationMetadata? =
        getAll().firstOrNull { it.peerId == peerId }

    @Synchronized
    fun upsert(metadata: ConversationMetadata) {
        val updated = getAll().filterNot { it.peerId == metadata.peerId } + metadata.copy(
            labels = metadata.labels.map(String::trim).filter(String::isNotEmpty).distinct().take(20),
            category = metadata.category?.trim()?.take(64)?.ifBlank { null },
            alias = metadata.alias?.trim()?.take(80)?.ifBlank { null },
            updatedAt = System.currentTimeMillis()
        )
        preferences.edit().putString(KEY_DATA, codec.encodeToString(updated)).apply()
    }

    @Synchronized
    fun replaceAll(items: List<ConversationMetadata>) {
        val safe = items.filter { it.peerId > 0L }.distinctBy { it.peerId }
        preferences.edit().putString(KEY_DATA, codec.encodeToString(safe)).apply()
    }

    fun clear() {
        preferences.edit().remove(KEY_DATA).apply()
    }

    companion object {
        private const val KEY_DATA = "conversation_metadata_v1"
    }
}
'''
)

write(
    "app/src/test/kotlin/dev/meloda/fast/yagodka/data/YagodkaBackupCodecTest.kt",
    r'''package dev.meloda.fast.yagodka.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class YagodkaBackupCodecTest {
    @Test
    fun backupRoundTripPreservesLocalDataAndAllowedSettings() {
        val backup = YagodkaBackupCodec.create(
            createdAt = "2026-12-18T00:00:00Z",
            appVersion = "test",
            settings = mapOf(
                "appearance_color_scheme" to "2",
                "access_token" to "must-not-export"
            ),
            conversations = listOf(
                ConversationMetadata(
                    peerId = 2000000001L,
                    category = "Friends",
                    labels = listOf("Important"),
                    locallyArchived = true
                )
            )
        )

        assertEquals("Unexpected exported settings: ${backup.settings}", setOf("appearance_color_scheme"), backup.settings.keys)
        val decoded = YagodkaBackupCodec.validateAndDecode(YagodkaBackupCodec.encode(backup))
        assertTrue("Backup round-trip decode failed: $decoded", decoded is BackupValidation.Valid)
        assertEquals(backup, (decoded as BackupValidation.Valid).backup)
    }

    @Test
    fun malformedBackupIsRejected() {
        assertTrue(YagodkaBackupCodec.validateAndDecode("{not-json") is BackupValidation.Invalid)
    }

    @Test
    fun unknownSchemaIsRejected() {
        val raw = """{"format":"yagodka-backup","schemaVersion":99,"createdAt":"now","appVersion":"x","settings":{},"conversations":[]}"""
        assertTrue(YagodkaBackupCodec.validateAndDecode(raw) is BackupValidation.Invalid)
    }

    @Test
    fun oversizedBackupIsRejected() {
        assertTrue(
            YagodkaBackupCodec.validateAndDecode("x".repeat(32), maxBytes = 8)
                is BackupValidation.Invalid
        )
    }
}
'''
)


write(
    "app/src/main/kotlin/dev/meloda/fast/yagodka/privacy/YagodkaPrivacyCenter.kt",
    r'''package dev.meloda.fast.yagodka.privacy

import android.content.Context

/**
 * Device-local privacy preferences. These settings do not alter VK server privacy
 * or guarantee that a read receipt can be suppressed outside supported app flows.
 */
class YagodkaPrivacyCenter(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        "yagodka_privacy_center",
        Context.MODE_PRIVATE
    )

    var notificationPreviewMode: Int
        get() = preferences.getInt(KEY_PREVIEW, PREVIEW_FULL).coerceIn(PREVIEW_FULL, PREVIEW_HIDDEN)
        set(value) = preferences.edit().putInt(KEY_PREVIEW, value.coerceIn(PREVIEW_FULL, PREVIEW_HIDDEN)).apply()

    var localLockEnabled: Boolean
        get() = preferences.getBoolean(KEY_LOCK_ENABLED, false)
        set(value) = preferences.edit().putBoolean(KEY_LOCK_ENABLED, value).apply()

    var lockTimeoutSeconds: Int
        get() = preferences.getInt(KEY_LOCK_TIMEOUT, 0).coerceIn(0, 3600)
        set(value) = preferences.edit().putInt(KEY_LOCK_TIMEOUT, value.coerceIn(0, 3600)).apply()

    fun cacheSizeBytes(context: Context): Long {
        val cacheBytes = context.cacheDir.listFiles()
            ?.filterNot { it.name == "voice-notes" }
            ?.sumOf(::directorySize) ?: 0L
        val externalBytes = context.externalCacheDir?.let(::directorySize) ?: 0L
        return cacheBytes + externalBytes
    }

    /** Clears only disposable cache directories; filesDir and account data are untouched. */
    fun clearDisposableCache(context: Context): Long {
        val before = cacheSizeBytes(context)
        // Keep Voice Studio drafts: they are stored in cacheDir/voice-notes.
        context.cacheDir.listFiles()
            ?.filterNot { it.name == "voice-notes" }
            ?.forEach(::deleteRecursivelySafely)
        context.externalCacheDir?.listFiles()?.forEach(::deleteRecursivelySafely)
        return (before - cacheSizeBytes(context)).coerceAtLeast(0L)
    }

    private fun directorySize(file: java.io.File): Long {
        if (!file.exists()) return 0L
        if (file.isFile) return file.length()
        return file.listFiles()?.sumOf(::directorySize) ?: 0L
    }

    private fun deleteRecursivelySafely(file: java.io.File) {
        if (file.isDirectory) file.listFiles()?.forEach(::deleteRecursivelySafely)
        runCatching { file.delete() }
    }

    companion object {
        const val PREVIEW_FULL = 0
        const val PREVIEW_SENDER_ONLY = 1
        const val PREVIEW_HIDDEN = 2
        private const val KEY_PREVIEW = "notification_preview_mode"
        private const val KEY_LOCK_ENABLED = "local_lock_enabled"
        private const val KEY_LOCK_TIMEOUT = "local_lock_timeout_seconds"
    }
}
'''
)

write(
    "app/src/main/kotlin/dev/meloda/fast/yagodka/media/MediaHubModels.kt",
    r'''package dev.meloda.fast.yagodka.media

/** Media Hub categories backed by the app's existing VK repositories and viewers. */
enum class MediaHubSection {
    Photos,
    Videos,
    Music,
    Documents
}

sealed interface MediaPlaybackState {
    data object Idle : MediaPlaybackState
    data class Loading(val itemId: String) : MediaPlaybackState
    data class Playing(val itemId: String, val positionMs: Long, val durationMs: Long) : MediaPlaybackState
    data class Paused(val itemId: String, val positionMs: Long, val durationMs: Long) : MediaPlaybackState
    data class Failed(val itemId: String, val message: String) : MediaPlaybackState
}

/** Stable identifiers are supplied by VK objects; no media is fabricated locally. */
data class MediaHubItem(
    val id: String,
    val title: String,
    val subtitle: String?,
    val section: MediaHubSection,
    val sourceUri: String?,
    val isPlayable: Boolean
)
'''
)

print("Yagodka NEXT local-data foundation installed: persistent conversation metadata and validated, secret-safe backup codec.")
