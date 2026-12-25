package dev.yagodka.ui

import android.content.Context
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue

/** Snapshot and updater suitable for wiring into YagodkaSettingsOverview. */
data class YagodkaLocalSettingsController(
    val settings: YagodkaLocalSettings,
    val update: (YagodkaLocalSettings) -> Unit,
)

@Composable
fun rememberYagodkaLocalSettings(context: Context): YagodkaLocalSettingsController {
    val store = remember(context.applicationContext) {
        YagodkaLocalSettingsStore(context.applicationContext)
    }
    var settings by remember(store) { mutableStateOf(store.read()) }

    return YagodkaLocalSettingsController(
        settings = settings,
        update = { updated ->
            settings = updated
            store.write(updated)
        },
    )
}
