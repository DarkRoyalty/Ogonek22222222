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
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.vknofeelings.app.data.vk.VkIdAuthManager
import com.vknofeelings.app.data.vk.VkIdPkce
import com.vknofeelings.app.data.vk.VkIdTokenExchangeClient
import dev.meloda.fast.data.PendingVkIdAuthorization
import dev.meloda.fast.data.SessionVault
import org.koin.compose.koinInject

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun VkIdLoginScreen(
    callbackUri: Uri?,
    onCallbackHandled: () -> Unit,
    onBack: () -> Unit,
    onUseWebLogin: () -> Unit,
    onAuthStateChanged: () -> Unit
) {
    val context = LocalContext.current
    val sessionVault = koinInject<SessionVault>()
    val authManager = remember(sessionVault) { VkIdAuthManager(sessionVault) }
    var status by remember { mutableStateOf("Официальный вход VK ID с OAuth 2.1 и PKCE.") }
    var busy by remember { mutableStateOf(false) }
    var signedInUserId by remember { mutableStateOf<Long?>(null) }

    LaunchedEffect(Unit) {
        val migratedUserId = com.vknofeelings.app.data.vk.VkIdLegacySessionMigrator(context, sessionVault).migrateIfPresent()
        if (migratedUserId != null) {
            signedInUserId = migratedUserId
            status = "Существующая OAuth-сессия из сборки 1090 перенесена в новое защищённое хранилище."
        }
    }

    LaunchedEffect(callbackUri) {
        val uri = callbackUri ?: return@LaunchedEffect
        busy = true
        status = "Проверяем ответ VK ID…"
        val pending = sessionVault.readPendingVkIdAuthorization()
        if (pending == null) {
            status = "Не найдена ожидающая попытка входа. Начните авторизацию заново."
            busy = false
            onCallbackHandled()
            return@LaunchedEffect
        }
        when (val parsed = VkIdPkce.parseCallback(uri.toString(), pending.state)) {
            is VkIdPkce.CallbackResult.Failure -> {
                status = "Авторизация не завершена: ${parsed.reason}"
                sessionVault.clearPendingVkIdAuthorization()
            }
            is VkIdPkce.CallbackResult.Success -> {
                status = "Обмениваем код авторизации…"
                VkIdTokenExchangeClient().exchange(parsed.value, pending.codeVerifier)
                    .onSuccess { tokens ->
                        authManager.saveSession(tokens.userId, tokens.accessToken, tokens.refreshToken, parsed.value.deviceId, tokens.expiresIn, tokens.scope)
                        signedInUserId = tokens.userId
                        status = "Вход VK ID завершён. Защищённая OAuth-сессия сохранена."
                        onAuthStateChanged()
                    }
                    .onFailure { error ->
                        status = "Не удалось завершить вход VK ID: ${error.message ?: "ошибка обмена"}"
                    }
                sessionVault.clearPendingVkIdAuthorization()
            }
        }
        busy = false
        onCallbackHandled()
    }

    Scaffold(topBar = { TopAppBar(title = { Text("Вход в VK ID") }) }) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Text("Авторизация через VK ID", style = MaterialTheme.typography.headlineSmall)
            Text(status, style = MaterialTheme.typography.bodyMedium)
            if (signedInUserId != null) {
                Text("Аккаунт VK ID: $signedInUserId")
                Button(onClick = {
                    authManager.clearSession(signedInUserId!!)
                    signedInUserId = null
                    status = "OAuth-сессия VK ID удалена с этого устройства."
                    onAuthStateChanged()
                }, enabled = !busy, modifier = Modifier.fillMaxWidth()) { Text("Выйти из VK ID") }
            } else {
                Button(onClick = {
                    val attempt = VkIdPkce.createAttempt()
                    sessionVault.writePendingVkIdAuthorization(attempt.credentials)
                    status = "Открываем официальную страницу VK ID…"
                    runCatching {
                        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(attempt.authorizationUrl)))
                    }.onFailure {
                        sessionVault.clearPendingVkIdAuthorization()
                        status = "Не удалось открыть VK ID: ${it.message ?: "ошибка запуска"}"
                    }
                }, enabled = !busy, modifier = Modifier.fillMaxWidth()) { Text("Продолжить через VK ID") }
            }
            OutlinedButton(onClick = onUseWebLogin, enabled = !busy, modifier = Modifier.fillMaxWidth()) {
                Text("Обычный вход VK через сайт")
            }
            OutlinedButton(onClick = onBack, enabled = !busy, modifier = Modifier.fillMaxWidth()) { Text("Назад") }
            Text(
                "Успешный вход VK ID подтверждает OAuth-сессию, но сам по себе не предоставляет доступ к сообщениям или другим закрытым методам VK API.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}
