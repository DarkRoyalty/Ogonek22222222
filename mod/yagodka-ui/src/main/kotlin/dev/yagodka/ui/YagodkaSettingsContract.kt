package dev.yagodka.ui

import android.app.Activity
import android.content.Context
import android.content.Intent
import androidx.activity.result.contract.ActivityResultContract

/** Returns the selected settings category to the original VK host adapter. */
class YagodkaSettingsContract : ActivityResultContract<Unit, String?>() {
    override fun createIntent(context: Context, input: Unit): Intent =
        YagodkaSettingsActivity.createIntent(context)

    override fun parseResult(resultCode: Int, intent: Intent?): String? =
        if (resultCode == Activity.RESULT_OK) {
            intent?.getStringExtra(YagodkaSettingsActivity.EXTRA_CATEGORY_ID)
        } else {
            null
        }
}
