package com.vknofeelings.yagodka.preview

import android.os.Bundle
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
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import dev.yagodka.ui.YagodkaBackdrop
import dev.yagodka.ui.YagodkaColors
import dev.yagodka.ui.YagodkaSettingsActivity
import dev.yagodka.ui.YagodkaTheme
import com.vknofeelings.yagodka.voice.VoiceStudioActivity

/**
 * Independent preview launcher for YAGODKA-owned modules.
 * It deliberately has no VK session, network client, or Fast Messenger dependency.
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
                    }
                )
            }
        }
    }
}

@Composable
private fun PreviewHome(
    onOpenSettings: () -> Unit,
    onOpenVoiceStudio: () -> Unit
) {
    YagodkaBackdrop {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 24.dp, vertical = 32.dp),
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                text = "YAGODKA",
                style = MaterialTheme.typography.headlineLarge,
                color = YagodkaColors.TextPrimary
            )
            Text(
                text = "NEXT · PREVIEW BUILD",
                style = MaterialTheme.typography.labelLarge,
                color = YagodkaColors.AccentPink
            )
            Spacer(Modifier.height(12.dp))
            Text(
                text = "Отдельная тестовая оболочка модулей YAGODKA. Оригинальный VK и Fast Messenger не подключены.",
                style = MaterialTheme.typography.bodyMedium,
                color = YagodkaColors.TextSecondary
            )
            Spacer(Modifier.height(32.dp))
            Button(
                onClick = onOpenSettings,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Настройки YAGODKA")
            }
            Spacer(Modifier.height(12.dp))
            OutlinedButton(
                onClick = onOpenVoiceStudio,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Voice Studio")
            }
            Spacer(Modifier.height(28.dp))
            Text(
                text = "Эта сборка нужна для проверки интерфейса и локальных функций. Она не является модифицированным клиентом VK.",
                style = MaterialTheme.typography.bodySmall,
                color = YagodkaColors.TextSecondary
            )
        }
    }
}
