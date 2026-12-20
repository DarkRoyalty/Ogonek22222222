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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.VkApiClient
import com.vknofeelings.app.data.VkApiConfig
import kotlinx.coroutines.launch
import org.json.JSONArray

private val ApiPink = Color(0xFFE84AAE)
private val ApiWhite = Color(0xFFFFF4FB)
private val ApiMuted = Color(0xFFB49AAF)
private val ApiCard = Color(0xFF1B101D)

@Composable
fun YagodkaApiStatusScreen() {
    val scope = rememberCoroutineScope()
    var loading by remember { mutableStateOf(false) }
    var connected by remember { mutableStateOf<Boolean?>(null) }
    var status by remember { mutableStateOf("Проверка ещё не запускалась") }
    var details by remember {
        mutableStateOf("Проверим доступность VK API анонимным запросом users.get. Авторизация аккаунта не выполняется.")
    }
    var httpStatus by remember { mutableStateOf("—") }
    var duration by remember { mutableStateOf("—") }
    var errorType by remember { mutableStateOf("—") }

    fun checkApi() {
        if (loading) return
        loading = true
        connected = null
        status = "Подключаемся к VK API…"
        details = "Отправляем тестовый запрос users.get."
        httpStatus = "Ожидание ответа"
        duration = "Измеряем…"
        errorType = "—"

        scope.launch {
            try {
                val result = VkApiClient().callWithDiagnostics(
                    method = "users.get",
                    parameters = mapOf("user_ids" to "1", "fields" to "screen_name")
                )
                httpStatus = result.httpStatus?.toString() ?: "Не получен"
                duration = "${result.elapsedMs} мс"
                errorType = result.errorCategory ?: "Нет"

                if (result.errorCategory == null) {
                    val users = result.response as? JSONArray
                    connected = users != null && users.length() > 0
                    status = if (connected == true) "VK API отвечает" else "Ответ получен, формат неожиданный"
                    details = if (connected == true) {
                        "Публичный метод users.get вернул данные. Это подтверждает ответ VK API, но не вход в аккаунт."
                    } else {
                        "HTTP-запрос успешен, но структура ответа отличается от ожидаемой: ${result.response.toString().take(300)}"
                    }
                } else {
                    connected = false
                    status = when (result.errorCategory) {
                        "network" -> "Ошибка сетевого соединения"
                        "http" -> "Ошибка HTTP"
                        "parse" -> "Ошибка разбора ответа"
                        "vk_api" -> "VK API вернул ошибку"
                        else -> "Проверка не пройдена"
                    }
                    details = buildString {
                        append(result.errorMessage ?: "Причина не указана")
                        if (result.vkErrorCode != null) append("\nКод VK: ${result.vkErrorCode}")
                    }
                }
            } catch (error: Exception) {
                connected = false
                status = "Не удалось запустить проверку"
                details = error.message?.take(400) ?: error.javaClass.simpleName
                errorType = "Ошибка приложения"
            } finally {
                loading = false
            }
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Проверка VK API", color = ApiWhite, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        Text("Сетевое подключение · публичные методы", color = ApiMuted, fontSize = 12.sp)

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
                Text(details, color = ApiMuted, fontSize = 12.sp, lineHeight = 18.sp)
                Button(
                    onClick = { checkApi() },
                    enabled = !loading,
                    colors = ButtonDefaults.buttonColors(containerColor = ApiPink)
                ) {
                    if (loading) CircularProgressIndicator(color = ApiWhite, strokeWidth = 2.dp)
                    else Icon(Icons.Default.Refresh, contentDescription = null)
                    Text(if (loading) " Проверяем…" else " Повторить проверку", modifier = Modifier.padding(start = 7.dp))
                }
            }
        }

        Surface(
            modifier = Modifier.fillMaxWidth(),
            color = ApiCard,
            shape = RoundedCornerShape(18.dp)
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Диагностика", color = ApiWhite, fontWeight = FontWeight.Bold)
                DiagnosticRow("HTTP-статус", httpStatus)
                DiagnosticRow("Время ответа", duration)
                DiagnosticRow("Тип ошибки", errorType)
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
                Text("Метод: users.get · без access_token", color = ApiMuted, fontSize = 12.sp)
                Text(
                    "Успешный ответ подтверждает доступность публичного API, но не авторизацию в аккаунте.",
                    color = ApiMuted,
                    fontSize = 11.sp,
                    lineHeight = 16.sp
                )
            }
        }
        Spacer(Modifier.height(2.dp))
    }
}

@Composable
private fun DiagnosticRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, color = ApiMuted, fontSize = 12.sp)
        Text(value, color = ApiWhite, fontSize = 12.sp, fontWeight = FontWeight.Medium)
    }
}
