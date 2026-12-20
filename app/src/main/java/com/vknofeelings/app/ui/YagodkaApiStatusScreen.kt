package com.vknofeelings.app.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CloudDone
import androidx.compose.material.icons.filled.CloudOff
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.VkApiCallResult
import com.vknofeelings.app.data.VkApiClient
import com.vknofeelings.app.data.VkApiConfig
import kotlinx.coroutines.launch
import org.json.JSONArray
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val ApiPink = Color(0xFFE84AAE)
private val ApiWhite = Color(0xFFFFF4FB)
private val ApiMuted = Color(0xFFB49AAF)
private val ApiCard = Color(0xFF1B101D)

private data class ApiProbe(
    val title: String,
    val method: String,
    val parameters: Map<String, String> = emptyMap()
)

private data class ApiProbeResult(
    val probe: ApiProbe,
    val result: VkApiCallResult
)

@Composable
fun YagodkaApiStatusScreen() {
    val scope = rememberCoroutineScope()
    val clipboard = LocalClipboardManager.current
    var loading by remember { mutableStateOf(false) }
    var connected by remember { mutableStateOf<Boolean?>(null) }
    var status by remember { mutableStateOf("Проверка ещё не запускалась") }
    var results by remember { mutableStateOf<List<ApiProbeResult>>(emptyList()) }
    var logText by remember { mutableStateOf("Лог ещё не сформирован. Нажмите «Запустить проверку».") }
    var copied by remember { mutableStateOf(false) }

    val probes = remember {
        listOf(
            ApiProbe("Время сервера", "utils.getServerTime"),
            ApiProbe("Публичный профиль", "users.get", mapOf("user_ids" to "1", "fields" to "screen_name")),
            ApiProbe("Список стран", "database.getCountries", mapOf("count" to "1"))
        )
    }

    fun checkApi() {
        if (loading) return
        loading = true
        connected = null
        copied = false
        status = "Проверяем публичные методы VK…"
        results = emptyList()
        logText = "YAGODKA NEXT — VK API DIAGNOSTICS\nНачало: ${SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(Date())}\nAPI: v${VkApiConfig.API_VERSION}\nРежим: без access_token\n\n"

        scope.launch {
            val client = VkApiClient()
            val collected = mutableListOf<ApiProbeResult>()
            for (probe in probes) {
                val result = client.callWithDiagnostics(probe.method, probe.parameters)
                collected += ApiProbeResult(probe, result)
                results = collected.toList()
                val line = buildString {
                    append(probe.method)
                    append(" | HTTP ")
                    append(result.httpStatus?.toString() ?: "—")
                    append(" | ")
                    append(result.elapsedMs)
                    append(" ms | ")
                    append(result.errorCategory ?: "OK")
                    if (result.vkErrorCode != null) append(" | VK ${result.vkErrorCode}")
                    if (!result.errorMessage.isNullOrBlank()) append(" | ${result.errorMessage}")
                }
                logText += line + "\n"
            }

            val successCount = collected.count { it.result.errorCategory == null }
            connected = successCount > 0
            status = when {
                successCount == collected.size -> "Все проверки пройдены"
                successCount > 0 -> "VK доступен, часть методов ограничена"
                else -> "Проверки не пройдены"
            }
            logText += "\nИТОГ: успешно ${successCount} из ${collected.size}\n"
            logText += "Примечание: результат не означает вход в аккаунт. Секреты и токены в лог не записываются.\n"
            loading = false
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Проверка VK API", color = ApiWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        Text("Несколько публичных методов · без авторизации", color = ApiMuted, fontSize = 12.sp)

        Surface(
            modifier = Modifier.fillMaxWidth(),
            color = ApiCard,
            shape = RoundedCornerShape(20.dp)
        ) {
            Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = when (connected) {
                            true -> Icons.Default.CloudDone
                            false -> Icons.Default.CloudOff
                            null -> Icons.Default.Refresh
                        },
                        contentDescription = null,
                        tint = when (connected) {
                            true -> Color(0xFF65D6A3)
                            false -> Color(0xFFFF7B91)
                            null -> ApiPink
                        }
                    )
                    Text(status, modifier = Modifier.padding(start = 10.dp), color = ApiWhite, fontWeight = FontWeight.SemiBold)
                }
                Text(
                    "Проверяются utils.getServerTime, users.get и database.getCountries. Отдельный отказ метода не обязательно означает отсутствие соединения с VK.",
                    color = ApiMuted,
                    fontSize = 12.sp,
                    lineHeight = 18.sp
                )
                Button(
                    onClick = { checkApi() },
                    enabled = !loading,
                    colors = ButtonDefaults.buttonColors(containerColor = ApiPink)
                ) {
                    if (loading) CircularProgressIndicator(color = ApiWhite, strokeWidth = 2.dp)
                    else Icon(Icons.Default.Refresh, contentDescription = null)
                    Text(if (loading) " Проверяем…" else " Запустить проверку", modifier = Modifier.padding(start = 7.dp))
                }
            }
        }

        Surface(
            modifier = Modifier.fillMaxWidth(),
            color = ApiCard,
            shape = RoundedCornerShape(18.dp)
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Результаты методов", color = ApiWhite, fontWeight = FontWeight.Bold)
                if (results.isEmpty()) {
                    Text("Результатов пока нет", color = ApiMuted, fontSize = 12.sp)
                } else {
                    results.forEach { item ->
                        Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                            Text(item.probe.title, color = ApiWhite, fontWeight = FontWeight.Medium, fontSize = 13.sp)
                            Text(
                                "${item.probe.method} · HTTP ${item.result.httpStatus ?: "—"} · ${item.result.elapsedMs} мс · ${item.result.errorCategory ?: "OK"}",
                                color = if (item.result.errorCategory == null) Color(0xFF65D6A3) else Color(0xFFFFA0AC),
                                fontSize = 11.sp
                            )
                            if (!item.result.errorMessage.isNullOrBlank()) {
                                Text(item.result.errorMessage!!, color = ApiMuted, fontSize = 11.sp)
                            }
                        }
                    }
                }
            }
        }

        Surface(
            modifier = Modifier.fillMaxWidth(),
            color = ApiCard,
            shape = RoundedCornerShape(18.dp)
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Лог диагностики", color = ApiWhite, fontWeight = FontWeight.Bold)
                Text(
                    "Лог не содержит access_token или cookies. Скопируйте его и отправьте в чат для разбора.",
                    color = ApiMuted,
                    fontSize = 11.sp,
                    lineHeight = 16.sp
                )
                Button(
                    onClick = {
                        clipboard.setText(AnnotatedString(logText))
                        copied = true
                    },
                    enabled = !loading && results.isNotEmpty(),
                    colors = ButtonDefaults.buttonColors(containerColor = ApiPink)
                ) {
                    Icon(Icons.Default.ContentCopy, contentDescription = null)
                    Text(if (copied) " Лог скопирован" else " Скопировать лог", modifier = Modifier.padding(start = 7.dp))
                }
            }
        }

        Surface(
            modifier = Modifier.fillMaxWidth(),
            color = ApiCard,
            shape = RoundedCornerShape(18.dp)
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Text("Параметры", color = ApiWhite, fontWeight = FontWeight.Bold)
                Text("App ID: ${VkApiConfig.APP_ID}", color = ApiMuted, fontSize = 12.sp)
                Text("API: v${VkApiConfig.API_VERSION}", color = ApiMuted, fontSize = 12.sp)
                Text("Режим: анонимные запросы", color = ApiMuted, fontSize = 12.sp)
                Text(
                    "Успешный ответ подтверждает доступность конкретного публичного метода, но не авторизацию в аккаунте.",
                    color = ApiMuted,
                    fontSize = 11.sp,
                    lineHeight = 16.sp
                )
            }
        }
        Spacer(Modifier.height(2.dp))
    }
}
