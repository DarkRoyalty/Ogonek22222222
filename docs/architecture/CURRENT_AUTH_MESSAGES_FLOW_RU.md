# Текущие потоки авторизации и сообщений YAGODKA — аудит и этап внедрения

Дата проверки: 2026-12-25.  
База аудита: `main`; состояние внедрения: ветка `architecture/akane-inspired-yagodka`.

## 1. Краткий вывод

В текущем `main` существуют два независимых контура:

1. Официальный сайт VK внутри Android WebView — используется для входа и полноценных веб-страниц VK, включая сообщения.
2. Legacy Fast Messenger native runtime — умеет восстановить ранее сохранённую локальную запись аккаунта и затем использует `UserConfig` и существующие репозитории/UseCase для нативной истории диалогов и сообщений.

Эти контуры не объединены. WebView cookies не используются как токен нативного API. Текущий код не содержит активного получения нового native access token через VK ID в основном приложении.

## 2. Запуск и восстановление legacy аккаунта

Файл: `app/src/main/java/com/vknofeelings/app/MainActivity.kt`

- Корневой Compose-контейнер создаёт `FastMessengerSessionRestorer`.
- При старте вызывает `sessionRestorer.restore()`.
- При успешном восстановлении увеличивает `authRevision` и запускает `LongPollingService`.
- Признак legacy-сессии строится по непустому `UserConfig.accessToken`.

Файл: `app/src/main/java/com/vknofeelings/app/data/FastMessengerSessionRestorer.kt`

- Берёт `UserConfig.currentUserId`.
- Загружает соответствующую запись через `AccountsRepository.getAccountById()`.
- Копирует `accessToken`, `fastToken`, `trustedHash` и `exchangeToken` из записи в глобальный `UserConfig`.
- Не получает новый токен, не обновляет токен и не создаёт credentials.

Следствие: это восстановление ранее сохранённого legacy аккаунта, а не работающий самостоятельный OAuth login. По текущему потоку активируется одна запись, выбранная через `currentUserId`; полноценное переключение нескольких изолированных аккаунтов не подтверждено.

Legacy Room-колонки до миграции содержат credentials открытым текстом. На новой ветке добавлена миграция при восстановлении: encrypted write -> clear legacy Room columns. Если шифрование/сохранение не удалось, plaintext-строка не очищается, чтобы не потерять доступ.

## 3. Официальный WebView-вход

Файлы:

- `app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt`
- `app/src/main/java/com/vknofeelings/app/VkWebSessionManager.kt`

Подтверждённое поведение:

- Экран загружает `https://vk.com/login` или переданный URL VK.
- Разрешены только HTTPS-хосты `vk.com` / `*.vk.com` и `vk.ru` / `*.vk.ru`.
- JavaScript и DOM storage включены; доступ к file/content отключён, mixed content запрещён, Safe Browsing включён.
- `VkWebSessionManager` настраивает CookieManager, выполняет flush и при явном выходе удаляет cookies и WebStorage.
- Код не читает значения cookies и не передаёт их в native API.
- Текст интерфейса прямо предупреждает, что веб-сессия не является OAuth-токеном и не даёт нативный доступ к VK API.

Замечание для отдельного security review: `setAcceptThirdPartyCookies(webView, true)` включён. Это не означает утечку сессии, но настройку следует отдельно оценить по необходимости и совместимости.

## 4. Сообщения: два разных сценария

### 4.1 Встроенные веб-сообщения

Файл: `app/src/main/java/com/vknofeelings/app/MainActivity.kt`

- `YagodkaPage.MESSAGES` открывает `VkWebLoginScreen` с `https://vk.com/im`.
- Ветка `MESSAGES_WEB` открывает тот же официальный сайт с параметром выбранного peer.
- Экран размещён внутри Compose-контента общего `Scaffold`; нижняя навигация показывается для корневой вкладки `MESSAGES`.
- WebView живёт в собственном контуре cookies и не выдаёт токены для native runtime.

### 4.2 Нативная история диалогов и чата

Файл: `app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt`

- Список диалогов получает `ConvoUseCase` через Koin и вызывает `getConvos(count=50, offset=0, filter=ALL)`.
- Экран требует непустой `UserConfig.accessToken`.
- Нативный чат получает `MessagesUseCase` и загружает историю выбранного peer.
- При ошибке предусмотрен переход к официальным сообщениям WebView.
- Нативный профиль также проверяет legacy access token, но полноценный профиль открывает через официальный сайт.

Извлечённый фрагмент экрана чата в этой проверке не использовался для подтверждения отправки сообщений. Отправка, вложения, редактирование, удаление, реакции, поиск и обновление непрочитанного требуют отдельной трассировки конкретных use-case и repository call sites.

## 5. Модуль авторизации

Файлы:

- `settings.gradle.kts` — `:feature:auth` включён как Gradle-модуль.
- `app/build.gradle.kts` — прямой `implementation(projects.feature.auth)` отсутствует.
- `app/src/main/kotlin/dev/meloda/fast/common/di/ApplicationModule.kt` — в список подключаемых Koin-модулей auth-модуль не включён; присутствует комментарий, что legacy Fast Messenger password/OAuth login намеренно не устанавливается.
- `feature/auth/build.gradle.kts` — модуль всё ещё содержит поля локальной конфигурации `sdkPackage`, `sdkFingerprint` и `debugToken`.

Вывод: наличие `:feature:auth` в settings не доказывает, что его экран/логика входит в приложение. На текущем уровне подтверждено отсутствие прямой зависимости app и включения auth Koin module. Сам модуль нужно отдельно проверить на остаточный код и секреты, прежде чем решать, удалять его, изолировать или перепроектировать.

## 6. Предварительная карта владельцев

| Зона | Текущий владелец | Статус |
|---|---|---|
| Web login | `VkWebLoginScreen` | Активен как официальный сайт в WebView |
| Web session | Android WebView + `VkWebSessionManager` | Отдельная сессия; cookie values не читаются |
| Legacy account restore | `FastMessengerSessionRestorer` | Только восстановление локально сохранённой записи |
| Legacy account persistence | `AccountsRepository` / Fast Messenger DB | Требуется трассировка реализации |
| Native conversation list | `ConvoUseCase` | Вызывает существующий native data path |
| Native message history | `MessagesUseCase` | Вызывает существующий native data path |
| Long Poll startup | `LongPollingService` | Запускается после успешного legacy restore |
| Native auth UI module | `:feature:auth` | Не подключён напрямую к app и Koin по проверенным файлам |

## 7. Что проверять следующим

1. Найти все места записи и удаления аккаунтов: `AccountsRepository`, DAO, Room entity, account manager, logout.
2. Проследить от `ConvoUseCase` и `MessagesUseCase` до Retrofit/service и зафиксировать реальные методы/параметры, не добавляя новых VK API методов.
3. Проверить отправку сообщения и вложений, чтобы понять, что действительно работает с текущим legacy token.
4. Проследить `LongPollingService`: запуск, остановку, повторное подключение и привязку к текущему аккаунту.
5. Отдельно изучить не подключённый `:feature:auth` на остаточные debug token/client identity и решить его судьбу после аудита.

Ветка `architecture/akane-inspired-yagodka` уже содержит первый этап: encrypted per-account vault и очистку plaintext legacy-полей после успешного переноса; также Long Poll больше не повторяет запуск бесконечно при отсутствии native credentials. Следующие обязательные этапы: заменить глобальный `UserConfig` на account-scoped session context в interceptor/repositories/Long Poll, реализовать официальный поддерживаемый native sign-in flow, связать вход/выход/переключение аккаунтов с session lifecycle и завершить трассировку send/history/attachments/events. WebView cookies не переносятся в native runtime; текущий рабочий путь сообщений не заменяется до завершения интеграции и проверок.


## Этап 2 — единый жизненный цикл native account

В ветке `architecture/akane-inspired-yagodka` добавлен `NativeAccountSessionManager`:
- восстановление активной сессии при старте;
- переключение на выбранный account ID;
- остановка Long Poll до смены активного аккаунта и повторный запуск после успешного восстановления;
- безопасный откат к предыдущему аккаунту, если выбранный аккаунт не удалось восстановить;
- logout с отдельным выбором: оставить зашифрованные credentials для последующего входа или удалить их из vault;
- очистка общих кэшей диалогов, сообщений, пользователей и групп на границе аккаунтов.

`LongPollingService` теперь проверяет наличие сессии через `FastMessengerSessionProvider`, который читает токен из vault активного account ID. При этом сетевые запросы уже используют тот же provider через `AccessTokenInterceptor`; проверка Long Poll и реальная авторизация API больше не читают токен из разных источников.

### Ограничения этапа 2

- `UserConfig` ещё остаётся compatibility-слоем для user ID и части старых presentation/domain call sites. Полное удаление глобального состояния требует дальнейшего перевода этих call sites на account-scoped контекст.
- Room-кэши пока физически общие, а не partitioned по account ID. Поэтому они очищаются при переключении и logout, чтобы не показывать сообщения одного аккаунта в другом. Следующий этап — добавить account ID в ключи/запросы кэшей и миграцию БД, сохранив раздельные данные.
- Вход через VK WebView остаётся отдельной web-сессией. Native sign-in не активирован: VK ID credentials не подменяют Fast Messenger token. Следующий auth-этап должен использовать поддерживаемый VK OAuth/API flow и соответствующие scopes, без password-grant и извлечения WebView cookies.
- Текущие методы MessagesRepository/ConvosRepository и их API-контракты сохранены; этот этап меняет session lifecycle и изоляцию локального кэша, а не добавляет новые VK API методы.


## 8. Ограничение VK API: отказ 15 / подкод 1133

Зафиксировано со слов пользователя: при обращении к закрытым для приложения функциям VK возникает ошибка **15, подкод 1133**. Это нельзя трактовать как временный сетевой сбой и нельзя пытаться «лечить» повторными запросами, сменой App ID, подменой типа клиента или переносом WebView cookies в API.

Что подтверждено исходниками:
- VkErrorCode.ACCESS_DENIED соответствует коду 15.
- RestApiError сейчас хранит только error_code и error_msg; отдельного поля для подкода в этой модели нет.
- Нативные ConvoUseCase / MessagesUseCase вызывают существующий API transport. Наличие реализаций не доказывает, что VK разрешает их вызывать для конкретного приложения/аккаунта.

Точное значение подкода 1133 по текущим исходникам не установлено. Не приписывать ему неподтверждённую семантику и не отбрасывать его при диагностике, если он присутствует в фактическом ответе.

Практическое правило:
1. Не добавлять новые VK API методы для обхода отказа.
2. Не обещать, что нативный Messages API заработает после обычного VK ID входа: VK ID identity token и legacy API access token не взаимозаменяемы автоматически.
3. Сохранять существующий нативный путь как опциональный только там, где он реально разрешён и проверен.
4. Для переписки при отказе API использовать официальный интерфейс VK внутри контейнера YAGODKA как отдельный web-путь. Его cookies остаются только в WebView и не передаются в нативный transport.
5. Если WebView не может продолжить безопасный redirect или страница не загрузилась, показывать пользователю явную диагностику и повтор, а не пустой/чёрный экран.

Ветка architecture/akane-inspired-yagodka: в VkWebLoginScreen добавлена обработка блокируемых redirect, main-frame load errors и HTTP errors с видимым состоянием восстановления. Это исправляет отсутствие обратной связи при неудачной загрузке, но само по себе не превращает WebView-сессию в нативную API-сессию и не решает ограничение 15/1133.

## Этап 3 — проверка официального VK ID OAuth 2.1

Дата проверки: 2026-12-25. Проверены текущие исходники ветки и официальные материалы VK ID.

### 3.1 Что подтверждено

- В app/build.gradle.kts нет зависимости com.vk.id:vkid; в settings.gradle.kts нет репозитория VK ID Nexus.
- В активном MainActivity нет запуска VK ID SDK. Старые feature/auth поля sdkPackage, sdkFingerprint, debugToken не являются интеграцией VK ID.
- Официальный Android SDK VK ID существует: VKCOM/vkid-android-sdk. Его README описывает VKID.instance.authorize(...), получение AccessToken в callback и refreshToken(...). README требует app ID и защищённый ключ из кабинета подключения VK ID; значения должны поступать из локальной конфигурации и не попадать в Git.
- Официальная документация One Tap описывает callback onAuth с AccessToken, предназначенным для работы с VK API. Следовательно, VK ID SDK — реальный современный кандидат для выдачи новой нативной API-сессии; это не преобразование WebView cookies.
- Официальный vk-api-schema для messages.getConversations указывает допустимые типы токенов user и group. Это подтверждает тип токена, но само по себе не подтверждает, что конкретное приложение/токен получит разрешение на личные сообщения.

### 3.2 Что пока НЕ подтверждено

- Не подтверждено, что приложение, зарегистрированное в текущем кабинете VK ID, может запросить право, достаточное для messages.getConversations и Long Poll.
- Не подтверждено, что VK ID OAuth 2.1 выдаёт этому приложению именно тот профиль/тип пользовательского токена, который VK допускает для личных сообщений.
- Ошибка 15 / подкод 1133, сообщённая пользователем для текущего доступа, не исчезнет автоматически от замены механизма хранения или формата токена.
- Успешный users.get не является доказательством доступа к Messages API.

### 3.3 Следующий безопасный технический шаг

1. Получить из кабинета VK ID параметры приложения: app ID, redirect host/scheme и наличие защищённого ключа. Секреты не отправлять в чат и не коммитить; использовать локальную конфигурацию сборки.
2. Проверить в кабинете список доступных и одобренных прав/сценариев для приложения. Если права на личные сообщения отсутствуют, остановиться на этом выводе — не подменять тип приложения, App ID или клиент.
3. Только после подтверждения конфигурации подключить официальный com.vk.id:vkid через официальный Maven-репозиторий VK, реализовать пользовательский sign-in и безопасное сохранение выданного AccessToken в существующий per-account vault.
4. На добровольно авторизованной тестовой учётной записи проверить сначала уже используемый users.get, затем уже существующие в проекте messages.getConversations и messages.getLongPollServer. Не добавлять новые VK API методы.
5. Если Messages API отклоняет официальный токен, сохранить диагностический код/подкод без токена и оставить официальный WebView единственным рабочим UI сообщений.

### 3.4 Зафиксированные границы

- Не читать, не экспортировать и не конвертировать WebView cookies.
- Не включать обратно password grant / Silent Token.
- Не использовать чужие App ID, подмену package/fingerprint/client type, приватные endpoints или извлечение credentials.
- Не удалять и не менять текущий WebView-путь сообщений до успешной проверки нативной авторизации.
- Не добавлять VK ID dependency или placeholder-секреты в сборку до проверки регистрации приложения и разрешений.

### 3.5 Официальные источники

- VK ID Android SDK: https://github.com/VKCOM/vkid-android-sdk
- VK ID Android SDK API docs / One Tap: https://vkcom.github.io/vkid-android-sdk/
- VK ID Web SDK (OAuth 2.1, app ID и пример конфигурации): https://github.com/VKCOM/vkid-web-sdk
- VK API schema для messages: https://github.com/VKCOM/vk-api-schema/blob/master/messages/methods.json

Итог: современный официальный путь получения нативного токена существует через VK ID SDK. Доступ к личным сообщениям для конкретного приложения этим фактом не гарантирован. Следующий блокер — конфигурация приложения и доступные в кабинете права, а не отсутствие старой сессии.

## Уточнение аудита — действующее приложение VK ID и ошибка 1133

Предыдущий раздел 3 не учитывал уже переданные пользователем параметры нового приложения и фактическую диагностику. Исправление:

- Старое приложение 54943948 удалено и не используется.
- Действующее приложение VK ID: client/app ID 54994063.
- Android package: com.vknofeelings.app.debug (release package: com.vknofeelings.app).
- Redirect URI: vk54994063://vk.ru/blank.html.
- Authorization endpoint: https://id.vk.ru/authorize.
- Token endpoint: https://id.vk.ru/oauth2/auth.
- Используется OAuth 2.1 / PKCE: response_type=code, state, code_challenge, code_challenge_method=S256.
- Пользователь ранее подтвердил, что access token и refresh token получаются и сохраняются; VK user ID и device ID также сохранены. VK ID не возвращает список API scopes в доступной диагностике.
- Проверки уже выполнялись: users.get, friends.get и groups.get успешны. newsfeed.get возвращает VK error 15, VK_SUBCODE=1133; messages.getConversations, messages.getLongPollServer и photos.getAlbums также отклоняются с VK 15. messages.getHistory не проверялся, так как не был указан peer_id.

### Корректная интерпретация

Это не проблема отсутствующего приложения и не проблема отсутствия OAuth-токена. Текущий токен действителен для части API, но VK отказывает конкретным методам по правам/доступности для текущего типа авторизации или приложения. Код 1133 в имеющейся диагностике описан как method permission denied / method cannot be called with current scopes.

Отсутствие параметра scope в PKCE authorize URL само по себе не доказывает причину отказа. Нельзя предполагать, что добавление произвольного legacy scope откроет методы Messages API: наборы разрешений VK ID и доступность методов VK API не следует считать взаимозаменяемыми.

### Обновлённый следующий шаг

1. Не создавать новое приложение и не просить пользователя повторно присылать app ID / redirect URI.
2. Проверить реализацию текущего PKCE authorization и обмена code на token в исходниках, затем сопоставить её с официальной документацией VK ID.
3. Проверить официальные правила доступа к каждому уже используемому методу и выяснить, существует ли поддерживаемый тип приложения/разрешение, который VK выдаёт через VK ID для личных сообщений.
4. Не менять client ID, package, redirect URI и не добавлять scope наугад. Не подменять тип клиента и не обходить ограничения.
5. Если VK подтверждает, что VK ID не выдаёт права на эти методы для данного приложения, зафиксировать ограничение как платформенное; WebView остаётся штатным путём сообщений.

Итог: задача теперь не «создать VK ID приложение», а выяснить, можно ли официально получить нужные права для уже существующего приложения 54994063. Предыдущий вывод о том, что активной VK ID авторизации нет, был некорректен: отсутствие зависимости от Android SDK VK ID не означает отсутствия собственной реализации OAuth 2.1 / PKCE.
