# VK 10.2 — карта экранных ресурсов для интеграции YAGODKA

## Основание

APK: `com.vkontakte.android_62837_rs.apk`, package `com.vkontakte.android`, version `10.2 (62837)`. Анализ выполнен по ZIP-структуре APK и именам скомпилированных ресурсов. Исходный APK не менялся.

Это карта ресурсов-кандидатов, а не утверждение, что каждый layout является корневым экраном или используется во всех конфигурациях.

## 1. Подтверждённые группы экранов

| Область | Найденные layout-ресурсы | Что можно заключить |
|---|---|---|
| Лента | `fragment_newsfeed`, `fragment_newsfeed_container`, `fragment_newsfeed_lego`, `fragment_newsfeed_custom`, `feed_top_bar`, `feed_tabs_v2/v3` | Лента имеет несколько вариантов контейнера и верхней/табовой панели. Нельзя менять только один layout и считать, что вся лента оформлена. |
| Профиль | `fragment_user_profile_with_tabs`, варианты `*_lego_header`, `*_modal`, `view_user_profile_header`, `view_user_profile_main_info_*`, `holder_user_profile_*` | Профиль разделён на корневой контейнер, header, блоки информации и содержимое вкладок. |
| Диалоги | `im_dialogs_screen`, `im_dialogs_screen_lego`, `vkim_dialogs_fragment`, `vkim_dialogs_list`, `vkim_dialogs_list_item_dialog`, `vkim_dialogs_list_item_channel` | Список диалогов имеет обычный и Lego-варианты, отдельные шаблоны строк и вспомогательные состояния. |
| Чат | `vkim_chat_fragment`, `vkim_chat_fragment_old`, `vkim_chat_bottom_panel`, `vkim_dialog_bar`, `vkim_dialog_header_info_v2` | Экран чата и его composer/header представлены самостоятельными компонентами; заменять весь экран ради добавления Voice Studio не требуется. |
| Профиль чата | `vkim_chat_profile_fragment`, `vkim_chat_profile_fragment_lego`, `vkim_chat_profile_content`, `vkim_chat_profile_chat_settings` | Профиль беседы — отдельная поверхность, не часть composer. |
| Боковое меню | `left_menu_item`, `left_menu_item2`, `left_menu_item_me`, `left_menu_item_birthdays`, `left_menu_item_vk_pay` | Несколько типов строк соответствуют ранее исследованному гетерогенному адаптеру MenuListView. |
| Нижнее меню | `bottom_menu_simple_item_view`, `color_list_bottom_menu_icons`, `bottom_menu_selectable_bg` | Иконка, состояние выбора и фон нижней панели — отдельные ресурсы. |
| Настройки | В ресурсах есть тематические стили и компоненты отдельных настроек; универсальный layout с именем `settings_list` не найден | Экран настроек нужно связывать с Fragment/классом и реальными layout, а не выводить назначение из одного имени ресурса. |

## 2. Важные ресурсные семейства

- Селекторы: `color_list_left_menu_icons`, `color_list_left_menu_text`, `color_list_bottom_menu_icons`, `color_tab_button(s)`, `themed_feed_tabs_text`.
- Поверхности и диалоги: `alert_dialog_background`, `bg_panel_background`, `bg_modal_background_with_round_corner`, `bg_modal_background_with_big_round_corner`, `vk_bg_modal_dialog`, `vk_bg_modal_bottom_sheet`.
- Фон приложения/контейнера: `vk_ui_background_drawable`, `vk_ui_background_content_drawable`, `vk_app_bg_navigation_top/bottom/left/right`.
- Чат: семейство `vkim_*`, включая отдельные drawable для кнопок, ripple, bottom sheet и элементов сообщения.
- Градиенты: `assets/gradients.json` содержит 37 именованных записей. Это отдельный источник визуальных параметров; не все записи относятся к глобальной теме.

## 3. Архитектурная граница переноса

### Переносим как отдельную YAGODKA-поверхность

1. YAGODKA Settings overview и локальные настройки.
2. Voice Studio и его собственные экраны записи/обработки.
3. Только собственные entry points и bridge-контракты для вызова этих экранов из host.
4. Собственные Compose-компоненты, палитру, backdrop и стеклянные поверхности.

### Оставляем владельцем оригинальный VK

1. Лента, профиль, список диалогов, чат, системные диалоги и штатные настройки.
2. Существующие обработчики, навигацию, состояния, загрузку данных и отправку сообщений.
3. Музыку и видео.
4. Все существующие поверхности VK Clips — не добавляем, не переносим, не переоформляем и не меняем их маршруты.

## 4. Что не следует делать

- Не заменять массово `AppTheme`, базовые theme overlays, все `color/*` или все `drawable/*`.
- Не подменять `fragment_newsfeed`, `vkim_chat_fragment` или `im_dialogs_screen` целиком.
- Не удалять Lego/legacy варианты только потому, что найден более новый layout.
- Не использовать resource-name similarity как доказательство фактического использования.
- Не менять глобальную тему ради двух YAGODKA entry points: это может изменить контраст, системные окна и сторонние/встроенные VK поверхности.

## 5. Следующий этап точной привязки

Для каждого целевого entry point нужно установить цепочку:

`Manifest Activity / host` → `Fragment или navigation destination` → `layout inflation` → `theme / overlay` → `реальный click callback`.

Приоритет проверки:
1. Main host и drawer.
2. Точка входа YAGODKA Settings.
3. Точка входа Voice Studio из drawer/settings.
4. Возврат результата Voice Studio в исходный VK composer через документированный host bridge.

Пока не найдена и не проверена полная цепочка, изменение соответствующего APK-ресурса не выполняется.

## 6. Ограничения этапа

- Это статический ресурсный аудит APK; layout-файлы не декомпилированы в исходный XML на этом этапе.
- Число ресурсов и имена подтверждены по ZIP entry names. Имена не доказывают, что ресурс активен на конкретном устройстве или в конкретном пользовательском сценарии.
- Значения тем и resource ID нельзя считать окончательно разрешёнными без полноценного разбора `resources.arsc` и проверки конфигурационных вариантов.
- APK остаётся неизменённым; сборки модифицированного VK на этом этапе нет.
