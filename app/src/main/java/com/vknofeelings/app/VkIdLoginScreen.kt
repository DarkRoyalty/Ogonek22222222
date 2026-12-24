package com.vknofeelings.app

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.vknofeelings.app.data.vk.VkIdPkcePrototype
import com.vknofeelings.app.data.vk.VkIdTokenExchangeClient
import com.vknofeelings.app.data.VkApiClient
import com.vknofeelings.app.data.vk.VkSessionStore
import com.vknofeelings.app.data.vk.VkAuthManager
import dev.meloda.fast.data.UserConfig
import org.json.JSONArray

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun VkIdLoginScreen(
    callbackUri: Uri?,
    onCallbackHandled: () -> Unit,
    onBack: () -> Unit,
    onUseWebLogin: () -> Unit,
    onAuthStateChanged: () -> Unit = {}
) {
    val context = LocalContext.current
    val sessionStore = remember(context) { VkSessionStore(context) }
    val authManager = remember(context) { VkAuthManager(context) }
    var status by remember { mutableStateOf("Вход через VK ID с проверкой PKCE.") }
    var busy by remember { mutableStateOf(false) }
    var signedIn by remember { mutableStateOf(sessionStore.getAccessToken() != null) }

    LaunchedEffect(callbackUri) {
        val uri = callbackUri ?: return@LaunchedEffect
        busy = true
        status = "Проверяем ответ VK ID…"
        val expectedState = sessionStore.getPendingState()
        val verifier = sessionStore.getPendingVerifier()
        if (expectedState.isNullOrBlank() || verifier.isNullOrBlank()) {
            status = "Не найдена ожидающая попытка входа. Начните авторизацию заново."
            busy = false
            onCallbackHandled()
            return@LaunchedEffect
        }

        when (val parsed = VkIdPkcePrototype.parseCallback(uri.toString(), expectedState)) {
            is VkIdPkcePrototype.CallbackResult.Failure -> {
                status = "Авторизация не завершена: ${parsed.reason}"
                sessionStore.clearPendingAttempt()
                busy = false
            }
            is VkIdPkcePrototype.CallbackResult.Success -> {
                status = "Получен код. Проверяем обмен токена…"
                val result = VkIdTokenExchangeClient().exchange(parsed.callback, verifier)
                result.onSuccess { tokens ->
                    status = "Проверяем доступ VK API…"
                    val apiCheck = VkApiClient(
                        accessTokenProvider = { tokens.accessToken }
                    ).callWithDiagnostics("users.get")
                    val apiUserId = (apiCheck.response as? JSONArray)
                        ?.optJSONObject(0)
                        ?.optLong("id")
                        ?.takeIf { it > 0L }
                    val userId = apiUserId ?: tokens.userId.toLongOrNull()?.takeIf { it > 0L }

                    if (apiCheck.errorCategory == null && userId != null) {
                        sessionStore.saveOAuthSession(
                            accessToken = tokens.accessToken,
                            refreshToken = tokens.refreshToken,
                            deviceId = parsed.callback.deviceId,
                            userId = userId.toString(),
                            expiresInSeconds = tokens.expiresIn,
                            grantedScopes = tokens.scope
                        )
                        UserConfig.accessToken = tokens.accessToken
                        UserConfig.userId = userId
                        UserConfig.currentUserId = userId
                        signedIn = true
                        status = "VK ID и VK API подтверждены. Нативная API-сессия сохранена."
                        onAuthStateChanged()
                    } else {
                        sessionStore.clearPendingAttempt()
                        val reason = apiCheck.errorMessage ?: "VK API не вернул идентификатор пользователя."
                        status = "VK ID завершил вход, но VK API не подтвердил токен: $reason"
                    }
                }.onFailure {
                    sessionStore.clearPendingAttempt()
                    status = "VK ID не принял обмен кода. ${it.message ?: "Проверьте настройки приложения."}"
                }
                busy = false
            }
        }
        onCallbackHandled()
    }

    Scaffold(
        topBar = { TopAppBar(title = { Text("Вход в VK ID") }) }
    ) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Text("Авторизация через VK ID", style = MaterialTheme.typography.headlineSmall)
            Text(status, style = MaterialTheme.typography.bodyMedium)
            if (signedIn) {
                Text("Токен сохранён в Android Keystore.")
                Button(onClick = {
                    authManager.clearSession()
                    UserConfig.clear()
                    signedIn = false
                    status = "Сессия на этом устройстве очищена."
                    onAuthStateChanged()
                }, enabled = !busy, modifier = Modifier.fillMaxWidth()) {
                    Text("Выйти из VK ID")
                }
            } else {
                Button(
                    onClick = {
                        val attempt = VkIdPkcePrototype.createAttempt()
                        sessionStore.savePendingAttempt(attempt.codeVerifier, attempt.state)
                        status = "Открываем официальную страницу VK ID…"
                        runCatching {
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(attempt.authorizationUrl)))
                        }.onFailure {
                            sessionStore.clearPendingAttempt()
                            status = "Не удалось открыть VK ID: ${it.message ?: "ошибка запуска"}"
                        }
                    },
                    enabled = !busy,
                    modifier = Modifier.fillMaxWidth()
                ) { Text("Продолжить через VK ID") }
            }
            OutlinedButton(
                onClick = onUseWebLogin,
                enabled = !busy,
                modifier = Modifier.fillMaxWidth()
            ) { Text("Открыть обычный вход VK") }
            OutlinedButton(onClick = onBack, enabled = !busy, modifier = Modifier.fillMaxWidth()) {
                Text("Назад")
            }
            Text(
                "Это экспериментальная интеграция. Успешный вход VK ID ещё не гарантирует доступ к сообщениям и другим методам VK API.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}
