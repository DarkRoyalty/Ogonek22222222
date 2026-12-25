package com.vknofeelings.yagodka.hostcompat

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import dev.yagodka.ui.YagodkaSettingCategory
import dev.yagodka.ui.YagodkaSettingsHostScreen

/**
 * Host-callable YAGODKA settings surface.
 * Category navigation is delegated back to the original host.
 */
@Composable
fun YagodkaHostSettings(
    onOpenHostCategory: (YagodkaSettingCategory) -> Unit,
    modifier: Modifier = Modifier,
) {
    YagodkaSettingsHostScreen(
        onCategorySelected = onOpenHostCategory,
        modifier = modifier,
    )
}
