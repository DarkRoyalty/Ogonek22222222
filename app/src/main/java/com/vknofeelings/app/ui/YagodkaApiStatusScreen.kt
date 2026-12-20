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
import org.json.JSONArray
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.VkApiClient
import com.vknofeelings.app.data.VkApiConfig
import kotlinx.coroutines.launch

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
    var details by remember { mutableStateOf("Проверим доступность VK API анонимным запросом к users.get. Данные аккаунта и закрытые методы не затрагиваются.") }

    fun checkApi() {
        if (loading) return
        loading = true
        connected = null
        status = "Подключаемся к VK API…"
        details = "Отправляем тестовый запрос users.get."
        scope.launch {
            try {
                val response = VkApiClient().call(
                    method = "users.get",
                    parameters = mapOf("user_ids" to "1", "fields" to "screen_name")
                )
                val users = response as? JSONArray
                connected = users != null && users.length() > 0
                status = if (connected == true) "VK API отвечает" else "Ответ получен, формат неожиданный"
                details = if (connected == true) {
                    "Анонимный запрос users.get выполнен успешно. Получен публичный ответ VK API. Пользовательская авторизация не выполнялась."
                } else {
                    "VK вернул успешный HTTP-ответ, но структура результата отличается от ожидаемой: ${response.toString().take(400)}"
                }
            } catch (error: Exception) {
                connected = false
                status = "Не удалось выполнить запрос"
                details = error.message?.take(500) ?: "Неизвестная ошибка сети"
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
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Text("Параметры", color = ApiWhite, fontWeight = FontWeight.Bold)
                Text("App ID: ${VkApiConfig.APP_ID}", color = ApiMuted, fontSize = 12.sp)
                Text("API: v${VkApiConfig.API_VERSION}", color = ApiMuted, fontSize = 12.sp)
                Text("Метод: users.get · без access_token", color = ApiMuted, fontSize = 12.sp)
                Text("Важно: успешный ответ подтверждает доступность публичного API, но не авторизацию в аккаунте.", color = ApiMuted, fontSize = 11.sp, lineHeight = 16.sp)
            }
        }
        Spacer(Modifier.height(2.dp))
    }
}
