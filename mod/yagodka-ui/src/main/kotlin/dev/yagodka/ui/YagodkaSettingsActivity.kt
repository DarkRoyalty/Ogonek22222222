package dev.yagodka.ui

import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent

/**
 * Standalone YAGODKA settings surface embedded into the official VK host APK.
 * Category ownership is returned to the host; original VK settings are never
 * reimplemented or shadowed by this Activity.
 */
class YagodkaSettingsActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(14, 8, 16)
        window.navigationBarColor = Color.rgb(14, 8, 16)

        setContent {
            YagodkaSettingsHostScreen(
                onCategorySelected = { category ->
                    setResult(
                        RESULT_OK,
                        Intent().putExtra(EXTRA_CATEGORY_ID, category.id),
                    )
                    finish()
                },
            )
        }
    }

    companion object {
        const val EXTRA_CATEGORY_ID = "dev.yagodka.ui.extra.CATEGORY_ID"

        fun createIntent(context: Context): Intent =
            Intent(context, YagodkaSettingsActivity::class.java)
    }
}
