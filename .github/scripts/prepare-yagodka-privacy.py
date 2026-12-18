#!/usr/bin/env python3
"""Install a device-authenticated local app lock and privacy controls."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    target = root / relative
    source = target.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:120]!r}")
    target.write_text(source.replace(old, new, 1), encoding="utf-8")

gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
dependency = '    implementation("androidx.biometric:biometric:1.1.0")'
if dependency not in g:
    marker = "dependencies {"
    if g.count(marker) != 1:
        raise RuntimeError("app/build.gradle.kts: dependencies block anchor not found uniquely")
    gradle.write_text(g.replace(marker, marker + "\n" + dependency, 1), encoding="utf-8")

gate = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaPrivacyGate.kt"
gate.parent.mkdir(parents=True, exist_ok=True)
gate.write_text(r'''package dev.meloda.fast.presentation

import android.os.Build
import android.content.Context
import android.content.ContextWrapper
import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import dev.meloda.fast.yagodka.privacy.YagodkaPrivacyCenter

private tailrec fun Context.findFragmentActivity(): FragmentActivity? = when (this) {
    is FragmentActivity -> this
    is ContextWrapper -> baseContext.findFragmentActivity()
    else -> null
}

@Composable
fun YagodkaPrivacyGate(content: @Composable () -> Unit) {
    val context = LocalContext.current
    val activity = context.findFragmentActivity()
    val privacy = remember { YagodkaPrivacyCenter(context) }
    val lifecycleOwner = LocalLifecycleOwner.current
    var locked by remember { mutableStateOf(privacy.localLockEnabled) }
    var message by remember { mutableStateOf("Подтверди личность, чтобы открыть приложение.") }

    DisposableEffect(lifecycleOwner, privacy) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_STOP && privacy.localLockEnabled) {
                locked = true
                message = "Приложение заблокировано после ухода в фон."
            }
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }

    if (!privacy.localLockEnabled || !locked) {
        content()
    } else {
        Box(
            modifier = Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background),
            contentAlignment = Alignment.Center
        ) {
            Column(
                modifier = Modifier.padding(28.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(14.dp)
            ) {
                Text("YAGODKA", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelLarge)
                Text("Приложение заблокировано", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text(message, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Button(onClick = {
                    if (activity == null) {
                        message = "Не удалось открыть системную проверку на этом экране."
                    } else {
                        val authenticators = if (Build.VERSION.SDK_INT >= 30) {
                            BiometricManager.Authenticators.BIOMETRIC_STRONG or
                                BiometricManager.Authenticators.DEVICE_CREDENTIAL
                        } else {
                            BiometricManager.Authenticators.BIOMETRIC_STRONG
                        }
                        if (BiometricManager.from(context).canAuthenticate(authenticators) != BiometricManager.BIOMETRIC_SUCCESS) {
                            message = "Настрой биометрию или блокировку устройства в Android, затем повтори."
                        } else {
                            val prompt = BiometricPrompt(
                                activity,
                                ContextCompat.getMainExecutor(context),
                                object : BiometricPrompt.AuthenticationCallback() {
                                    override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) {
                                        locked = false
                                        message = "Доступ подтверждён."
                                    }
                                    override fun onAuthenticationError(errorCode: Int, errString: CharSequence) {
                                        message = "Проверка не завершена: " + errString
                                    }
                                    override fun onAuthenticationFailed() {
                                        message = "Личность не подтверждена. Попробуй ещё раз."
                                    }
                                }
                            )
                            val info = BiometricPrompt.PromptInfo.Builder()
                                .setTitle("Разблокировать Ягодку")
                                .setSubtitle("Используй биометрию или защиту устройства")
                                .setAllowedAuthenticators(authenticators)
                                .build()
                            prompt.authenticate(info)
                        }
                    }
                }) { Text("Разблокировать") }
            }
        }
    }
}
''', encoding="utf-8")

main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt"
patch(main,
'''                Box(modifier = Modifier.fillMaxSize()) {
                    RootScreen(
                        toggleLongPollService = { enable, inBackground ->
                            toggleLongPollService(
                                enable = enable,
                                inBackground = inBackground
                                    ?: AppSettings.Experimental.longPollInBackground
                            )
                        },
                        toggleOnlineService = ::toggleOnlineService
                    )
                    if (showYagodkaSplash) {
                        YagodkaSplash()
                    }
                }
''',
'''                Box(modifier = Modifier.fillMaxSize()) {
                    YagodkaPrivacyGate {
                        RootScreen(
                            toggleLongPollService = { enable, inBackground ->
                                toggleLongPollService(
                                    enable = enable,
                                    inBackground = inBackground
                                        ?: AppSettings.Experimental.longPollInBackground
                                )
                            },
                            toggleOnlineService = ::toggleOnlineService
                        )
                    }
                    if (showYagodkaSplash) {
                        YagodkaSplash()
                    }
                }
''')


screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
patch(screen, '''import androidx.compose.material3.Surface
''', '''import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
''')
patch(screen, '''    var cacheBytes by remember { mutableStateOf(privacyCenter.cacheSizeBytes(context)) }
''', '''    var cacheBytes by remember { mutableStateOf(privacyCenter.cacheSizeBytes(context)) }
    var localLockEnabled by remember { mutableStateOf(privacyCenter.localLockEnabled) }
''')
patch(screen, '''                }) { Text("Очистить кэш") }
''', '''                }) { Text("Очистить кэш") }
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text("Локальная блокировка", fontWeight = FontWeight.SemiBold)
                        Text("При уходе приложения в фон потребуется системная биометрия или защита устройства.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Switch(
                        checked = localLockEnabled,
                        onCheckedChange = { enabled ->
                            privacyCenter.localLockEnabled = enabled
                            localLockEnabled = enabled
                            status = if (enabled) "Локальная блокировка включена." else "Локальная блокировка отключена."
                        }
                    )
                }
''')
patch(screen, '''import androidx.compose.runtime.mutableStateOf
''', '''import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.mutableIntStateOf
''')
patch(screen, '''    var localLockEnabled by remember { mutableStateOf(privacyCenter.localLockEnabled) }
''', '''    var localLockEnabled by remember { mutableStateOf(privacyCenter.localLockEnabled) }
    var notificationPreviewMode by remember { mutableIntStateOf(privacyCenter.notificationPreviewMode) }
''')
patch(screen, '''                    Switch(
                        checked = localLockEnabled,
                        onCheckedChange = { enabled ->
                            privacyCenter.localLockEnabled = enabled
                            localLockEnabled = enabled
                            status = if (enabled) "Локальная блокировка включена." else "Локальная блокировка отключена."
                        }
                    )
                }
''', '''                    Switch(
                        checked = localLockEnabled,
                        onCheckedChange = { enabled ->
                            privacyCenter.localLockEnabled = enabled
                            localLockEnabled = enabled
                            status = if (enabled) "Локальная блокировка включена." else "Локальная блокировка отключена."
                        }
                    )
                }
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("Предпросмотр уведомлений", fontWeight = FontWeight.SemiBold)
                    Text("Применяется к локальным уведомлениям приложения.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        OutlinedButton(onClick = {
                            privacyCenter.notificationPreviewMode = YagodkaPrivacyCenter.PREVIEW_FULL
                            notificationPreviewMode = YagodkaPrivacyCenter.PREVIEW_FULL
                            status = "В уведомлениях показывается полный текст."
                        }) { Text(if (notificationPreviewMode == 0) "✓ Полный" else "Полный") }
                        OutlinedButton(onClick = {
                            privacyCenter.notificationPreviewMode = YagodkaPrivacyCenter.PREVIEW_SENDER_ONLY
                            notificationPreviewMode = YagodkaPrivacyCenter.PREVIEW_SENDER_ONLY
                            status = "В уведомлениях остаётся только отправитель."
                        }) { Text(if (notificationPreviewMode == 1) "✓ Отправитель" else "Отправитель") }
                        OutlinedButton(onClick = {
                            privacyCenter.notificationPreviewMode = YagodkaPrivacyCenter.PREVIEW_HIDDEN
                            notificationPreviewMode = YagodkaPrivacyCenter.PREVIEW_HIDDEN
                            status = "Содержимое уведомлений скрыто."
                        }) { Text(if (notificationPreviewMode == 2) "✓ Скрыть" else "Скрыть") }
                    }
                }
''')

notifications = "app/src/main/kotlin/dev/meloda/fast/util/NotificationsUtils.kt"
patch(notifications,
'''import dev.meloda.fast.common.AppConstants
''',
'''import dev.meloda.fast.common.AppConstants
import dev.meloda.fast.yagodka.privacy.YagodkaPrivacyCenter
''')
patch(notifications,
'''        val builder = NotificationCompat.Builder(context, channelId)
            .setSmallIcon(R.drawable.ic_fast_logo)
            .setContentTitle(title)
''',
'''        val previewMode = YagodkaPrivacyCenter(context).notificationPreviewMode
        val safeTitle = if (previewMode == YagodkaPrivacyCenter.PREVIEW_HIDDEN) "Новое уведомление" else title
        val safeContent = if (previewMode == YagodkaPrivacyCenter.PREVIEW_FULL) contentText else null
        val safeBigText = if (previewMode == YagodkaPrivacyCenter.PREVIEW_FULL) bigText else null

        val builder = NotificationCompat.Builder(context, channelId)
            .setSmallIcon(R.drawable.ic_fast_logo)
            .setContentTitle(safeTitle)
''')
patch(notifications, '''        if (contentText != null) {
            builder.setContentText(contentText)
        }
''', '''        if (safeContent != null) {
            builder.setContentText(safeContent)
        }
''')
patch(notifications, '''        if (bigText != null) {
            builder.setStyle(NotificationCompat.BigTextStyle().bigText(bigText))
        }
''', '''        if (safeBigText != null) {
            builder.setStyle(NotificationCompat.BigTextStyle().bigText(safeBigText))
        }
''')
print("Yagodka biometric app lock and privacy controls installed.")
