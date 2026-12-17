#!/usr/bin/env python3
"""Install local favorites, safe link handling, QR generation and backup integration."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

data = "app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt"
patch(data,
'''@Serializable
data class YagodkaBackup(
''',
'''@Serializable
data class FavoriteLink(
    val id: String,
    val title: String,
    val url: String,
    val collection: String = "Избранное",
    val note: String? = null,
    val createdAt: Long = System.currentTimeMillis()
)

@Serializable
data class YagodkaBackup(
''')
patch(data,
'''    val settings: Map<String, String> = emptyMap(),
    val conversations: List<ConversationMetadata> = emptyList()
) {
''',
'''    val settings: Map<String, String> = emptyMap(),
    val conversations: List<ConversationMetadata> = emptyList(),
    val favorites: List<FavoriteLink> = emptyList()
) {
''')
patch(data,
'''        conversations: List<ConversationMetadata>
    ): YagodkaBackup = YagodkaBackup(
''',
'''        conversations: List<ConversationMetadata>,
        favorites: List<FavoriteLink> = emptyList()
    ): YagodkaBackup = YagodkaBackup(
''')
patch(data,
'''        conversations = conversations.distinctBy { it.peerId }
    )
''',
'''        conversations = conversations.distinctBy { it.peerId },
        favorites = favorites.distinctBy { it.url }
    )
''')
patch(data,
'''                decoded.conversations.any { it.peerId <= 0L } ->
                    BackupValidation.Invalid("Conversation metadata contains an invalid peer ID")
                else -> BackupValidation.Valid(
                    decoded.copy(settings = decoded.settings.filterKeys { it in allowedSettings })
                )
''',
'''                decoded.conversations.any { it.peerId <= 0L } ->
                    BackupValidation.Invalid("Conversation metadata contains an invalid peer ID")
                decoded.favorites.any { favorite ->
                    favorite.title.isBlank() || !isSafeWebUrl(favorite.url)
                } ->
                    BackupValidation.Invalid("Backup contains an invalid favorite link")
                else -> BackupValidation.Valid(
                    decoded.copy(
                        settings = decoded.settings.filterKeys { it in allowedSettings },
                        favorites = decoded.favorites.distinctBy { it.url }
                    )
                )
''')
patch(data,
'''    fun encode(backup: YagodkaBackup): String = json.encodeToString(backup)

    fun validateAndDecode''',
'''    fun encode(backup: YagodkaBackup): String = json.encodeToString(backup)

    private fun isSafeWebUrl(value: String): Boolean = runCatching {
        val uri = java.net.URI(value)
        uri.scheme in setOf("https", "http") && !uri.host.isNullOrBlank()
    }.getOrDefault(false)

    fun validateAndDecode''')
patch(data,
'''class YagodkaConversationStore(context: Context) {
''',
'''class YagodkaFavoritesStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        "yagodka_local_favorites",
        Context.MODE_PRIVATE
    )
    private val codec = Json { ignoreUnknownKeys = true }

    fun getAll(): List<FavoriteLink> {
        val raw = preferences.getString(KEY_DATA, null) ?: return emptyList()
        return runCatching { codec.decodeFromString<List<FavoriteLink>>(raw) }.getOrDefault(emptyList())
    }

    @Synchronized
    fun upsert(item: FavoriteLink) {
        val safe = item.copy(
            title = item.title.trim().take(100),
            url = item.url.trim().take(2048),
            collection = item.collection.trim().take(48).ifBlank { "Избранное" },
            note = item.note?.trim()?.take(240)?.ifBlank { null }
        )
        val updated = getAll().filterNot { it.id == safe.id || it.url == safe.url } + safe
        preferences.edit().putString(KEY_DATA, codec.encodeToString(updated)).apply()
    }

    @Synchronized
    fun remove(id: String) {
        preferences.edit().putString(
            KEY_DATA,
            codec.encodeToString(getAll().filterNot { it.id == id })
        ).apply()
    }

    @Synchronized
    fun replaceAll(items: List<FavoriteLink>) {
        val safe = items.filter {
            it.title.isNotBlank() && runCatching {
                val uri = java.net.URI(it.url)
                uri.scheme in setOf("https", "http") && !uri.host.isNullOrBlank()
            }.getOrDefault(false)
        }.distinctBy { it.url }.take(1000)
        preferences.edit().putString(KEY_DATA, codec.encodeToString(safe)).apply()
    }

    companion object {
        private const val KEY_DATA = "favorites_v1"
    }
}

/** Generates original QR bitmaps for text and web links using the Apache-2.0 ZXing core library. */
object YagodkaQrCode {
    fun create(value: String): android.graphics.Bitmap {
        require(value.isNotBlank() && value.length <= 2048) { "QR text must contain 1–2048 characters" }
        val matrix = com.google.zxing.qrcode.QRCodeWriter().encode(
            value,
            com.google.zxing.BarcodeFormat.QR_CODE,
            512,
            512
        )
        return android.graphics.Bitmap.createBitmap(512, 512, android.graphics.Bitmap.Config.ARGB_8888).apply {
            for (y in 0 until 512) {
                for (x in 0 until 512) {
                    setPixel(x, y, if (matrix[x, y]) android.graphics.Color.BLACK else android.graphics.Color.WHITE)
                }
            }
        }
    }

    fun decode(bitmap: android.graphics.Bitmap): String {
        require(bitmap.width > 0 && bitmap.height > 0)
        val pixels = IntArray(bitmap.width * bitmap.height)
        bitmap.getPixels(pixels, 0, bitmap.width, 0, 0, bitmap.width, bitmap.height)
        val source = com.google.zxing.RGBLuminanceSource(bitmap.width, bitmap.height, pixels)
        val binary = com.google.zxing.BinaryBitmap(com.google.zxing.common.HybridBinarizer(source))
        return com.google.zxing.MultiFormatReader().decode(binary).text
    }
}

class YagodkaConversationStore(context: Context) {
''')
# Keep the existing tests meaningful for the expanded backup schema.
test = root / "app/src/test/kotlin/dev/meloda/fast/yagodka/data/YagodkaBackupCodecTest.kt"
if test.exists():
    src = test.read_text(encoding="utf-8")
    src = src.replace(
        '''        assertEquals(setOf("appearance_color_scheme"), backup.settings.keys)
''',
        '''        assertEquals(setOf("yagodka_color_scheme"), backup.settings.keys)
        assertTrue(backup.favorites.isEmpty())
'''
    )
    test.write_text(src, encoding="utf-8")

# Add the official ZXing core artifact; no copied code or assets.
gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
dependency = '    implementation("com.google.zxing:core:3.5.3")'
if dependency not in g:
    marker = "dependencies {"
    if g.count(marker) != 1:
        raise RuntimeError("app/build.gradle.kts: dependencies block anchor not found uniquely")
    g = g.replace(marker, marker + "\n" + dependency, 1)
    gradle.write_text(g, encoding="utf-8")

screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
patch(screen,
'''import dev.meloda.fast.yagodka.data.YagodkaQrCode
''',
'''import dev.meloda.fast.yagodka.data.YagodkaQrCode
import dev.meloda.fast.datastore.AppSettings
import dev.meloda.fast.datastore.SettingsKeys
''')
patch(screen,
'''                settings = emptyMap(),
''',
'''                settings = mapOf(
                    "appearance_color_scheme" to AppSettings.getInt(SettingsKeys.KEY_COLOR_SCHEME, SettingsKeys.DEFAULT_COLOR_SCHEME).toString(),
                    "appearance_appearance_dark_mode" to AppSettings.getInt(SettingsKeys.KEY_APPEARANCE_DARK_MODE, SettingsKeys.DEFAULT_VALUE_APPEARANCE_DARK_MODE).toString(),
                    "appearance_amoled_theme" to AppSettings.getBoolean(SettingsKeys.KEY_APPEARANCE_AMOLED_THEME, SettingsKeys.DEFAULT_VALUE_APPEARANCE_AMOLED_THEME).toString(),
                    "appearance_use_dynamic_colors" to AppSettings.getBoolean(SettingsKeys.KEY_USE_DYNAMIC_COLORS, SettingsKeys.DEFAULT_VALUE_USE_DYNAMIC_COLORS).toString(),
                    "appearance_language" to (AppSettings.getString(SettingsKeys.KEY_APPEARANCE_LANGUAGE, SettingsKeys.DEFAULT_APPEARANCE_LANGUAGE) ?: ""),
                    "appearance_multiline" to AppSettings.getBoolean(SettingsKeys.KEY_APPEARANCE_MULTILINE, SettingsKeys.DEFAULT_VALUE_MULTILINE).toString(),
                    "use_system_font" to AppSettings.getBoolean(SettingsKeys.KEY_USE_SYSTEM_FONT, SettingsKeys.DEFAULT_USE_SYSTEM_FONT).toString(),
                    "use_blur" to AppSettings.getBoolean(SettingsKeys.KEY_USE_BLUR, SettingsKeys.DEFAULT_USE_BLUR).toString(),
                    "more_animations" to AppSettings.getBoolean(SettingsKeys.KEY_MORE_ANIMATIONS, SettingsKeys.DEFAULT_MORE_ANIMATIONS).toString(),
                    "yagodka_font_scale" to AppSettings.getFloat(SettingsKeys.KEY_YAGODKA_FONT_SCALE, SettingsKeys.DEFAULT_YAGODKA_FONT_SCALE).toString(),
                    "yagodka_interface_scale" to AppSettings.getFloat(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE).toString(),
                    "yagodka_animations_enabled" to AppSettings.getBoolean(SettingsKeys.KEY_YAGODKA_ANIMATIONS_ENABLED, SettingsKeys.DEFAULT_YAGODKA_ANIMATIONS_ENABLED).toString(),
                    "yagodka_animation_style" to AppSettings.getInt(SettingsKeys.KEY_YAGODKA_ANIMATION_STYLE, SettingsKeys.DEFAULT_YAGODKA_ANIMATION_STYLE).toString(),
                    "yagodka_animation_duration" to AppSettings.getInt(SettingsKeys.KEY_YAGODKA_ANIMATION_DURATION, SettingsKeys.DEFAULT_YAGODKA_ANIMATION_DURATION).toString(),
                    "yagodka_privacy_notification_preview" to privacyCenter.notificationPreviewMode.toString(),
                    "yagodka_privacy_lock_enabled" to privacyCenter.localLockEnabled.toString(),
                    "yagodka_privacy_lock_timeout" to privacyCenter.lockTimeoutSeconds.toString()
                ),
''')
patch(screen,
'''                        conversationStore.replaceAll(backup.conversations)
                        favoritesStore.replaceAll(backup.favorites)
                        favorites = favoritesStore.getAll()
''',
'''                        conversationStore.replaceAll(backup.conversations)
                        favoritesStore.replaceAll(backup.favorites)
                        backup.settings["appearance_color_scheme"]?.toIntOrNull()?.let { AppSettings.Appearance.selectedColorScheme = it }
                        backup.settings["appearance_appearance_dark_mode"]?.toIntOrNull()?.let { AppSettings.put(SettingsKeys.KEY_APPEARANCE_DARK_MODE, it) }
                        backup.settings["appearance_amoled_theme"]?.toBooleanStrictOrNull()?.let { AppSettings.Appearance.enableAmoledDark = it }
                        backup.settings["appearance_use_dynamic_colors"]?.toBooleanStrictOrNull()?.let { AppSettings.Appearance.enableDynamicColors = it }
                        backup.settings["appearance_language"]?.let { AppSettings.Appearance.appLanguage = it }
                        backup.settings["appearance_multiline"]?.toBooleanStrictOrNull()?.let { AppSettings.Appearance.enableMultiline = it }
                        backup.settings["use_system_font"]?.toBooleanStrictOrNull()?.let { AppSettings.Appearance.useSystemFont = it }
                        backup.settings["use_blur"]?.toBooleanStrictOrNull()?.let { AppSettings.Experimental.useBlur = it }
                        backup.settings["more_animations"]?.toBooleanStrictOrNull()?.let { AppSettings.Experimental.moreAnimations = it }
                        backup.settings["yagodka_font_scale"]?.toFloatOrNull()?.let { AppSettings.Appearance.fontScale = it }
                        backup.settings["yagodka_interface_scale"]?.toFloatOrNull()?.let { AppSettings.Appearance.interfaceScale = it }
                        backup.settings["yagodka_animations_enabled"]?.toBooleanStrictOrNull()?.let { AppSettings.Appearance.animationsEnabled = it }
                        backup.settings["yagodka_animation_style"]?.toIntOrNull()?.let { AppSettings.Appearance.animationStyle = it }
                        backup.settings["yagodka_animation_duration"]?.toIntOrNull()?.let { AppSettings.Appearance.animationDuration = it }
                        backup.settings["yagodka_privacy_notification_preview"]?.toIntOrNull()?.let {
                            privacyCenter.notificationPreviewMode = it
                            notificationPreviewMode = it
                        }
                        backup.settings["yagodka_privacy_lock_enabled"]?.toBooleanStrictOrNull()?.let {
                            privacyCenter.localLockEnabled = it
                            localLockEnabled = it
                        }
                        backup.settings["yagodka_privacy_lock_timeout"]?.toIntOrNull()?.let { privacyCenter.lockTimeoutSeconds = it }
                        favorites = favoritesStore.getAll()
''')
patch(screen,
'''import androidx.compose.material3.Button
''',
'''import android.content.Intent
import android.net.Uri
import android.graphics.BitmapFactory
import androidx.compose.foundation.Image
import androidx.compose.material3.Button
''')
patch(screen,
'''import androidx.compose.ui.Modifier
''',
'''import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
''')
patch(screen,
'''import dev.meloda.fast.yagodka.data.YagodkaConversationStore
''',
'''import dev.meloda.fast.yagodka.data.YagodkaConversationStore
import dev.meloda.fast.yagodka.data.YagodkaFavoritesStore
import dev.meloda.fast.yagodka.data.FavoriteLink
import dev.meloda.fast.yagodka.data.YagodkaQrCode
import dev.meloda.fast.datastore.AppSettings
import dev.meloda.fast.datastore.SettingsKeys
''')
patch(screen,
'''    val conversationStore = remember { YagodkaConversationStore(context) }
    val privacyCenter''',
'''    val conversationStore = remember { YagodkaConversationStore(context) }
    val favoritesStore = remember { YagodkaFavoritesStore(context) }
    var favorites by remember { mutableStateOf(favoritesStore.getAll()) }
    var favoriteTitle by remember { mutableStateOf("") }
    var favoriteUrl by remember { mutableStateOf("") }
    var favoriteCollection by remember { mutableStateOf("Избранное") }
    var favoriteNote by remember { mutableStateOf("") }
    var qrText by remember { mutableStateOf("") }
    var qrScanResult by remember { mutableStateOf<String?>(null) }
    val privacyCenter''')
patch(screen,
'''                conversations = conversationStore.getAll()
            )
''',
'''                conversations = conversationStore.getAll(),
                favorites = favoritesStore.getAll()
            )
''')
patch(screen,
'''                        conversationStore.replaceAll(backup.conversations)
                        pendingBackup = null
                        status = "Локальные метки и категории восстановлены."
''',
'''                        conversationStore.replaceAll(backup.conversations)
                        favoritesStore.replaceAll(backup.favorites)
                        favorites = favoritesStore.getAll()
                        pendingBackup = null
                        status = "Восстановлены локальные метки, категории и избранное."
''')
anchor = '''        item {
            HubCard("Медиатека VK",'''
card = '''        item {
            HubCard("Избранное и QR-инструменты", "Личные ссылки и коллекции хранятся локально. QR-код создаётся на устройстве.") {
                OutlinedTextField(
                    value = favoriteTitle,
                    onValueChange = { favoriteTitle = it.take(100) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Название") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = favoriteUrl,
                    onValueChange = { favoriteUrl = it.take(2048) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Ссылка http(s)") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = favoriteCollection,
                    onValueChange = { favoriteCollection = it.take(48) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Коллекция") },
                    singleLine = true
                )
                OutlinedTextField(
                    value = favoriteNote,
                    onValueChange = { favoriteNote = it.take(240) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Заметка (необязательно)") },
                    singleLine = true
                )
                Button(onClick = {
                    val normalized = favoriteUrl.trim()
                    val parsed = runCatching { Uri.parse(normalized) }.getOrNull()
                    if (favoriteTitle.isBlank() || parsed?.scheme !in listOf("http", "https") || parsed.host.isNullOrBlank()) {
                        status = "Укажи название и корректную ссылку http или https."
                    } else {
                        favoritesStore.upsert(
                            FavoriteLink(
                                id = java.util.UUID.randomUUID().toString(),
                                title = favoriteTitle,
                                url = normalized,
                                collection = favoriteCollection,
                                note = favoriteNote
                            )
                        )
                        favorites = favoritesStore.getAll()
                        favoriteTitle = ""
                        favoriteUrl = ""
                        favoriteNote = ""
                        status = "Ссылка добавлена в локальное избранное."
                    }
                }) { Text("Добавить в избранное") }
                if (favorites.isEmpty()) {
                    Text("Сохранённых ссылок пока нет.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                } else {
                    favorites.groupBy { it.collection }.forEach { (collection, entries) ->
                        Text(collection, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
                        entries.forEach { entry ->
                            Column(modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                                Text(entry.title, fontWeight = FontWeight.SemiBold)
                                Text(entry.url, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                if (!entry.note.isNullOrBlank()) Text(entry.note, style = MaterialTheme.typography.bodySmall)
                                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    OutlinedButton(onClick = {
                                        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(entry.url)))
                                    }) { Text("Открыть") }
                                    OutlinedButton(onClick = {
                                        favoritesStore.remove(entry.id)
                                        favorites = favoritesStore.getAll()
                                        status = "Запись удалена из локального избранного."
                                    }) { Text("Удалить") }
                                }
                            }
                        }
                    }
                }
                OutlinedTextField(
                    value = qrText,
                    onValueChange = { qrText = it.take(2048) },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Текст или ссылка для QR") },
                    minLines = 2
                )
                val qrResult = remember(qrText) {
                    if (qrText.isBlank()) null else runCatching { YagodkaQrCode.create(qrText) }
                }
                qrResult?.getOrNull()?.let { bitmap ->
                    Image(
                        bitmap = bitmap.asImageBitmap(),
                        contentDescription = "Созданный QR-код",
                        modifier = Modifier.fillMaxWidth().padding(12.dp)
                    )
                }
                qrResult?.exceptionOrNull()?.message?.let { Text(it, color = MaterialTheme.colorScheme.error) }
                val qrImagePicker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
                    if (uri == null) {
                        qrScanResult = "Выбор изображения отменён."
                    } else {
                        runCatching {
                            context.contentResolver.openInputStream(uri)?.use { stream ->
                                BitmapFactory.decodeStream(stream)?.let(YagodkaQrCode::decode)
                                    ?: error("Не удалось прочитать изображение.")
                            } ?: error("Файл недоступен.")
                        }.onSuccess { qrScanResult = it }
                            .onFailure { qrScanResult = "QR-код не найден или изображение не читается." }
                    }
                }
                OutlinedButton(onClick = { qrImagePicker.launch("image/*") }) { Text("Считать QR с изображения") }
                qrScanResult?.let { scanned ->
                    Text("Результат: " + scanned, style = MaterialTheme.typography.bodySmall)
                    val scannedUri = runCatching { Uri.parse(scanned) }.getOrNull()
                    if (scannedUri?.scheme in listOf("http", "https") && !scannedUri.host.isNullOrBlank()) {
                        OutlinedButton(onClick = {
                            context.startActivity(Intent(Intent.ACTION_VIEW, scannedUri))
                        }) { Text("Открыть ссылку") }
                    }
                }
                Text("QR-код генерируется и считывается локально из изображения. Камерный сканер добавим отдельно с системным разрешением.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        item {
            HubCard("Медиатека VK",'''
patch(screen, anchor, card)

# Extend strict UI verification to guard the new feature entry points.
verifier = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
content = verifier.read_text(encoding="utf-8")
for required in ["Избранное и QR-инструменты", "YagodkaQrCode.create", "favoritesStore.replaceAll"]:
    if required not in content:
        raise RuntimeError(f"Yagodka systems screen missing required integration: {required}")

print("Yagodka NEXT local favorites, safe QR generation and backup integration installed.")
