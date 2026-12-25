# VK 10.2 — визуальная система и план интеграции YAGODKA

## Объект аудита

- APK: `com.vkontakte.android_62837_rs.apk`
- Package: `com.vkontakte.android`
- Version: `10.2 (62837)`
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Проверка выполнена по ресурсам APK без изменения исходного файла.

Это инвентаризация ресурсов и архитектурных точек интеграции, а не утверждение о полном декомпилировании всех экранов. В APK ресурсы скомпилированы; отдельного исходного каталога `res/values/*.xml` в ZIP нет. Имена тем и стилей извлечены из таблицы ресурсов, а часть связей пока оставлена на уровне подтверждённых resource ID.

## 1. Карта визуальных ресурсов

В APK обнаружены следующие объёмы ресурсов:

| Категория | Количество |
|---|---:|
| `res/layout/` | 5 066 |
| `res/drawable/` | 7 745 |
| `res/color/` | 279 |
| `res/menu/` | 30 |
| `res/font/` | 37 |
| `res/anim/` | 100 |
| `res/animator/` | 37 |
| `res/xml/` | 31 |

Также присутствуют density-specific drawable каталоги, responsive layout варианты (включая `layout-sw600dp-v13`), night drawables и version-specific color/drawable ресурсы. Это означает, что единая подмена только базовых ресурсов не гарантирует одинаковый результат на разных размерах экранов, плотностях и версиях Android.

## 2. Найденные темы и стилевые семейства

В таблице ресурсов присутствуют, среди прочего, следующие имена:

- Базовые темы приложения: `AppTheme`, `AppBaseTheme`.
- Базовые окна и поверхности: `BaseStyle.Dark`, `BaseStyle.StatusBar`, `BaseStyleNoTitle`, `DialogWindowTheme`, `EdgeToEdgeFloatingDialogTheme`, `EdgeToEdgeFloatingDialogWindowTheme`.
- Action bar / toolbar: `ActionBarTheme`, `ActionBarTheme.Milk`, `ActionBarTheme.White`, `ActionBarVkSansTheme`, `ActionBarTitleStyle`, `ActionBarSubtitleStyle`.
- Bottom sheets: `AppBottomSheetDialogTheme`, `BottomSheetStyle`, `BaseVkLiveBottomSheetStyle`.
- Прозрачные и специальные окна: `AttachTransparentTheme`, `AttachTransparentDarkTheme`, `AttachTransparentMilkTheme`, `AttachTransparentMilkDarkTheme`.
- Диалоги и системные компоненты: `AlertDialogTheme`, `CallSettingsTheme`, `CreateLiveActivityTheme`, `DebugPanelTheme`, `DebugPanelToolbarTheme`.
- Наследуемые семейства AppCompat, Material Components и Material 3.

Важно: наличие имени в таблице ресурсов само по себе не доказывает, что стиль назначен конкретному экрану. Перед изменением необходимо разрешить связи родительских стилей и проверить назначение через manifest / layout / код. Поэтому пока не назначаем глобальную замену `AppTheme` или базового стиля.

## 3. Селекторы состояний — подтверждённые связи

Файлы:

- `res/color/color_list_left_menu_icons.xml`
- `res/color/color_list_left_menu_text.xml`
- `res/color/color_list_bottom_menu_icons.xml`
- `res/color/accent_button_background.xml`
- `res/color/accent_button_text_color.xml`

Подтверждённое поведение:

- Цвет текста и иконок бокового меню зависит от `state_selected`.
- Цвет иконок нижнего меню зависит от `state_checked`.
- Accent-кнопки имеют отдельные состояния enabled / disabled.
- В селекторах бокового меню активное состояние ссылается на `@0x7f06071c`, обычное — на `@0x7f0606b7`.
- Селектор нижнего меню использует те же два color resource ID для checked / unchecked.
- Accent background ссылается на theme attributes `?0x7f040019` и `@0x7f060019`.
- Accent text ссылается на theme attributes `?0x7f04001a` и `?0x7f04001b`.

Значения этих ID не объявляются здесь как конкретные HEX: для этого требуется надёжное разрешение таблицы `resources.arsc` с учётом конфигураций ресурсов. Нельзя подставлять приблизительные значения или менять селекторы на статические цвета.

## 4. Градиенты и графические ассеты

В `assets/gradients.json` обнаружен набор именованных градиентов VK, включая:

- `gradient_blue`, `gradient_purple`, `gradient_violet`;
- `gradient_pink`, `gradient_raspberry_pink`, `gradient_candy`;
- `gradient_twilight`, `gradient_unicorn`, `gradient_disco`, `gradient_retrowave`;
- сезонные и специальные варианты;
- отдельный `gradient_vk_video`.

Файл содержит цвета и угол градиента. Это подтверждает, что часть визуальных эффектов управляется JSON-ассетами, а не только Android color resources. Само наличие градиентов не означает, что их следует массово менять: нужно выяснить, какие экраны их читают.

## 5. Что переносим в YAGODKA

Целевая палитра YAGODKA остаётся отдельной от оригинальных VK ресурсов:

- База: `#0E0810`.
- Стеклянная поверхность: `rgba(255,255,255,0.035)`.
- Граница: `rgba(255,140,220,0.16)` (проектный токен).
- Акценты: `#FF4DB8 → #B03AE0 → #7A2BD9`.
- Сохраняются существующие токены, glow/backdrop и компоненты модуля `mod/yagodka-ui`.

Рекомендуемая граница интеграции:

1. Новые YAGODKA-экраны (Settings overview и Voice Studio) используют собственную Compose-тему YAGODKA.
2. Оригинальные VK-экраны, фрагменты, диалоги, плееры, навигация и сетевые механизмы остаются оригинальными.
3. Для точек входа YAGODKA используется отдельный host adapter / dispatcher, а не изменение маршрутизатора VK.
4. Если понадобится визуально адаптировать конкретный нативный VK-компонент, это делается адресно и после проверки его владельца, темы и состояний.
5. Не применять глобальную замену всех цветов, тем, drawable или ресурсов с похожими именами.

## 6. Ограничения и исключения

- Музыка и видео остаются оригинальными функциями VK и не переписываются.
- VK Clips не добавляется, не перенастраивается и не заменяется; существующие оригинальные элементы остаются нетронутыми.
- Не копируем proprietary-код, ресурсы или библиотеки сторонних APK.
- Не вмешиваемся в авторизацию, подпись, проверку целостности, доступы и сетевой стек оригинального VK.
- APK не изменялся, не переподписывался и не собирался в ходе этого этапа.

## 7. Вывод и следующий технический шаг

Ресурсная система VK 10.2 многослойная: темы, theme overlays, state-list цвета, drawable, responsive layouts и JSON-градиенты. Следовательно, безопасный перенос YAGODKA — не глобальная перекраска APK. На текущем этапе надёжная стратегия — оставить оригинальный VK визуально и функционально целым, а YAGODKA оформлять в собственных Compose-поверхностях с отдельными точками входа.

Следующий этап аудита перед любыми изменениями: разрешить ресурсные ID и родителей ключевых тем через `resources.arsc`, связать их с manifest и конкретными layout-компонентами, затем составить перечень адресных экранов, где возможно применение YAGODKA без изменения поведения VK.
