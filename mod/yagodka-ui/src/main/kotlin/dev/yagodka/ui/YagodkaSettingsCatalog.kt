package dev.yagodka.ui

/**
 * Typed feature register for the YAGODKA settings surface.
 *
 * The catalog describes settings ownership. It does not claim that a host-owned
 * VK setting is implemented by this module or that a capability-gated action
 * is available before its host bridge has been verified.
 */
enum class YagodkaSettingOwnership {
    LOCAL,
    VK_HOST,
    CAPABILITY_GATED,
    DEFERRED
}

data class YagodkaSettingCategory(
    val id: String,
    val title: String,
    val description: String,
    val ownership: YagodkaSettingOwnership
)

object YagodkaSettingsCatalog {
    val categories = listOf(
        YagodkaSettingCategory("appearance", "Внешний вид", "Темы, цвета, шрифты и оформление", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("voice_studio", "Voice Studio", "Профили записи и обработка голоса", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("conversations", "Диалоги", "Локальные категории, архив и оформление", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("privacy", "Приватность", "Защита экрана и уведомлений", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("storage", "Хранилище", "Кэш и локальные файлы", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("backup", "Резервная копия", "Экспорт только разрешённых настроек", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("accessibility", "Специальные возможности", "Размер текста, контраст и анимации", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("photos", "Фотографии", "Дополнительные локальные инструменты", YagodkaSettingOwnership.CAPABILITY_GATED),
        YagodkaSettingCategory("stories", "Истории", "Черновики и параметры оформления", YagodkaSettingOwnership.CAPABILITY_GATED),
        YagodkaSettingCategory("qr_search", "QR и поиск", "Сканирование и настройки истории поиска", YagodkaSettingOwnership.CAPABILITY_GATED),
        YagodkaSettingCategory("calls", "Звонки", "Дополнительные параметры интерфейса звонков", YagodkaSettingOwnership.DEFERRED),
        YagodkaSettingCategory("vk_original", "Настройки ВКонтакте", "Оригинальные настройки и поведение VK", YagodkaSettingOwnership.VK_HOST)
    )
}
