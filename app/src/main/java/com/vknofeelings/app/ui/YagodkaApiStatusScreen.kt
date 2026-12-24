package com.vknofeelings.app.ui

import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CloudDone
import androidx.compose.material.icons.filled.CloudOff
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.VkApiCallResult
import com.vknofeelings.app.data.VkApiClient
import com.vknofeelings.app.data.VkApiConfig
import com.vknofeelings.app.data.vk.VkIdPkcePrototype
import com.vknofeelings.app.VkWebSessionManager
import com.vknofeelings.app.data.vk.VkSessionStore
import com.vknofeelings.app.data.vk.VkAuthManager
import org.koin.core.context.GlobalContext
import dev.meloda.fast.data.db.AccountsRepository
import dev.meloda.fast.data.UserConfig
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val ApiPink = Color(0xFFE84AAE)
private val ApiWhite = Color(0xFFFFF4FB)
private val ApiMuted = Color(0xFFB49AAF)
private val ApiCard = Color(0xFF1B101D)
private val ApiGreen = Color(0xFF65D6A3)
private val ApiRed = Color(0xFFFFA0AC)

private data class ApiProbeResult(
    val title: String,
    val method: String,
    val result: VkApiCallResult? = null,
    val note: String? = null
) {
    val passed: Boolean get() = result != null && result.errorCategory == null
}

@Composable
fun YagodkaApiStatusScreen() {
    val context = LocalContext.current
    val authManager = remember(context) { VkAuthManager(context) }
    val sessionStore = authManager.sessionStore
    val hasWebSessionCookies = remember(context) { VkWebSessionManager.hasSessionCookies() }
    val clipboard = LocalClipboardManager.current
    val scope = rememberCoroutineScope()
    var loading by remember { mutableStateOf(false) }
    var connected by remember { mutableStateOf<Boolean?>(null) }
    var status by remember { mutableStateOf("Проверка ещё не запускалась") }
    var results by remember { mutableStateOf<List<ApiProbeResult>>(emptyList()) }
    var logText by remember { mutableStateOf("Лог ещё не сформирован. Нажмите «Запустить полную проверку».") }
    var copied by remember { mutableStateOf(false) }
    val exportLog = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("text/plain")
    ) { uri ->
        if (uri != null) {
            runCatching {
                context.contentResolver.openOutputStream(uri)?.bufferedWriter()?.use { writer ->
                    writer.write(logText)
                } ?: error("Не удалось открыть файл для записи")
            }.onSuccess {
                status = "Диагностический TXT сохранён"
            }.onFailure {
                status = "Не удалось сохранить TXT: ${it.javaClass.simpleName}"
            }
        }
    }

    fun checkApi() {
        if (loading) return
        loading = true
        connected = null
        copied = false
        results = emptyList()
        status = "Проверяем авторизацию и методы VK…"
        val storedToken = sessionStore.getAccessToken()?.takeIf { it.isNotBlank() }
        val packageInfo = context.packageManager.getPackageInfo(context.packageName, 0)
        val tokenExpiresAt = sessionStore.getAccessTokenExpiresAtMillis()
        val now = System.currentTimeMillis()
        logText = buildString {
            append("YAGODKA NEXT — COMPLETE VK DIAGNOSTICS\n")
            append("Начало: ").append(SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(Date())).append('\n')
            append("APP PACKAGE: ").append(context.packageName).append('\n')
            append("APP VERSION: ").append(packageInfo.versionName ?: "unknown")
                .append(" (").append(packageInfo.versionCode).append(")\n")
            append("DEVICE: ").append(Build.MANUFACTURER).append(' ').append(Build.MODEL)
                .append(" | Android ").append(Build.VERSION.RELEASE)
                .append(" (API ").append(Build.VERSION.SDK_INT).append(")\n")
            append("VK ID CLIENT ID: ").append(VkIdPkcePrototype.CLIENT_ID).append('\n')
            append("VK ID REDIRECT URI: ").append(VkIdPkcePrototype.REDIRECT_URI).append('\n')
            append("VK ID AUTH ENDPOINT: ").append(VkIdPkcePrototype.AUTHORIZATION_ENDPOINT).append('\n')
            append("VK ID TOKEN ENDPOINT: ").append(VkIdPkcePrototype.TOKEN_ENDPOINT).append('\n')
            append("VK API BASE: ").append(VkApiConfig.API_BASE_URL).append("/<method>\n")
            append("VK API VERSION: ").append(VkApiConfig.API_VERSION).append('\n')
            append("OAUTH ACCESS TOKEN STORED: ").append(if (storedToken == null) "no" else "yes").append('\n')
            append("OAUTH REFRESH TOKEN STORED: ").append(if (sessionStore.getRefreshToken().isNullOrBlank()) "no" else "yes").append('\n')
            append("DEVICE ID STORED: ").append(if (sessionStore.getDeviceId().isNullOrBlank()) "no" else "yes").append('\n')
            append("VK USER ID STORED: ").append(if (sessionStore.getUserId().isNullOrBlank()) "no (value hidden)" else "yes (value hidden)").append('\n')
            append("TOKEN EXPIRY: ").append(when {
                tokenExpiresAt <= 0L -> "unknown/not provided"
                tokenExpiresAt <= now -> "expired"
                else -> "valid for ${(tokenExpiresAt - now) / 1000L} seconds"
            }).append('\n')
            append("WEB SESSION COOKIES PRESENT: ").append(if (hasWebSessionCookies) "yes (values hidden)" else "no").append('\n')
            append("STORED OAUTH SCOPES: ").append(sessionStore.getGrantedScopes()?.takeIf { it.isNotBlank() } ?: "not returned by VK ID").append("\n\n")
        }

        scope.launch {
            var refreshError: String? = null
            val refreshWasNeeded = tokenExpiresAt > 0L && tokenExpiresAt <= System.currentTimeMillis() + 60_000L
            val token = if (storedToken == null) null else runCatching {
                authManager.getValidAccessToken()
            }.getOrElse {
                refreshError = it.javaClass.simpleName + ": " + (it.message ?: "no message")
                null
            }
            logText += "TOKEN REFRESH REQUIRED: ${if (refreshWasNeeded) "yes" else "no/unknown"}\n"
            logText += "TOKEN REFRESH RESULT: ${when {
                storedToken == null -> "not attempted (no stored access token)"
                refreshError != null -> "failed"
                refreshWasNeeded -> "success"
                else -> "not needed"
            }}\n"
            if (refreshError != null) logText += "TOKEN REFRESH ERROR: $refreshError\n"
            logText += "VALID ACCESS TOKEN AVAILABLE: ${if (token.isNullOrBlank()) "no" else "yes"}\n"
            logText += "OAUTH SCOPES AFTER SESSION CHECK: ${sessionStore.getGrantedScopes()?.takeIf { it.isNotBlank() } ?: "not returned"}\n"
            val client = VkApiClient(accessTokenProvider = { token })
            val collected = mutableListOf<ApiProbeResult>()

            suspend fun probe(title: String, method: String, parameters: Map<String, String> = emptyMap()): VkApiCallResult {
                val raw = client.callWithDiagnostics(method, parameters)
                val safeMessage = raw.errorMessage?.let { message ->
                    val withoutToken = if (token.isNullOrBlank()) message else message.replace(token, "[REDACTED]")
                    withoutToken.replace(Regex("(?i)(access_token|refresh_token|cookie)=?[^\\s&]+"), "credential=[REDACTED]")
                }
                val result = if (safeMessage == raw.errorMessage) raw else raw.copy(errorMessage = safeMessage)
                collected += ApiProbeResult(title, method, result)
                results = collected.toList()
                logText += buildString {
                    append(method).append(" | AUTH=").append(if (token.isNullOrBlank()) "none" else "VK_ID_OAUTH")
                    append(" | PARAM_KEYS=").append(parameters.keys.sorted().joinToString(",").ifBlank { "none" })
                    append(" | HTTP ").append(result.httpStatus?.toString() ?: "—")
                    append(" | ").append(result.elapsedMs).append(" ms | ").append(result.errorCategory ?: "OK")
                    result.vkErrorCode?.let { append(" | VK ").append(it) }
                    result.vkErrorSubcode?.let { subcode ->
                        append(" | VK_SUBCODE=").append(subcode)
                        when (subcode) {
                            1133 -> append(" (method permission denied)")
                            1134 -> append(" (application type restriction)")
                        }
                    }
                    result.errorMessage?.takeIf { it.isNotBlank() }?.let { append(" | ").append(it) }
                    append('\n')
                }
                return result
            }

            fun skipped(title: String, method: String, reason: String) {
                collected += ApiProbeResult(title, method, note = reason)
                results = collected.toList()
                logText += "$method | SKIPPED | $reason\n"
            }

            try {
                probe("Доступность VK API", "utils.getServerTime")
                if (token == null) {
                    listOf(
                        "users.get", "messages.getConversations", "messages.getHistory",
                        "friends.get", "groups.get", "newsfeed.get", "photos.getAlbums",
                        "messages.getLongPollServer"
                    ).forEach { method ->
                        skipped(method, method, if (refreshError != null) {
                            "VK ID не удалось обновить токен: $refreshError"
                        } else if (hasWebSessionCookies) {
                            "Веб-cookie VK найдены, но это не OAuth access_token. Подключите VK ID для нативных API-запросов."
                        } else {
                            "OAuth access_token и cookie веб-сессии не найдены. Подключите VK ID."
                        })
                    }
                } else {
                    probe("Мой профиль", "users.get", mapOf("fields" to "photo_200,online,verified,screen_name,status,counters"))

                    val conversations = probe(
                        "Список диалогов", "messages.getConversations",
                        mapOf("count" to "1", "filter" to "all", "extended" to "1")
                    )
                    val items = (conversations.response as? JSONObject)?.optJSONArray("items")
                    val peerId = items?.optJSONObject(0)?.optJSONObject("conversation")
                        ?.optJSONObject("peer")?.optLong("id")?.takeIf { it != 0L }
                    if (peerId != null) {
                        probe("История первого диалога", "messages.getHistory", mapOf("peer_id" to peerId.toString(), "count" to "1", "rev" to "0"))
                    } else {
                        skipped("История первого диалога", "messages.getHistory", "Нет доступного peer_id: проверьте список диалогов или наличие переписок.")
                    }

                    probe("Список друзей", "friends.get", mapOf("count" to "1", "fields" to "photo_100,online,screen_name"))
                    probe("Мои сообщества", "groups.get", mapOf("extended" to "1", "count" to "1", "fields" to "description,members_count,activity"))
                    probe("Лента новостей", "newsfeed.get", mapOf("filters" to "post,photo", "count" to "1"))
                    probe("Альбомы фотографий", "photos.getAlbums", mapOf("need_covers" to "1", "photo_sizes" to "1", "count" to "1"))
                    probe("Сервер сообщений Long Poll", "messages.getLongPollServer", mapOf("lp_version" to "3", "need_pts" to "1"))
                }

                // Read-only check for a previously saved Fast Messenger account.
                // Never re-run its password-based login flow and never print stored credentials.
                var legacyLookupError: String? = null
                val legacyAccount = try {
                    val accountsRepository = GlobalContext.get().get<AccountsRepository>()
                    val accounts = accountsRepository.getAccounts()
                    val currentUserId = UserConfig.currentUserId
                    when {
                        currentUserId > 0L -> accounts.firstOrNull { it.userId == currentUserId }
                        accounts.size == 1 -> accounts.single()
                        else -> null
                    }
                } catch (error: Exception) {
                    legacyLookupError = error.javaClass.simpleName
                    null
                }

                logText += "SAVED LEGACY ACCOUNT RECORD: ${if (legacyAccount == null) "not found/not selected" else "found (credentials hidden)"}\\n"
                if (legacyLookupError != null) {
                    logText += "LEGACY ACCOUNT LOOKUP ERROR: $legacyLookupError\\n"
                }

                val legacyToken = legacyAccount?.accessToken?.takeIf { it.isNotBlank() }
                if (legacyToken != null) {
                    val legacyClient = VkApiClient(accessTokenProvider = { legacyToken })

                    suspend fun legacyProbe(title: String, method: String, parameters: Map<String, String> = emptyMap()): VkApiCallResult {
                        val raw = legacyClient.callWithDiagnostics(method, parameters)
                        val safeMessage = raw.errorMessage?.let { message ->
                            message.replace(legacyToken, "[REDACTED]")
                                .replace(Regex("(?i)(access_token|refresh_token|cookie)=?[^\\s&]+"), "credential=[REDACTED]")
                        }
                        val safeResult = if (safeMessage == raw.errorMessage) raw else raw.copy(errorMessage = safeMessage)
                        collected += ApiProbeResult(title, method, safeResult)
                        results = collected.toList()
                        logText += buildString {
                            append(method).append(" | AUTH=STORED_LEGACY_ACCOUNT")
                            append(" | PARAM_KEYS=").append(parameters.keys.sorted().joinToString(",").ifBlank { "none" })
                            append(" | HTTP ").append(safeResult.httpStatus?.toString() ?: "—")
                            append(" | ").append(safeResult.elapsedMs).append(" ms | ").append(safeResult.errorCategory ?: "OK")
                            safeResult.vkErrorCode?.let { append(" | VK ").append(it) }
                            safeResult.vkErrorSubcode?.let { append(" | VK_SUBCODE=").append(it) }
                            safeResult.errorMessage?.takeIf { it.isNotBlank() }?.let { append(" | ").append(it) }
                            append('\\n')
                        }
                        return safeResult
                    }

                    val legacyProfile = legacyProbe("Проверка старой сохранённой сессии", "users.get")
                    if (legacyProfile.errorCategory == null) {
                        legacyProbe(
                            "Диалоги через старую сохранённую сессию",
                            "messages.getConversations",
                            mapOf("count" to "1", "filter" to "all", "extended" to "1")
                        )
                    } else {
                        logText += "LEGACY MESSAGES CHECK: skipped because the saved account token was rejected by users.get\\n"
                    }
                } else if (legacyAccount != null) {
                    logText += "LEGACY MESSAGES CHECK: skipped because the saved account has no access token\\n"
                } else {
                    logText += "LEGACY MESSAGES CHECK: no previously saved account was available\\n"
                }

                val passed = collected.count { it.passed }
                val executed = collected.count { it.result != null }
                val failed = collected.count { it.result != null && !it.passed }
                connected = collected.any { it.method == "utils.getServerTime" && it.passed }
                status = when {
                    token == null && hasWebSessionCookies -> "Веб-сессия VK найдена; OAuth для API не подключён"
                    token == null -> "VK доступен; авторизация не найдена"
                    failed == 0 && executed == collected.size -> "Все выполненные проверки пройдены"
                    passed > 0 -> "Есть успешные запросы и ошибки API"
                    else -> "Авторизованные запросы не прошли"
                }
                logText += "\nИТОГ: успешно $passed; ошибок $failed; выполнено $executed; пропущено ${collected.size - executed}\n"
                logText += "SECURITY: access_token, refresh_token, device_id, user_id, cookies, OAuth code, PKCE verifier/state and parameter values are never written.\n"
                logText += "SCOPE: existing read-only probes only; methods requiring unavailable IDs are marked SKIPPED. This is not an exhaustive test of every VK API method.\n"
            } catch (error: Exception) {
                logText += "\nDIAGNOSTICS ERROR: ${error.javaClass.simpleName}\n"
                status = "Диагностика прервана: ${error.javaClass.simpleName}"
            } finally {
                loading = false
            }
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Проверка VK API", color = ApiWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        Text("Авторизованные запросы и основные разделы", color = ApiMuted, fontSize = 12.sp)
        Surface(modifier = Modifier.fillMaxWidth(), color = ApiCard, shape = RoundedCornerShape(20.dp)) {
            Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = when (connected) { true -> Icons.Default.CloudDone; false -> Icons.Default.CloudOff; null -> Icons.Default.Refresh },
                        contentDescription = null,
                        tint = when (connected) { true -> ApiGreen; false -> ApiRed; null -> ApiPink }
                    )
                    Text(status, modifier = Modifier.padding(start = 10.dp), color = ApiWhite, fontWeight = FontWeight.SemiBold)
                }
                Text(
                    "Проверяются соединение, профиль, диалоги, история сообщений, друзья, сообщества, лента, фотоальбомы и Long Poll. Для авторизованной проверки нужен вход через VK ID.",
                    color = ApiMuted, fontSize = 12.sp, lineHeight = 18.sp
                )
                Button(onClick = { checkApi() }, enabled = !loading, colors = ButtonDefaults.buttonColors(containerColor = ApiPink)) {
                    if (loading) CircularProgressIndicator(color = ApiWhite, strokeWidth = 2.dp) else Icon(Icons.Default.Refresh, contentDescription = null)
                    Text(if (loading) " Проверяем…" else " Запустить полную проверку", modifier = Modifier.padding(start = 7.dp))
                }
            }
        }
        Surface(modifier = Modifier.fillMaxWidth(), color = ApiCard, shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Результаты запросов", color = ApiWhite, fontWeight = FontWeight.Bold)
                if (results.isEmpty()) Text("Результатов пока нет", color = ApiMuted, fontSize = 12.sp)
                results.forEach { item ->
                    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(item.title, modifier = Modifier.weight(1f), color = ApiWhite, fontWeight = FontWeight.Medium, fontSize = 13.sp)
                            Text(when { item.passed -> "OK"; item.result == null -> "SKIP"; else -> "ERROR" },
                                color = when { item.passed -> ApiGreen; item.result == null -> ApiMuted; else -> ApiRed },
                                fontSize = 10.sp, fontWeight = FontWeight.Bold)
                        }
                        val result = item.result
                        Text(
                            if (result == null) "${item.method} · пропущено"
                            else "${item.method} · HTTP ${result.httpStatus ?: "—"} · ${result.elapsedMs} мс · ${result.errorCategory ?: "OK"}" +
                                (result.vkErrorCode?.let { " · VK $it" } ?: "") +
                                (result.vkErrorSubcode?.let { " / подкод $it" } ?: ""),
                            color = if (item.passed) ApiGreen else ApiMuted, fontSize = 11.sp
                        )
                        (result?.errorMessage ?: item.note)?.takeIf { it.isNotBlank() }?.let {
                            Text(it, color = ApiMuted, fontSize = 11.sp)
                        }
                    }
                }
            }
        }
        Surface(modifier = Modifier.fillMaxWidth(), color = ApiCard, shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Лог диагностики", color = ApiWhite, fontWeight = FontWeight.Bold)
                Text("Лог можно скопировать и отправить для разбора. Секреты и токены не включаются.", color = ApiMuted, fontSize = 11.sp, lineHeight = 16.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { clipboard.setText(AnnotatedString(logText)); copied = true },
                        enabled = !loading && results.isNotEmpty(), colors = ButtonDefaults.buttonColors(containerColor = ApiPink)) {
                        Icon(Icons.Default.ContentCopy, contentDescription = null)
                        Text(if (copied) " Скопирован" else " Копировать", modifier = Modifier.padding(start = 7.dp))
                    }
                    OutlinedButton(
                        onClick = { exportLog.launch("YAGODKA_FULL_DIAGNOSTICS.txt") },
                        enabled = !loading && results.isNotEmpty()
                    ) {
                        Text("Экспорт TXT")
                    }
                }
            }
        }
        Surface(modifier = Modifier.fillMaxWidth(), color = ApiCard, shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Text("Параметры", color = ApiWhite, fontWeight = FontWeight.Bold)
                Text("VK ID Client ID: ${VkIdPkcePrototype.CLIENT_ID}", color = ApiMuted, fontSize = 12.sp)
                Text("OAuth scopes: ${sessionStore.getGrantedScopes() ?: "не возвращены"}", color = ApiMuted, fontSize = 12.sp)
                Text("API: v${VkApiConfig.API_VERSION}", color = ApiMuted, fontSize = 12.sp)
                Text("OAuth access_token сохранён: ${if (sessionStore.getAccessToken().isNullOrBlank()) "нет" else "да"}", color = ApiMuted, fontSize = 12.sp)
                Text("Cookie веб-сессии VK: ${if (hasWebSessionCookies) "найдены" else "не найдены"}", color = ApiMuted, fontSize = 12.sp)
                Text("Веб-сессия и OAuth access_token — разные механизмы. Cookie не извлекаются и не используются как API-токен.", color = ApiMuted, fontSize = 11.sp, lineHeight = 16.sp)
            }
        }
        Spacer(Modifier.height(2.dp))
    }
}
