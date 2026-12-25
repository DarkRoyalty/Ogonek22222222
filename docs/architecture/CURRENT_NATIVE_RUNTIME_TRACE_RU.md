# Трассировка native runtime YAGODKA: аккаунты, сообщения, Long Poll

Проверяемая база: `main`. Документ описывает существующий Fast Messenger runtime; это не рекомендация переносить его старые auth-механизмы в новую архитектуру.

## 1. Хранение аккаунта

Файлы:

- `core/model/src/main/kotlin/dev/meloda/fast/model/database/AccountEntity.kt`
- `core/database/src/main/kotlin/dev/meloda/fast/database/dao/AccountDao.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepository.kt`
- `core/data/src/main/kotlin/dev/meloda/fast/data/db/AccountsRepositoryImpl.kt`
- `app/src/main/java/com/vknofeelings/app/data/FastMessengerSessionRestorer.kt`

Подтверждено:

- Room entity `AccountEntity` содержит поля `accessToken`, `fastToken`, `trustedHash`, `exchangeToken` как обычные поля сущности.
- DAO выбирает записи из таблицы `accounts`; repository напрямую делегирует DAO.
- Restorer копирует поля из записи в глобальный `UserConfig`.
- Интерфейс `AccountsRepository` предоставляет чтение списка, чтение по ID и запись списка; в этом интерфейсе нет операции создания/получения нового токена.

Важное ограничение аудита: в проверенных entity/DAO/repository-классах не видно шифрования полей. При этом класс построения Room database и конфигурация файла БД пока не найдены, поэтому нельзя делать окончательный вывод о шифровании всего файла БД. До проверки database builder следует считать хранение legacy credentials не прошедшим security review. Не переносить эту схему как целевое хранилище новых аккаунтов.

## 2. Нативные сообщения — фактические контракты

Цепочка:

`YagodkaNativeScreens.kt` → `ConvoUseCase` / `MessagesUseCase` → реализации use case → `ConvosRepository` / `MessagesRepository` → сервисы VK.

Подтверждённые операции `MessagesUseCase`:

- история и получение сообщений по ID;
- отправка текста/пересылки/вложений;
- отметка прочитанного;
- поиск вложений в истории;
- создание чата;
- закрепление/открепление;
- пометка важных сообщений;
- удаление;
- дополнительные операции доступны в repository interface, включая редактирование, получение участников чата и read peers.

Подтверждённая реализация:

- `MessagesUseCaseImpl.sendMessage()` делегирует в `MessagesRepository.send()`.
- `MessagesRepositoryImpl.send()` создаёт `MessagesSendRequest` и вызывает `messagesService.send(requestModel.map)`.
- `getHistory()` строит `MessagesGetHistoryRequest` и вызывает `messagesService.getHistory()`.
- `edit()` строит `MessagesEditRequest` и вызывает `messagesService.edit()`.
- `delete()` строит `MessagesDeleteRequest` и вызывает `messagesService.delete()`.
- `ConvosRepositoryImpl.getConvos()` вызывает `convosService.getConvos()`, преобразует результат и сохраняет локальный кэш диалогов/сообщений/профилей.

Это существующие методы текущего Fast Messenger runtime. На этом этапе новые VK API методы не добавляются. Наличие метода в интерфейсе не означает, что он вызывается из UI или гарантированно работает с текущими учётными данными: для каждого действия нужна проверка call site и реального ответа сервера.

## 3. Long Poll

Файл: `app/src/main/kotlin/dev/meloda/fast/service/longpolling/LongPollingService.kt`

Подтверждено:

- сервис получает `LongPollUseCase`, parser и events handler через Koin;
- при запуске создаёт polling job;
- проверяет `UserConfig.accessToken` и прекращает запуск с `NoAccessTokenException`, если токен пуст;
- затем получает server info и last updates, после чего обрабатывает обновления циклом;
- сервис запускается из `MainActivity` после успешного восстановления legacy account.

Следовательно, текущий Long Poll зависит от legacy глобального `UserConfig`, а не от account-scoped session abstraction. Это важная точка будущей миграции: нельзя просто добавить список аккаунтов, пока polling и repository layer читают глобальное состояние.

## 4. Архитектурное следствие

Существующий native messaging runtime — уже значительный функциональный слой. Его нужно сначала отделить от глобального владельца credentials, а не переписывать заново:

1. Описать интерфейс `SessionProvider` без привязки к `UserConfig`.
2. Найти все места чтения `UserConfig.accessToken`, `userId`, `fastToken`, `trustedHash`, `exchangeToken`.
3. Составить список сервисов, Long Poll и репозиториев, зависящих от глобального состояния.
4. Определить безопасный и официальный источник credentials для выбранной модели интеграции.
5. Только после этого проектировать account-scoped session context и переключение аккаунтов.

Не выполнять массовую замену `UserConfig` на новый менеджер токенов до полного списка call sites. Не использовать WebView cookies как замену legacy access token. Не включать обратно старый password/OAuth flow только потому, что его классы ещё присутствуют в репозитории.

## 5. Следующие проверки

- Найти database builder и проверить шифрование/backup policy legacy БД.
- Проверить все call sites `AccountsRepository.storeAccounts()` и удаление аккаунтов.
- Проверить реальные UI call sites для send/edit/delete/read/pin/attachments.
- Проверить все обращения к `UserConfig` во всех сетевых сервисах и Long Poll.
- Проверить обработку logout и смены аккаунта: остановка polling, очистка in-memory cache, сброс активного peer и данных пользователя.
