package dev.yagodka.ui

/**
 * YAGODKA-owned settings taxonomy. Categories mirror the reference product's
 * information architecture; each row declares the real adapter boundary.
 * This catalog contains no Akane implementation or assets.
 */
enum class YagodkaSettingOwnership { LOCAL, VK_HOST, WEBVIEW, CAPABILITY_GATED, DEFERRED }

enum class YagodkaAdapterStatus { ACTIVE, HOST_OWNED, NOT_CONNECTED, UNSUPPORTED }

data class YagodkaSettingCategory(
    val id: String,
    val title: String,
    val description: String,
    val ownership: YagodkaSettingOwnership,
)

data class YagodkaSettingEntry(
    val title: String,
    val behavior: String,
    val adapter: String,
    val status: YagodkaAdapterStatus,
)

object YagodkaSettingsCatalog {
    val categories = listOf(
        YagodkaSettingCategory("appearance", "Внешний вид", "Темы, палитры, шрифты и фоны", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("messages", "Сообщения", "Папки, группировка, архив и черновики", YagodkaSettingOwnership.CAPABILITY_GATED),
        YagodkaSettingCategory("navigation", "Навигация", "Нижняя панель, меню, маршруты и жесты", YagodkaSettingOwnership.CAPABILITY_GATED),
        YagodkaSettingCategory("feed", "Лента", "Фильтры, оформление и пагинация", YagodkaSettingOwnership.VK_HOST),
        YagodkaSettingCategory("privacy", "Приватность", "Локальная защита и видимость содержимого", YagodkaSettingOwnership.CAPABILITY_GATED),
        YagodkaSettingCategory("network", "Сеть", "Сетевое поведение и диагностика", YagodkaSettingOwnership.VK_HOST),
        YagodkaSettingCategory("backup", "Резервные копии", "Экспорт и выборочное восстановление", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("updates", "Обновления", "Проверка версии и целостности", YagodkaSettingOwnership.DEFERRED),
        YagodkaSettingCategory("voice_studio", "Voice Studio", "Профили записи и обработка голоса", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("storage", "Хранилище", "Локальные записи, файлы и кэш", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("accessibility", "Специальные возможности", "Анимации, контраст и размер текста", YagodkaSettingOwnership.LOCAL),
        YagodkaSettingCategory("calls", "Звонки", "Только штатные возможности VK; новые call API исключены", YagodkaSettingOwnership.DEFERRED),
        YagodkaSettingCategory("vk_original", "Настройки ВКонтакте", "Оригинальные настройки VK без подмены", YagodkaSettingOwnership.VK_HOST),
    )

    private val pending = YagodkaAdapterStatus.NOT_CONNECTED
    private val host = YagodkaAdapterStatus.HOST_OWNED
    private val deferred = YagodkaAdapterStatus.UNSUPPORTED

    fun entries(categoryId: String): List<YagodkaSettingEntry> = when (categoryId) {
        "appearance" -> listOf(
            YagodkaSettingEntry("Палитры", "Выбор цветовой схемы экранов YAGODKA", "Yagodka Theme Engine / локальные настройки", pending),
            YagodkaSettingEntry("Шрифты", "Размер и начертание текста дополнительных экранов", "Yagodka Theme Engine / системные шрифты Android", pending),
            YagodkaSettingEntry("Фоны", "Локальный фон и свечение дополнительных экранов", "Yagodka UI / SharedPreferences; свечение уже применяется", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Динамическое применение", "Применение темы без перезапуска на экранах YAGODKA", "Yagodka Compose state; только собственные экраны", pending),
            YagodkaSettingEntry("Уменьшить анимации", "Снижает декоративные эффекты YAGODKA", "YagodkaLocalSettingsStore", YagodkaAdapterStatus.ACTIVE),
        )
        "messages" -> listOf(
            YagodkaSettingEntry("Папки и категории", "Локальная организация диалогов без изменения VK", "Local Messages Core / локальные метаданные", pending),
            YagodkaSettingEntry("Группировка", "Группы и пользовательские метки", "Local Messages Core", pending),
            YagodkaSettingEntry("История редактирования", "Показывать историю только если её предоставляет VK", "Оригинальный VK UI/API; новых методов не добавляем", host),
            YagodkaSettingEntry("Скрытые чаты и архив", "Локальное скрытие/архивирование списка", "Local Messages Core; не скрывает серверные данные", pending),
            YagodkaSettingEntry("Планирование", "Отложенная отправка только штатным механизмом VK", "Оригинальный VK host", host),
            YagodkaSettingEntry("Черновики", "Локальное хранение черновиков YAGODKA", "Local Messages Core / приватное хранилище", pending),
            YagodkaSettingEntry("WebView vk.com/im", "Возможный резервный просмотр через официальный сайт", "Android WebView; отдельная авторизация и cookie extraction не используются", pending),
        )
        "navigation" -> listOf(
            YagodkaSettingEntry("Нижняя панель", "Настройка пунктов и порядка YAGODKA", "Yagodka Navigation Adapter", pending),
            YagodkaSettingEntry("Меню", "Состав дополнительных пунктов", "Yagodka Navigation Adapter; VK drawer сохраняется", pending),
            YagodkaSettingEntry("Маршруты", "Стартовый экран и переходы", "Yagodka Navigation Adapter", pending),
            YagodkaSettingEntry("Жесты", "Дополнительные жесты на экранах YAGODKA", "Android gesture handlers", pending),
        )
        "feed" -> listOf(
            YagodkaSettingEntry("Фильтры", "Фильтрация ленты без удаления серверных записей", "Оригинальный VK feed; отдельный адаптер не подключён", host),
            YagodkaSettingEntry("Оформление", "Визуальные параметры карточек", "VK native feed; глобальная тема не подключена", host),
            YagodkaSettingEntry("Пагинация", "Размер страницы и загрузка", "Оригинальный VK host; поведение не подменяется", host),
        )
        "privacy" -> listOf(
            YagodkaSettingEntry("Блокировка приложения", "Системная биометрия/защита устройства", "Android BiometricPrompt adapter", pending),
            YagodkaSettingEntry("Предпросмотр уведомлений", "Скрытие текста на локальных экранах YAGODKA", "Yagodka local preference; системные VK-уведомления пока не перехватываются", pending),
            YagodkaSettingEntry("Секреты и сессии", "VK авторизация остаётся у VK", "Оригинальный VK Account Core; cookies и токены не читаются", host),
        )
        "network" -> listOf(
            YagodkaSettingEntry("Соединение и повторы", "Сетевые повторы и таймауты", "Оригинальный VK Network Core", host),
            YagodkaSettingEntry("Офлайн-кэш", "Локальный кэш без подмены API", "VK host; отдельный адаптер не подключён", host),
            YagodkaSettingEntry("Диагностика", "Локальная диагностика без перехвата секретов", "YAGODKA Diagnostics adapter", pending),
        )
        "backup" -> listOf(
            YagodkaSettingEntry("Экспорт настроек", "Только разрешённые пользовательские настройки", "Allow-listed YAGODKA Backup Core", pending),
            YagodkaSettingEntry("Предпросмотр", "Проверка состава до восстановления", "Backup validation adapter", pending),
            YagodkaSettingEntry("Выборочное восстановление", "Раздельное восстановление категорий", "Backup restore adapter", pending),
            YagodkaSettingEntry("Авторизация", "Пароли, cookies и токены не экспортируются", "Исключено по архитектуре", YagodkaAdapterStatus.UNSUPPORTED),
        )
        "updates" -> listOf(
            YagodkaSettingEntry("Проверить обновления", "Проверка версии модификации", "Подписанный YAGODKA update channel", deferred),
            YagodkaSettingEntry("Проверка подписи", "Проверка целостности пакета", "Android package signature APIs", pending),
        )
        "voice_studio" -> listOf(
            YagodkaSettingEntry("Профиль и битрейт", "Original / Clean / Studio, 48–128 кбит/с", "VoiceStudioPreferences → VoiceConfigStore → VoiceRecorder", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Шумоподавление и эхо", "Системные AudioEffect, если доступны устройству", "NoiseSuppressor / AcousticEchoCanceler", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Автоусиление", "Системный AutomaticGainControl, если доступен", "Android AutomaticGainControl", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Библиотека и обработка", "Локальные OGG/Opus и M4A, предпросмотр и обрезка", "Voice Studio private storage / SAF", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Отправка в диалог", "Требует проверенного host composer bridge", "YagodkaVkHostPort; экспорт остаётся запасным вариантом", pending),
        )
        "storage" -> listOf(
            YagodkaSettingEntry("Библиотека Voice Studio", "Локальные записи и импорт/экспорт", "Voice Studio private storage / SAF", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Очистка кэша VK", "Не удалять данные VK без подтверждённого адаптера", "Оригинальный VK Storage Core", host),
        )
        "accessibility" -> listOf(
            YagodkaSettingEntry("Уменьшить анимации", "Декоративные анимации экранов YAGODKA", "YagodkaLocalSettingsStore", YagodkaAdapterStatus.ACTIVE),
            YagodkaSettingEntry("Размер текста и контраст", "Настройки дополнительных экранов", "Android system font scale / Yagodka Theme Engine", pending),
        )
        "calls" -> listOf(
            YagodkaSettingEntry("Звонки VK", "Сохраняется оригинальная реализация VK", "VK host; новые call API и private signaling исключены", YagodkaAdapterStatus.UNSUPPORTED),
        )
        "vk_original" -> listOf(
            YagodkaSettingEntry("Настройки аккаунта, сети и уведомлений", "Используйте штатные экраны VK", "Оригинальный VK SettingsListFragment", host),
        )
        else -> emptyList()
    }
}
