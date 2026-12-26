package dev.yagodka.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

/**
 * Appearance controls for YAGODKA-owned surfaces.
 *
 * The original VK screens and their theme preferences are deliberately untouched.
 */
@Composable
fun YagodkaAppearanceSettingsScreen(
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val controller = rememberYagodkaLocalSettings(LocalContext.current)
    val settings = controller.settings

    YagodkaTheme {
        YagodkaBackdrop(
            modifier = modifier,
            showGlow = settings.showBackdropGlow,
        ) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 18.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                Text(
                    text = "‹  Настройки YAGODKA",
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable(onClick = onBack)
                        .padding(vertical = 4.dp),
                    color = YagodkaColors.AccentPink,
                    fontWeight = FontWeight.SemiBold,
                )
                YagodkaSectionTitle(
                    title = "Внешний вид",
                    subtitle = "Оформление дополнительных экранов YAGODKA",
                )

                YagodkaSettingsGroup(title = "Активная тема") {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween,
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "YAGODKA Neon",
                                    color = YagodkaColors.TextPrimary,
                                    fontWeight = FontWeight.SemiBold,
                                )
                                Spacer(Modifier.height(3.dp))
                                Text(
                                    text = "Тёмная сливовая основа и розово-фиолетовые акценты",
                                    color = YagodkaColors.TextSecondary,
                                )
                            }
                            YagodkaStatusPill(text = "АКТИВНА")
                        }
                        Row(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            listOf(
                                YagodkaColors.Background,
                                YagodkaColors.AccentPink,
                                YagodkaColors.AccentViolet,
                                YagodkaColors.AccentPurple,
                            ).forEach { color ->
                                Spacer(
                                    modifier = Modifier
                                        .size(28.dp)
                                        .background(color, CircleShape),
                                )
                            }
                            Spacer(
                                modifier = Modifier
                                    .weight(1f)
                                    .height(4.dp)
                                    .background(YagodkaColors.AccentGradient, CircleShape),
                            )
                        }
                        Text(
                            text = "Тема действует только внутри экранов YAGODKA. Оригинальные экраны VK сохраняют своё оформление.",
                            color = YagodkaColors.TextSecondary,
                            style = MaterialTheme.typography.bodySmall,
                        )
                    }
                }

                YagodkaSettingsGroup(title = "Эффекты") {
                    YagodkaSettingRow(
                        title = "Свечение фона",
                        summary = "Розово-фиолетовый ореол в верхней части экрана",
                        checked = settings.showBackdropGlow,
                        onCheckedChange = {
                            controller.update(settings.copy(showBackdropGlow = it))
                        },
                    )
                    YagodkaSettingRow(
                        title = "Уменьшить анимации",
                        summary = "Предпочтение для анимированных элементов YAGODKA",
                        checked = settings.reduceMotion,
                        onCheckedChange = {
                            controller.update(settings.copy(reduceMotion = it))
                        },
                    )
                }

                YagodkaPrimaryButton(
                    text = "Сбросить эффекты",
                    onClick = {
                        controller.update(
                            settings.copy(
                                showBackdropGlow = true,
                                reduceMotion = false,
                            ),
                        )
                    },
                )
            }
        }
    }
}
