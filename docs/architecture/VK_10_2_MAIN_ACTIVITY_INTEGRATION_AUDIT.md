# VK 10.2 — проверка MainActivity и реальной точки подключения YAGODKA

## Результат

Проверка сопоставила три независимых объекта:

1. Оригинальный APK VK 10.2 из библиотеки.
2. Исходный проект `DarkRoyalty/Ogonek22222222` в `main`.
3. Существующий контракт `core/vk-host-compat` и Activities YAGODKA.

**Вывод: точка входа VK найдена, но действующего подключения YAGODKA к оригинальному VK в репозитории пока нет.** Не следует считать существующий host adapter уже встроенным в VK.

## 1. Оригинальный APK — факты из AndroidManifest.xml

- Package: `com.vkontakte.android`.
- Version: `10.2`, versionCode `62837`.
- Application: `com.vkontakte.android.VKApplication`.
- Application theme resource: `@0x7f1507b7`.
- Launcher/main Activity: `com.vkontakte.android.MainActivity`.
- Main Activity theme: `@0x7f15039f`.
- Main Activity: `exported=true`, `launchMode=1` (singleTop).
- У приложения также есть множество alias-Activity, направленных на ту же MainActivity.

Это подтверждает исходный запуск VK через его собственный Application и MainActivity. Тему MainActivity нельзя подменять глобально ради добавления двух YAGODKA-поверхностей.

## 2. Что уже есть в YAGODKA

### Host contract

`core/vk-host-compat/.../YagodkaVkHostPort.kt` определяет узкий порт:

- `loadVisibleConversations()`;
- `onVoiceStudioResult(result)`;
- `onYagodkaSettingsCategorySelected(categoryId)`;
- `onOpenOriginalVkSettings()`.

`YagodkaHostMenu` описывает два пункта: YAGODKA и Voice Studio. `YagodkaHostMenuDispatcher` маршрутизирует их в соответствующие callbacks.

### Activity Result adapter

`YagodkaVkHostAdapter.register(activity, host)` регистрирует два Activity Result launcher:

- `VoiceStudioContract`;
- `YagodkaSettingsContract`.

Результат Voice Studio содержит URI записи и идентификатор выбранного диалога. Контракт не передаёт токены, cookies или данные авторизации.

### YAGODKA Activities

- `VoiceStudioActivity` объявлена `exported=false`.
- `YagodkaSettingsActivity` объявлена `exported=false`.
- Обе используют собственные YAGODKA Compose-поверхности.

Это корректная основа для same-package интеграции, но сами Activities не добавляют пункты в VK drawer и не получают события VK автоматически.

## 3. Проверка фактического подключения в проекте

В текущем `app/src/main/AndroidManifest.xml` launcher Activity — `.MainActivity`, а Application — `dev.meloda.fast.common.AppGlobal`. В текущем `app/build.gradle.kts` applicationId — `com.vknofeelings.app`.

Исходник `app/.../MainActivity.kt` устанавливает собственный Compose root через `setContent { ... YagodkaRoot() }`. Это Activity приложения YAGODKA NEXT, а не `com.vkontakte.android.MainActivity`.

Приложение подключает `projects.core.vkHostCompat`, а модуль host-compat зависит от Voice Studio и YAGODKA UI. Но поиск по репозиторию не обнаружил вызова `YagodkaVkHostAdapter.register(...)`. Следовательно:

- host adapter пока является библиотечным контрактом;
- он не зарегистрирован в launcher Activity YAGODKA;
- тем более он не зарегистрирован в оригинальной VK MainActivity;
- наличие зависимостей Gradle само по себе не создаёт пункты меню и не перехватывает нажатия VK.

## 4. Что уже известно о VK drawer

Предыдущий статический анализ подтвердил:

- VK создаёт собственный `MenuListView` и собственный RecyclerView adapter;
- adapter использует фиксированный набор ViewHolder типов;
- click callback передаёт ID пункта в собственный VK route resolver;
- route resolver отправляет destination в оригинальный host navigation.

Таким образом, добавление XML menu item без согласованного row model, holder и click dispatch не создаёт рабочую YAGODKA-команду. Переиспользовать существующий VK route ID для YAGODKA также нельзя: это направит событие в штатный маршрутизатор VK.

## 5. Практическая точка интеграции

Целевая последовательность для легитимной интеграции в производный APK:

1. В производном APK присутствуют YAGODKA Activities и FileProvider с корректными same-package authorities.
2. В host lifecycle регистрируются Activity Result contracts до перехода Activity в STARTED.
3. Host menu получает два отдельных YAGODKA entry identifiers.
4. Обработчик этих двух идентификаторов вызывает adapter; все остальные пункты продолжают идти в оригинальный VK dispatcher без изменений.
5. Возврат Voice Studio передаёт только content URI и conversation ID в штатный composer bridge. Само фактическое прикрепление записи требует реализации host callback и проверки URI grant.
6. VK settings открываются оригинальным callback; YAGODKA settings не подменяют штатные настройки.
7. Проверяются Back stack, поворот экрана, восстановление процесса, отмена Activity Result и очистка bridge при уничтожении host.

## 6. Что блокирует следующий шаг

В репозитории нет исходного кода VK `MainActivity`, VK `MenuListView` или VK route resolver. Оригинальный APK содержит их скомпилированные реализации. Также не обнаружен публичный/documented VK extension point, который позволял бы зарегистрировать сторонние menu items.

Поэтому текущими исходниками проекта нельзя честно выполнить прямое подключение к оригинальному VK. Для такого шага потребуется отдельная, законная и воспроизводимая процедура сборки производного APK с явным bytecode/resource integration и тестами совместимости. Нельзя объявлять её выполненной только потому, что host adapter компилируется как AAR.

## 7. Что сохраняем неизменным

- VK authentication, account/session storage, network stack и оригинальные API.
- VK MainActivity и оригинальная навигация, кроме отдельно проверенных YAGODKA entry callbacks.
- Все оригинальные экраны, системные диалоги и настройки.
- Музыку и видео.
- Убрать только пункт `menu_clips` из левого меню отдельным resource-only патчем; не менять DEX-классы, маршруты, deep links и прочие точки входа Клипов.
- Оригинальный signer и проверку целостности не подменять; производный APK должен иметь собственную идентичность и подпись.

## 8. Статус

- APK прочитан и проверен статически.
- Исходный APK не модифицировался.
- APK VK с YAGODKA не собран.
- Реальный host callback в VK не подключён.
- В `main` зафиксирован только этот отчёт; runtime-поведение не менялось.
