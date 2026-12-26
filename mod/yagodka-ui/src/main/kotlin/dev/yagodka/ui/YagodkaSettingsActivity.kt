package dev.yagodka.ui

import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent

/** YAGODKA settings surface embedded into the VK host APK. */
class YagodkaSettingsActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(14, 8, 16)
        window.navigationBarColor = Color.rgb(14, 8, 16)

        setContent {
            YagodkaSettingsNavigation(
                initialCategoryId = intent.getStringExtra(EXTRA_CATEGORY_ID),
                onOpenVoiceStudio = {
                    startActivity(
                        Intent().setClassName(
                            packageName,
                            "com.vknofeelings.yagodka.voice.VoiceStudioActivity",
                        ),
                    )
                },
                onHostCategorySelected = { category ->
                    setResult(RESULT_OK, Intent().putExtra(EXTRA_CATEGORY_ID, category.id))
                    finish()
                },
            )
        }
    }

    companion object {
        const val EXTRA_CATEGORY_ID = "dev.yagodka.ui.extra.CATEGORY_ID"

        fun createIntent(context: Context, categoryId: String? = null): Intent =
            Intent(context, YagodkaSettingsActivity::class.java).apply {
                if (categoryId != null) putExtra(EXTRA_CATEGORY_ID, categoryId)
            }
    }
}
