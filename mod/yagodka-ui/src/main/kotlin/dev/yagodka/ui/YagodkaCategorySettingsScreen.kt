package dev.yagodka.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

/** Reference-shaped settings detail page with explicit adapter status. */
@Composable
fun YagodkaCategorySettingsScreen(
    category: YagodkaSettingCategory,
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
) {
    YagodkaTheme {
        YagodkaBackdrop(modifier = modifier) {
            Column(
                modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                YagodkaSettingRow(
                    title = "‹  Настройки YAGODKA",
                    summary = "Вернуться к категориям",
                    onClick = onBack,
                )
                YagodkaSectionTitle(title = category.title, subtitle = category.description)
                YagodkaSettingsGroup(title = "Пункты и адаптеры") {
                    YagodkaSettingsCatalog.entries(category.id).forEach { entry ->
                        val status = when (entry.status) {
                            YagodkaAdapterStatus.ACTIVE -> "АДАПТЕР ГОТОВ"
                            YagodkaAdapterStatus.HOST_OWNED -> "УПРАВЛЯЕТ VK"
                            YagodkaAdapterStatus.NOT_CONNECTED -> "АДАПТЕР НЕ ПОДКЛЮЧЁН"
                            YagodkaAdapterStatus.UNSUPPORTED -> "ИСКЛЮЧЕНО / НЕ ПОДДЕРЖИВАЕТСЯ"
                        }
                        YagodkaSettingRow(
                            title = entry.title,
                            summary = "${entry.behavior}\nМеханизм: ${entry.adapter}\nСтатус: $status",
                            enabled = false,
                        )
                    }
                }
                YagodkaStatusPill(text = "Недоступные функции не имитируются и не меняют данные VK")
            }
        }
    }
}
