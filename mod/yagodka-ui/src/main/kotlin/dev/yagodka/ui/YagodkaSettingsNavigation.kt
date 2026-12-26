package dev.yagodka.ui

import androidx.activity.compose.BackHandler
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue

/** Navigation for the reference-shaped YAGODKA settings taxonomy. */
@Composable
fun YagodkaSettingsNavigation(
    onHostCategorySelected: (YagodkaSettingCategory) -> Unit,
    initialCategoryId: String? = null,
    onOpenVoiceStudio: () -> Unit = {},
) {
    var selectedId by rememberSaveable { mutableStateOf(initialCategoryId) }
    val selected = YagodkaSettingsCatalog.categories.firstOrNull { it.id == selectedId }

    BackHandler(enabled = selectedId != null) { selectedId = null }

    when {
        selected == null -> YagodkaSettingsHostScreen(
            onCategorySelected = { category ->
                when (category.id) {
                    "voice_studio" -> onOpenVoiceStudio()
                    "vk_original" -> onHostCategorySelected(category)
                    else -> selectedId = category.id
                }
            },
        )
        selected.id == "appearance" -> YagodkaAppearanceSettingsScreen(onBack = { selectedId = null })
        else -> YagodkaCategorySettingsScreen(category = selected, onBack = { selectedId = null })
    }
}
