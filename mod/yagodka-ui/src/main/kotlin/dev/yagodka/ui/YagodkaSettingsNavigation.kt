package dev.yagodka.ui

import androidx.activity.compose.BackHandler
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue

/**
 * Internal navigation for YAGODKA-owned settings pages.
 *
 * Only categories that belong to the VK host are returned to the host adapter.
 * Appearance is handled inside this module and never replaces VK settings.
 */
@Composable
fun YagodkaSettingsNavigation(
    onHostCategorySelected: (YagodkaSettingCategory) -> Unit,
) {
    var showingAppearance by rememberSaveable { mutableStateOf(false) }

    BackHandler(enabled = showingAppearance) {
        showingAppearance = false
    }

    if (showingAppearance) {
        YagodkaAppearanceSettingsScreen(
            onBack = { showingAppearance = false },
        )
    } else {
        YagodkaSettingsHostScreen(
            onCategorySelected = { category ->
                if (category.id == APPEARANCE_CATEGORY_ID) {
                    showingAppearance = true
                } else {
                    onHostCategorySelected(category)
                }
            },
        )
    }
}

private const val APPEARANCE_CATEGORY_ID = "appearance"
