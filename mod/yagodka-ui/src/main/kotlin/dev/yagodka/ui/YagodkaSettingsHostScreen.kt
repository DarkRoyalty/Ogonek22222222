package dev.yagodka.ui

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext

/**
 * Ready-to-host settings screen with persistent YAGODKA-owned preferences.
 * The embedding host remains responsible for routing category selections.
 */
@Composable
fun YagodkaSettingsHostScreen(
    onCategorySelected: (YagodkaSettingCategory) -> Unit,
    modifier: Modifier = Modifier,
) {
    val controller = rememberYagodkaLocalSettings(LocalContext.current)
    YagodkaSettingsOverview(
        onCategorySelected = onCategorySelected,
        modifier = modifier,
        localSettings = controller.settings,
        onLocalSettingsChanged = controller.update,
    )
}
