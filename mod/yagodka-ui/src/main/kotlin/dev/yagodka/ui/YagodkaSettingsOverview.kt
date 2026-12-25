package dev.yagodka.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

/**
 * YAGODKA-owned settings landing page.
 *
 * The host supplies navigation through [onCategorySelected]. In particular,
 * "Настройки ВКонтакте" must route to the original VK settings screen rather
 * than creating a parallel copy.
 */
@Composable
fun YagodkaSettingsOverview(
    onCategorySelected: (YagodkaSettingCategory) -> Unit,
    modifier: Modifier = Modifier,
    localSettings: YagodkaLocalSettings = YagodkaLocalSettings(),
    onLocalSettingsChanged: (YagodkaLocalSettings) -> Unit = {}
) {
    YagodkaTheme {
        YagodkaBackdrop(modifier = modifier, showGlow = localSettings.showBackdropGlow) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 18.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp)
            ) {
                YagodkaSectionTitle(
                    title = "Настройки YAGODKA",
                    subtitle = "Дополнительные возможности и оформление"
                )
                YagodkaSettingsGroup(title = "Персонализация") {
                    YagodkaSettingRow(
                        title = "Внешний вид",
                        summary = "Темы, цвета, шрифты и оформление",
                        onClick = { onCategorySelected(YagodkaSettingsCatalog.categories.first { it.id == "appearance" }) }
                    )
                    YagodkaSettingRow(
                        title = "Voice Studio",
                        summary = "Запись и обработка голосовых сообщений",
                        onClick = { onCategorySelected(YagodkaSettingsCatalog.categories.first { it.id == "voice_studio" }) }
                    )
                }
                YagodkaSettingsGroup(title = "Интерфейс") {
                    YagodkaSettingRow(
                        title = "Компактный список диалогов",
                        summary = "Предпочтение для списков YAGODKA",
                        checked = localSettings.compactDialogs,
                        onCheckedChange = { onLocalSettingsChanged(localSettings.copy(compactDialogs = it)) }
                    )
                    YagodkaSettingRow(
                        title = "Свечение фона",
                        summary = "Верхний розово-фиолетовый ореол",
                        checked = localSettings.showBackdropGlow,
                        onCheckedChange = { onLocalSettingsChanged(localSettings.copy(showBackdropGlow = it)) }
                    )
                    YagodkaSettingRow(
                        title = "Уменьшить анимации",
                        summary = "Предпочтение для анимированных элементов YAGODKA",
                        checked = localSettings.reduceMotion,
                        onCheckedChange = { onLocalSettingsChanged(localSettings.copy(reduceMotion = it)) }
                    )
                    YagodkaSettingRow(
                        title = "Скрывать текст уведомлений",
                        summary = "Локальная настройка приватности интерфейса YAGODKA",
                        checked = localSettings.hideMessagePreview,
                        onCheckedChange = { onLocalSettingsChanged(localSettings.copy(hideMessagePreview = it)) }
                    )
                }
                YagodkaSettingsGroup(title = "Дополнительные настройки") {
                    YagodkaSettingsCatalog.categories
                        .filter { it.id !in setOf("appearance", "voice_studio") }
                        .forEach { category ->
                            YagodkaSettingRow(
                                title = category.title,
                                summary = category.description,
                                onClick = { onCategorySelected(category) }
                            )
                        }
                }
                Spacer(Modifier.height(2.dp))
                YagodkaStatusPill(text = "Оригинальные настройки VK остаются без изменений")
            }
        }
    }
}
