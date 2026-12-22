#!/usr/bin/env python3
"""Add friend profiles, QR image scanning, VK people search and friend requests."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

item = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt"
patch(item,
"""    onToggleImportant: (Long) -> Unit = {}
""",
"""    onToggleImportant: (Long) -> Unit = {},
    onProfileClicked: (UiFriend) -> Unit = {}
""")
patch(item,
"""            modifier = Modifier.weight(1f)
""",
"""            modifier = Modifier.weight(1f).clickable { onProfileClicked(friend) }
""")

friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
patch(friends,
"""import androidx.compose.foundation.layout.Column
""",
"""import android.widget.Toast
import android.graphics.BitmapFactory
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.weight
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import coil.compose.AsyncImage
import com.google.zxing.RGBLuminanceSource
import com.google.zxing.BinaryBitmap
import com.google.zxing.MultiFormatReader
import com.google.zxing.common.HybridBinarizer
import com.slack.eithernet.successOrElse
import dev.meloda.fast.network.service.yagodka.YagodkaDiscoveryService
import kotlinx.coroutines.launch
import org.koin.compose.koinInject
import androidx.compose.foundation.layout.Column
""")
patch(friends,
"""    val regularFriends = filteredFriends.filterNot { it.userId.toString() in importantIds }

    LazyColumn(
""",
"""    val regularFriends = filteredFriends.filterNot { it.userId.toString() in importantIds }
    val discoveryService = koinInject<YagodkaDiscoveryService>()
    var peopleQuery by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf("") }
    var peopleResults by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<List<Map<*, *>>>(emptyList()) }
    var peopleSuggestions by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<List<Map<*, *>>>(emptyList()) }
    var peopleLoading by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf(false) }
    var peopleError by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<String?>(null) }
    var peopleStatus by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<String?>(null) }
    var requestSentIds by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<Set<Long>>(emptySet()) }
    var selectedFriend by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<UiFriend?>(null) }
    var qrResult by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<String?>(null) }
    var qrError by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf<String?>(null) }

    val loadFriendSuggestions: () -> Unit = {
        coroutineScope.launch {
            peopleLoading = true
            peopleError = null
            runCatching {
                discoveryService.getFriendSuggestions(
                    mapOf("count" to "12", "fields" to "photo_100,city,online")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            }.onSuccess { response ->
                peopleSuggestions = (response["items"] as? List<*>).orEmpty().mapNotNull { it as? Map<*, *> }
            }.onFailure {
                peopleError = it.message ?: "Не удалось загрузить рекомендации VK."
            }
            peopleLoading = false
        }
    }
    val searchPeople: () -> Unit = {
        val term = peopleQuery.trim()
        if (term.length < 2) {
            peopleError = "Введите минимум два символа для поиска."
        } else {
            coroutineScope.launch {
                peopleLoading = true
                peopleError = null
                runCatching {
                    discoveryService.searchPeople(
                        mapOf("q" to term, "count" to "20", "fields" to "photo_100,city,online")
                    ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                }.onSuccess { response ->
                    peopleResults = (response["items"] as? List<*>).orEmpty().mapNotNull { it as? Map<*, *> }
                }.onFailure {
                    peopleError = it.message ?: "Не удалось выполнить поиск VK."
                }
                peopleLoading = false
            }
        }
    }
    val sendFriendRequest: (Long) -> Unit = { userId ->
        if (userId !in requestSentIds) {
            coroutineScope.launch {
                requestSentIds = requestSentIds + userId
                peopleError = null
                peopleStatus = null
                runCatching {
                    discoveryService.addFriend(mapOf("user_id" to userId.toString()))
                        .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                }.onSuccess {
                    peopleStatus = "Заявка отправлена в VK."
                }.onFailure {
                    requestSentIds = requestSentIds - userId
                    peopleError = it.message ?: "Не удалось отправить заявку."
                }
            }
        }
    }
    val qrPicker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri == null) {
            qrError = "Изображение не выбрано."
        } else {
            runCatching {
                val bitmap = context.contentResolver.openInputStream(uri)?.use { stream ->
                    BitmapFactory.decodeStream(stream)
                } ?: error("Не удалось открыть изображение.")
                require(bitmap.width > 0 && bitmap.height > 0) { "Пустое изображение." }
                val pixels = IntArray(bitmap.width * bitmap.height)
                bitmap.getPixels(pixels, 0, bitmap.width, 0, 0, bitmap.width, bitmap.height)
                MultiFormatReader().decode(BinaryBitmap(HybridBinarizer(RGBLuminanceSource(bitmap.width, bitmap.height, pixels)))).text
            }.onSuccess {
                qrResult = it
                qrError = null
            }.onFailure {
                qrError = "QR-код не найден. Выбери чёткое изображение с QR-кодом."
            }
        }
    }

    LaunchedEffect(Unit) { loadFriendSuggestions() }

    selectedFriend?.let { friend ->
        AlertDialog(
            onDismissRequest = { selectedFriend = null },
            title = { Text(friend.title) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    AsyncImage(
                        model = friend.avatar?.extractUrl(),
                        contentDescription = "Аватар " + friend.title,
                        modifier = Modifier.size(84.dp).clip(CircleShape),
                        contentScale = ContentScale.Crop
                    )
                    Text("VK ID: " + friend.userId)
                    Text(
                        if (friend.onlineStatus.isOnline()) "Сейчас в сети" else "Не в сети",
                        color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    onMessageClicked(friend.userId)
                    selectedFriend = null
                }) { Text("Написать") }
            },
            dismissButton = {
                TextButton(onClick = { selectedFriend = null }) { Text("Закрыть") }
            },
            shape = RoundedCornerShape(24.dp)
        )
    }

    qrResult?.let { value ->
        val parsed = runCatching { Uri.parse(value) }.getOrNull()
        val safeUrl = parsed?.scheme in listOf("https", "http") && !parsed?.host.isNullOrBlank()
        AlertDialog(
            onDismissRequest = { qrResult = null },
            title = { Text("QR-код распознан") },
            text = { Text(value) },
            confirmButton = {
                if (safeUrl) {
                    TextButton(onClick = {
                        Toast.makeText(context, "Переходы на сайты из QR-кодов отключены.", Toast.LENGTH_SHORT).show()
                        qrResult = null
                    }) { Text("Готово") }
                } else {
                    TextButton(onClick = { qrResult = null }) { Text("Готово") }
                }
            },
            dismissButton = { TextButton(onClick = { qrResult = null }) { Text("Закрыть") } }
        )
    }

    qrError?.let { message ->
        AlertDialog(
            onDismissRequest = { qrError = null },
            title = { Text("Не удалось считать QR") },
            text = { Text(message) },
            confirmButton = { TextButton(onClick = { qrError = null }) { Text("Понятно") } }
        )
    }

    LazyColumn(
""")
patch(friends,
"""        if (importantFriends.isNotEmpty()) {
""",
"""        item {
            Column(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Text("Добавить друга", style = androidx.compose.material3.MaterialTheme.typography.titleLarge)
                OutlinedTextField(
                    value = peopleQuery,
                    onValueChange = { peopleQuery = it.take(100) },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true,
                    label = { Text("Имя или фамилия") }
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = searchPeople, enabled = !peopleLoading) { Text("Найти") }
                    OutlinedButton(onClick = loadFriendSuggestions, enabled = !peopleLoading) { Text("Обновить рекомендации") }
                    OutlinedButton(onClick = { qrPicker.launch("image/*") }) { Text("QR") }
                }
                if (peopleLoading) androidx.compose.material3.CircularProgressIndicator()
                peopleError?.let { Text(it, color = androidx.compose.material3.MaterialTheme.colorScheme.error) }
                peopleStatus?.let { Text(it, color = androidx.compose.material3.MaterialTheme.colorScheme.primary) }
                if (peopleResults.isNotEmpty()) {
                    Text("Результаты поиска", style = androidx.compose.material3.MaterialTheme.typography.titleMedium)
                    peopleResults.forEach { person ->
                        val id = (person["id"] as? Number)?.toLong() ?: 0L
                        if (id > 0L) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                AsyncImage(
                                    model = person["photo_100"] as? String,
                                    contentDescription = null,
                                    modifier = Modifier.size(48.dp).clip(CircleShape)
                                )
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(listOfNotNull(person["first_name"] as? String, person["last_name"] as? String).joinToString(" "))
                                    Text("VK ID: " + id, style = androidx.compose.material3.MaterialTheme.typography.bodySmall)
                                }
                                TextButton(onClick = { sendFriendRequest(id) }, enabled = id !in requestSentIds) {
                                    Text(if (id in requestSentIds) "Отправлено" else "Добавить")
                                }
                            }
                        }
                    }
                }
                Text("Возможные друзья", style = androidx.compose.material3.MaterialTheme.typography.titleMedium)
                peopleSuggestions.forEach { person ->
                    val id = (person["id"] as? Number)?.toLong() ?: 0L
                    if (id > 0L) {
                        val mutual = (person["mutual"] as? List<*>)?.size
                            ?: (person["common_count"] as? Number)?.toInt()
                            ?: 0
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            AsyncImage(
                                model = person["photo_100"] as? String,
                                contentDescription = null,
                                modifier = Modifier.size(52.dp).clip(CircleShape)
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(listOfNotNull(person["first_name"] as? String, person["last_name"] as? String).joinToString(" "))
                                val city = (person["city"] as? Map<*, *>)?.get("title") as? String
                                if (!city.isNullOrBlank()) Text(city, style = androidx.compose.material3.MaterialTheme.typography.bodySmall)
                                Text(
                                    if (mutual > 0) mutual.toString() + " общих друзей" else "Рекомендация VK",
                                    style = androidx.compose.material3.MaterialTheme.typography.bodySmall,
                                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            TextButton(onClick = { sendFriendRequest(id) }, enabled = id !in requestSentIds) {
                                Text(if (id in requestSentIds) "Отправлено" else "Добавить")
                            }
                        }
                    }
                }
            }
        }

        if (importantFriends.isNotEmpty()) {
""")
friends_path = root / friends
friends_source = friends_path.read_text(encoding="utf-8")
callback_anchor = "onToggleImportant = toggleImportant"
callback_count = friends_source.count(callback_anchor)
profile_callback = "onProfileClicked = { onProfileClicked(it.userId) }"
if callback_count == 2:
    friends_source = friends_source.replace(
        callback_anchor,
        callback_anchor + ",\n                    " + profile_callback,
    )
elif callback_count == 0 and friends_source.count(profile_callback) >= 2:
    print("Friend profile callbacks are already installed; skipping duplicate wiring.")
else:
    raise RuntimeError(
        f"{friends}: expected two friend item callbacks or existing profile callbacks, found {callback_count}"
    )
friends_path.write_text(friends_source, encoding="utf-8")

gradle = root / "feature/friends/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
for dep in [
    '    implementation("androidx.activity:activity-compose:1.10.1")',
    '    implementation("com.google.zxing:core:3.5.3")'
]:
    if dep not in g:
        if g.count("dependencies {") != 1:
            raise RuntimeError("friends Gradle dependencies block is not unique")
        g = g.replace("dependencies {", "dependencies {\n" + dep, 1)
gradle.write_text(g, encoding="utf-8")

# Normalize imports after layered feature patches; Compose weight is a RowScope extension, not an import.
friends_path = root / friends
friends_source = friends_path.read_text(encoding="utf-8")
lines = friends_source.splitlines()
seen_imports = set()
normalized = []
for line in lines:
    if line == "import androidx.compose.foundation.layout.weight":
        continue
    if line.startswith("import "):
        if line in seen_imports:
            continue
        seen_imports.add(line)
    normalized.append(line)
friends_path.write_text("\n".join(normalized) + "\n", encoding="utf-8")

print("Friend profiles, QR image scanning, VK people search, suggestions and friend requests installed.")
