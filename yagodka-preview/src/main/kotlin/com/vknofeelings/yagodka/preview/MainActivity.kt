package com.vknofeelings.yagodka.preview

import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import dev.yagodka.ui.YagodkaBackdrop
import dev.yagodka.ui.YagodkaColors
import dev.yagodka.ui.YagodkaSettingsActivity
import dev.yagodka.ui.YagodkaTheme
import com.vknofeelings.yagodka.voice.VoiceStudioActivity

/**
 * Independent YAGODKA launcher and explicit entry point for its floating panel.
 * It does not patch, repackage, inspect, or share private data with official VK.
 */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(14, 8, 16)
        window.navigationBarColor = android.graphics.Color.rgb(14, 8, 16)

        setContent {
            YagodkaTheme {
                PreviewHome(
                    onOpenSettings = {
                        startActivity(YagodkaSettingsActivity.createIntent(this))
                    },
                    onOpenVoiceStudio = {
                        startActivity(VoiceStudioActivity.createIntent(this))
                    },
                    onEnableFloatingPanel = ::enableFloatingPanel,
                )
            }
        }
    }

    private fun enableFloatingPanel() {
        if (!Settings.canDrawOverlays(this)) {
            startActivity(
                Intent(
                    Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                    Uri.parse("package:$packageName"),
                ),
            )
            return
        }

        val serviceIntent = Intent(this, YagodkaOverlayService::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            startForegroundService(serviceIntent)
        } else {
            startService(serviceIntent)
        }
    }
}

@androidx.compose.runtime.Composable
private fun PreviewHome(
    onOpenSettings: () -> Unit,
    onOpenVoiceStudio: () -> Unit,
    onEnableFloatingPanel: () -> Unit,
) {
    YagodkaBackdrop {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 24.dp, vertical = 32.dp),
            verticalArrangement = Arrangement.Center,
        ) {
            Text(
                text = "YAGODKA",
                style = MaterialTheme.typography.headlineLarge,
                color = YagodkaColors.TextPrimary,
            )
            Text(
                text = "NEXT · PREVIEW BUILD",
                style = MaterialTheme.typography.labelLarge,
                color = YagodkaColors.AccentPink,
            )
            Spacer(Modifier.height(12.dp))
            Text(
                text = "Наши функции работают отдельно от оригинального VK. Плавающая панель открывает быстрый доступ поверх других приложений.",
                style = MaterialTheme.typography.bodyMedium,
                color = YagodkaColors.TextSecondary,
            )
            Spacer(Modifier.height(32.dp))
            Button(
                onClick = onOpenSettings,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Настройки YAGODKA")
            }
            Spacer(Modifier.height(12.dp))
            OutlinedButton(
                onClick = onOpenVoiceStudio,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Voice Studio")
            }
            Spacer(Modifier.height(12.dp))
            OutlinedButton(
                onClick = onEnableFloatingPanel,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Включить панель поверх VK")
            }
            Spacer(Modifier.height(20.dp))
            Text(
                text = "Android отдельно запросит разрешение на отображение поверх других приложений. Панель запускается вручную, её можно свернуть или выключить. Оригинальный APK VK не изменяется.",
                style = MaterialTheme.typography.bodySmall,
                color = YagodkaColors.TextSecondary,
            )
        }
    }
}
