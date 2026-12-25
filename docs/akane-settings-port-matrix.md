# Реестр переноса настроек Akane VK в YAGODKA

Статус: инвентаризация и план независимой реализации. Это не заявление о готовой интеграции.

## Источник и границы доказательств

Источник: `akane-vk-full-audit-reference.zip`, APK reference `akane.56800046.apk`, package `ru.askja.akanevk`, version `akane.133`, versionCode `56800046`.

Архив содержит статический каталог имён классов, manifest inventory и архитектурные строки. Он **не содержит исходный код Akane, DEX-файлы, оригинальные ресурсы или полную декомпиляцию**. Поэтому наличие семейства классов подтверждает наличие соответствующей подсистемы в APK, но не подтверждает точные значения всех переключателей, defaults, полный UX или работоспособность каждой функции.

Перенос выполняется независимой реализацией YAGODKA. Бинарные классы, закрытые ресурсы, ключи, токены и приватные механизмы Akane не копируются.

## Правила совместимости

- Сохранять штатные механизмы VK и направлять оригинальные пункты настроек обратно в VK Host.
- YAGODKA-owned параметры хранить отдельно от настроек VK.
- Не выдавать локальные визуальные ограничения за серверную приватность или изменение данных VK.
- Для функций, требующих серверных данных, использовать только официально доступные пользователю механизмы и явно показывать ограничения.
- Музыку и видео не заменять и не модифицировать. Их штатные экраны и воспроизведение остаются у VK.
- Существующий YAGODKA Voice Studio сохраняется как собственная функция.
- Все операции импорта/экспорта проверяют формат, типы, диапазоны и версию схемы.
- Не переносить секреты, cookies, access tokens или данные сессии в backup/sync.

## Матрица функций

| Направление | Подтверждение в reference pack | План YAGODKA | Статус |
|---|---|---|---|
| Каталог настроек и группы | `AkaneFeatureRegistry`, `AkaneSettingsHome`, `AkaneSettingsNavigation`, `AkaneSettingsTaxonomy` | Единый каталог категорий, владельцев, пунктов и маршрутов | Реализовать |
| Поиск настроек | `AkaneSettingsSearchController`, `AkaneSettingsSearchIndex`, `AkaneSettingLocator` | Поиск по названию, описанию, ключевым словам; переход к настройке | Реализовать |
| Ссылки на настройки | `AkaneSettingLink`, `AkaneSettingLinkHook` | Внутренние ссылки на категории/параметры с безопасной проверкой маршрута | Реализовать |
| Владение настройками | `AkaneSettingsDestinationOwnership`, `AkaneVkSettingsOwnerCatalog` | Маркировать каждый пункт как YAGODKA, VK Host, gated или deferred | Реализовать |
| Общая тема | `runtime/theme`, `AkaneThemeSettings`, `AkaneThemeResolver`, `AkaneCustomThemeStore` | Пресеты, пользовательская палитра, live apply, preview, reset | Реализовать |
| Цвета и контраст | `AkaneInteractiveColorTokens`, `AkaneThemeContrast`, `AkanePopupContrast`, `AkaneBubbleContrast` | Роли цветов, контраст текста/иконок, проверка доступности | Реализовать |
| Типографика | `AkaneFontScalePolicy`, `AkaneFontStore`, `AkaneImportedFontRepository`, `AkaneTypefaceBridge` | Масштаб текста, заголовки/подписи, локальный импорт TTF/OTF с валидацией | Реализовать |
| Формы и плотность UI | `AkaneShapeTokens`, `AkaneSpacingTokens`, `AkaneElevationTokens` | Скругления, отступы, плотность и размеры компонентов YAGODKA | Реализовать |
| Иконки | `AkaneIconPack`, `AkaneIconPacks`, `AkaneSettingsIconCatalog` | Наборы иконок только для принадлежащих YAGODKA поверхностей | Реализовать |
| Навигация | `runtime/navigation`, `AkaneDeepNavigationRoutes`, drawer/dockbar families | Порядок/видимость доступных YAGODKA вкладок; оригинальные VK маршруты не ломать | Реализовать поэтапно |
| Dockbar / быстрые действия | `AkaneDockbarActionCatalog`, `AkaneDockbarController`, `AkaneFabControlSettings` | Настраиваемые быстрые действия, расположение и стиль | Реализовать |
| Лента: внешний вид | `runtime/feed`, `AkaneFeedAppearance`, `AkaneFeedAppearanceSettings` | Размеры карточек, отступы, аватары, нижняя панель, вложения | Реализовать через проверенные host hooks |
| Лента: поведение | `AkaneFeedSwipeSettings`, `AkaneFeedScrollPositionStore`, `AkaneFeedContentFilter`, `AkaneFeedDeduplicator` | Локальные жесты, позиция прокрутки, пользовательские фильтры и дедупликация доступных элементов | Проверить совместимость |
| Stories | `AkaneStoryCircleSizeSettings`, `AkaneStoryThemeSettings` | Размер кружков и визуальные параметры без изменения серверного поведения | Реализовать через host hooks |
| Профиль и аватары | `runtime/profiles`, `AkaneAvatarAppearanceSettings`, avatar shape/badge families | Локальная настройка отображения аватара, шапки и вкладок | Реализовать через host hooks |
| Композер сообщений | `AkaneComposerSettings`, `AkaneComposerStyleSpec` | Положение/вид собственных дополнительных элементов, не ломая штатную отправку | Реализовать через host hooks |
| Emoji | `AkaneEmojiSettings` | Локальные параметры отображения/выбора, если не конфликтуют со штатным picker | Проверить |
| Индикаторы онлайн | `AkaneOnlineIndicatorSettings` | Отображение индикаторов только на основе реально полученных данных | Реализовать |
| Голосовые сообщения | `AkaneVoiceSettings`, `AkaneVideoMessageSettings` | Перенести только допустимые настройки UI голосовых сообщений; Voice Studio оставить отдельным модулем | Проверить |
| Оформление чатов | theme chat background/bubble families | Локальный фон, пузырьки, отступы, размеры и индивидуальные профили | Реализовать поэтапно |
| Папки и скрытые диалоги | `runtime/messages`, `runtime/folders` families | Локальные папки/скрытие с прозрачным описанием границ; не заявлять серверное удаление/шифрование | Проверить модели данных |
| История редакций и локальный архив | message history/archive families | Сохранять только версии/сообщения, которые клиент реально получил после включения функции | Реализовать после проверки хранилища |
| Непрочитанное и статистика | unread/read-until and message statistics families | Локальные счётчики и аналитика по реально доступной истории | Проверить |
| Приватность интерфейса | `runtime/privacy`, `AkanePrivacyProfile` family | Скрытие предпросмотра, локальный privacy mode, защита от случайного показа | Реализовать; не обещать серверную приватность |
| Производительность | `runtime/performance`, `runtime/stability` | Контроль локального кэша, режим экономии, уменьшение анимаций, safe mode | Реализовать |
| Диагностика | `runtime/diagnostic`, `AkaneSettingsStorageDiagnostics` | Локальные диагностические сведения и экспорт без токенов/секретов | Реализовать |
| Backup настроек | `runtime/backup`, `AkaneSettingsBackup`, `AkaneTypedSettingsBackup` | Версионированный backup только YAGODKA-параметров, dry-run и отчёт импорта | Реализовать |
| Восстановление/миграции | `AkaneSettingsMigration`, `AkaneSettingsIntegrityValidator`, reset/repair journals | Проверка целостности, миграции, откат неудачного импорта, выборочный сброс | Реализовать |
| Автоматический backup | `AkaneAutomaticBackup` | Локальные расписания/снимки только после отдельного UX и проверки места | Отложено |
| Синхронизация | `runtime/sync` | Синхронизация только пользовательских настроек после выбора провайдера и явного согласия | Отложено |
| Обновления | `runtime/ota` | Экран проверки версии и штатный Android install flow; не обходить системное подтверждение | Отложено |
| Уведомления | `runtime/notifications`, `runtime/push` | Только пользовательские настройки отображения/действий, совместимые с VK Host | Проверить |
| Splash / запуск | `AkaneSplashCustomImage`, `AkaneSplashGallery` | Настройка локального splash и безопасный возврат к стандартному | Реализовать |
| Sharing sheet | `runtime/sharing` | Порядок и видимость собственных share actions | Проверить |
| Музыка | `runtime/media`, music theme families | Не переносить и не менять; оставить оригинальный VK | Исключено |
| Видео и VK Клипы | video/media families | Не менять штатные видео-механизмы; отдельное требование скрытия входных точек Клипов рассматривается независимо | Исключено из переноса настроек |

## Порядок реализации

1. Settings Registry: единый каталог, поиск, категории, владельцы и маршруты.
2. Theme Engine: палитра YAGODKA, live apply, контраст, типографика, формы и иконки.
3. Navigation & Quick Actions: доступные YAGODKA поверхности, редактор порядка, быстрые действия.
4. Feed / Profile / Stories: только после подтверждения безопасных точек интеграции в VK Host.
5. Messages: локальные визуальные настройки и расширения, которые не подменяют штатную отправку/получение.
6. Privacy / Performance / Diagnostics.
7. Backup / Migration / Recovery.
8. Sync / OTA — отдельными этапами с явным согласием и проверкой безопасности.

## Текущая граница проекта

Текущий GitHub `main` содержит самостоятельное приложение YAGODKA/Fast Messenger и библиотеку host-compat, но проверенная интеграция этих модулей в `com.vkontakte.android.MainActivity` пока не подтверждена. Наличие AAR и adapter-контрактов не означает, что настройки уже встроены в VK APK.

До появления проверенной точки запуска VK Host нельзя считать перенос завершённым или собирать APK как готовый Akane-style VK mod.
