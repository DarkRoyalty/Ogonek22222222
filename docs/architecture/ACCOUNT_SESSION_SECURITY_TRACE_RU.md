# Углублённая трассировка аккаунтов и сетевой сессии YAGODKA

Проверяемая база: `main` репозитория `DarkRoyalty/Ogonek22222222`.  
Дата: 2026-12-25.  
Это source-level аудит. Runtime-код в этом коммите не меняется.

## 1. Исправление прежней неоднозначности

В репозитории есть документ `docs/FAST_MESSENGER_SESSION_AUDIT.md`, в котором описан другой/более ранний вариант launcher flow с `VkIdLoginScreen`, `VkAuthManager` и `VkSessionStore`. При проверке актуального дерева `main` эти классы и такой launcher-путь не подтверждаются.

Текущий проверенный `app/src/main/java/com/vknofeelings/app/MainActivity.kt`:
- создаёт YAGODKA Compose shell;
- инжектирует `FastMessengerSessionRestorer`;
- при старте вызывает `restore()`;
- при успешном восстановлении запускает `LongPollingService`;
- открывает официальный VK WebView для входа, ленты и вкладки сообщений;
- показывает нативные экраны диалогов/чата только при наличии legacy `UserConfig.accessToken`.

Поэтому при дальнейших решениях ориентироваться на текущий код и этот аудит, а старый документ считать историческим описанием, требующим отдельного обновления. Не считать, что в актуальном launcher уже существует VK ID OAuth login.

## 2. Два независимых контура

### 2.1 Официальный WebView

Файлы:
- `app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt`
- `app/src/main/java/com/vknofeelings/app/VkWebSessionManager.kt`

Подтверждено:
- WebView открывает только HTTPS URL с хостами `vk.com`, `*.vk.com`, `vk.ru`, `*.vk.ru`.
- JavaScript и DOM storage включены; file/content access выключены; mixed content запрещён; Safe Browsing включён.
- Android CookieManager хранит веб-сессию; приложение вызывает `flush()`, но не читает значения cookies.
- Logout удаляет cookies и WebStorage, затем очищает историю и кэш WebView.
- UI сообщает, что веб-сессия не является OAuth-токеном и не даёт нативный API-доступ.
- Third-party cookies разрешены через `setAcceptThirdPartyCookies(webView, true)`; требуется отдельная оценка необходимости.

WebView session не должна передаваться в Fast Messenger, native API или новый account manager.

### 2.2 Legacy Fast Messenger native runtime

Файлы:
- `app/src/main/java/com/vknofeelings/app/data/FastMessengerSessionRestorer.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/UserConfig.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/FastMessengerSessionProvider.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/AccessTokenInterceptor.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/di/DataModule.kt`
- `app/src/main/kotlin/dev/meloda/fast/service/longpolling/LongPollingService.kt`

Поток:
1. `MainActivity` вызывает `FastMessengerSessionRestorer.restore()`.
2. Restorer читает `UserConfig.currentUserId`.
3. Загружает запись через `AccountsRepository.getAccountById()`.
4. Копирует credential-поля записи в глобальный `UserConfig`.
5. Возвращает `true`; launcher запускает `LongPollingService`.
6. `UserConfigFastMessengerSessionProvider` отдаёт legacy token в `AccessTokenInterceptor`.
7. Interceptor добавляет token только для `api.vk.ru` и `api.vk.com`, не для CDN/upload/сторонних хостов.

Restorer не получает, не обновляет и не производит credentials. Это восстановление ранее сохранённой записи.

## 3. Хранение аккаунтов: подтверждённый риск

Файлы:
- `core/database/src/main/kotlin/dev/meloda/fast/database/AccountsDatabase.kt`
- `core/database/src/main/kotlin/dev/meloda/fast/database/di/DatabaseModule.kt`
- `core/database/src/main/kotlin/dev/meloda/fast/database/dao/AccountDao.kt`
- `core/model/src/main/kotlin/dev/meloda/fast/model/database/AccountEntity.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepositoryImpl.kt`

Подтверждено:
- БД `accounts` создаётся обычным `Room.databaseBuilder(..., "accounts")`.
- В builder не подключены SQLCipher, encrypted database driver или другой слой шифрования.
- `AccountEntity` хранит `accessToken`, `fastToken`, `trustedHash`, `exchangeToken` отдельными строковыми полями.
- DAO читает строки таблицы напрямую.
- `currentUserId` сохраняется через `AppSettings`; сами credential-поля лежат в Room row.
- В manifest указано `android:allowBackup="false"`.

Следствие: legacy account DB не является подходящим шаблоном для нового безопасного account vault. При этом не следует делать вывод о содержимом конкретного пользовательского устройства или состоянии уже установленных БД по одному исходному коду.

## 4. Глобальный UserConfig — основной блокер мультиаккаунта

`UserConfig` — singleton с изменяемыми полями:
- `currentUserId` — персистится через AppSettings;
- `userId`, `accessToken`, `fastToken`, `trustedHash`, `exchangeToken` — глобальное состояние процесса.

`FastMessengerSessionProvider` читает только `UserConfig.accessToken`. Поэтому даже при добавлении нескольких строк в Room все сетевые вызовы и polling продолжат видеть один глобальный token.

Отдельно обнаружено: `UserConfig.clear()` очищает `currentUserId`, `accessToken`, `fastToken`, `userId`, но не обнуляет `trustedHash` и `exchangeToken`. Это подтверждённый дефект очистки in-memory состояния. Исправлять его следует вместе с проверкой logout call sites и тестом, чтобы не оставить несогласованное состояние.

## 5. Long Poll lifecycle

`LongPollingService`:
- запускается из YAGODKA launcher после успешного восстановления legacy account;
- проверяет `UserConfig.accessToken` перед получением Long Poll server info;
- при ошибках выставляет состояние Exception и планирует повторный запуск через 5 секунд;
- `onDestroy()` переводит состояние в Stopped и отменяет общий SupervisorJob;
- повторный `onStartCommand` с `startId > 1` возвращает `START_STICKY`.

Архитектурный риск: polling не получает явный account/session ID и не привязан к scoped session. Переключение аккаунта нельзя реализовать только заменой `currentUserId`: надо остановить текущий polling, сбросить его job/state, сменить session context и запустить polling уже для выбранного контекста. Нужно также проверить обработку `NoAccessTokenException`: текущий общий error handler планирует retry и для этой ошибки.

## 6. Состояние старых auth-механизмов

- `core/data/.../api/auth/AuthRepositoryImpl.kt` содержит исторические вызовы анонимного токена и silent-token exchange.
- `core/data/.../api/oauth/OAuthRepositoryImpl.kt` содержит password-grant реализацию с legacy client identity/secret.
- `feature/auth/.../LoginViewModel.kt` содержит старый UI/flow.
- В актуальном `core/data/di/DataModule.kt` явно указано, что legacy OAuth/Auth repositories не регистрируются.
- В актуальном `app/.../ApplicationModule.kt` явно указано, что legacy Fast Messenger password/OAuth login не устанавливается.
- `app/build.gradle.kts` не включает `:feature:auth` как app dependency.
- NetworkModule всё ещё создаёт AuthService/OAuthService, но наличие Retrofit service не делает старый login flow подключённым.

Эти старые механизмы не включать обратно. Не использовать password grant, встроенный секрет, silent token exchange, извлечение cookies или внутренние/private endpoint как способ восстановления доступа.

## 7. Что уже можно переиспользовать

Функциональный native messaging слой существует отдельно от auth acquisition:
- `ConvosRepository` / `ConvosRepositoryImpl`;
- `MessagesRepository` / `MessagesRepositoryImpl`;
- `ConvoUseCase` / `ConvoUseCaseImpl`;
- `MessagesUseCase` / `MessagesUseCaseImpl`;
- `LongPollUseCase` и event parser/handler;
- feature modules `:feature:convos` и `:feature:messageshistory`.

Они могут быть сохранены как функциональный код, но их credential/session dependency необходимо отвязать от глобального legacy `UserConfig` только после полной трассировки всех потребителей. VK ID token нельзя подставлять в Fast Messenger token type. WebView cookies также не являются альтернативой.

## 8. Безопасный план первого кодового изменения

Перед реализацией:
1. Составить полный список чтений/записей `UserConfig` и `AccountsRepository` в app/core/feature modules.
2. Найти все места запуска/остановки `LongPollingService`, logout и очистки сессии.
3. Проверить, вызывается ли `AccountsRepository.storeAccounts()` в текущем launcher flow; не считать Room account row активно создаваемой только потому, что DAO поддерживает insert.
4. Определить официальный поддерживаемый механизм входа для целевой интеграционной модели. Если native API access не предоставляется, оставить native API недоступным и WebView независимым.
5. Спроектировать интерфейс `SessionContext` без методов получения/подмены credentials; не создавать его так, чтобы он принимал произвольный VK ID token.
6. Добавить тесты изоляции аккаунтов и polling lifecycle до миграции данных.

Первый кодовый patch после трассировки должен быть узким: централизованная очистка legacy in-memory state + управляемая остановка polling на logout, если call-site review подтвердит ожидаемое поведение. Не внедрять мультиаккаунт и не менять сетевые методы в том же patch.

## 9. Статус

- Проверены: текущий launcher, WebView screen/session manager, restorer, UserConfig, session provider, interceptor, account entity/DAO/database builder, DataModule, ApplicationModule, NetworkModule, LongPollingService, Messages/Convos use cases.
- Не проверено исчерпывающе: все call sites UserConfig во всех 290 Kotlin-файлах, все записи/удаления аккаунтов, все logout handlers, runtime-поведение на устройстве.
- Код приложения не менялся в этом аудите.
