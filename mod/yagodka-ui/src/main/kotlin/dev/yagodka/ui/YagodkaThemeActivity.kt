package dev.yagodka.ui

import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent

/** Direct entry point for the YAGODKA appearance/theme controls. */
class YagodkaThemeActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(14, 8, 16)
        window.navigationBarColor = Color.rgb(14, 8, 16)
        setContent {
            YagodkaAppearanceSettingsScreen(
                onBack = { finish() },
            )
        }
    }
}
