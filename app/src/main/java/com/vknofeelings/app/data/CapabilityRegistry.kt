package com.vknofeelings.app.data

/**
 * Runtime capability inventory for the native YAGODKA client.
 *
 * This registry deliberately distinguishes implemented local behavior from server/API access.
 * A screen existing is not evidence that its remote operations are available.
 */
enum class CapabilityStatus {
    AVAILABLE_NATIVE,
    AVAILABLE_LOCAL,
    FALLBACK_AVAILABLE,
    ACCESS_RESTRICTED,
    NOT_IMPLEMENTED,
    TEMPORARILY_UNAVAILABLE
}

enum class CapabilityArea {
    CORE, ACCOUNTS, PROFILE, FRIENDS, COMMUNITIES, FEED, MESSAGES,
    SEARCH, PHOTOS, STORIES, SETTINGS, PRIVACY, BACKUP, DOWNLOADS, MEDIA, VOICE, DIAGNOSTICS
}

data class Capability(
    val id: String,
    val title: String,
    val area: CapabilityArea,
    val status: CapabilityStatus,
    val implementation: String,
    val limitation: String? = null
)

object YagodkaCapabilityRegistry {
    /**
     * Conservative baseline from the current source/runtime audit.
     * Update a status only after verifying the actual end-to-end operation.
     */
    val all: List<Capability> = listOf(
        Capability("app_shell", "Нативная оболочка и навигация", CapabilityArea.CORE, CapabilityStatus.AVAILABLE_NATIVE, "Jetpack Compose root navigation"),
        Capability("diagnostics", "Диагностический журнал", CapabilityArea.DIAGNOSTICS, CapabilityStatus.AVAILABLE_LOCAL, "Локальный журнал, просмотр и экспорт"),
        Capability("vk_id", "Авторизация VK ID", CapabilityArea.ACCOUNTS, CapabilityStatus.AVAILABLE_NATIVE, "OAuth/PKCE и зашифрованное хранилище", "Нужно отдельно проверять выдачу API-доступа и восстановление старых сессий"),
        Capability("multi_account", "Мультиаккаунт и переключение", CapabilityArea.ACCOUNTS, CapabilityStatus.TEMPORARILY_UNAVAILABLE, "NativeAccountSessionManager и EncryptedSessionVault", "Требуется полная проверка изоляции данных и жизненного цикла аккаунта"),
        Capability("profile_users_get", "Данные профиля users.get", CapabilityArea.PROFILE, CapabilityStatus.AVAILABLE_NATIVE, "Существующий VK SDK use case", "Доступность зависит от выданных прав и валидной native-сессии"),
        Capability("friends_get", "Список друзей friends.get", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "Существующий FriendsUseCase", "Доступность зависит от VK API"),
        Capability("friends_online", "Друзья онлайн", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.get с order=online; отдельная нативная вкладка", "VK может возвращать только пользователей, видимость статуса которых разрешена настройками приватности"),
        Capability("friends_are_friends", "Статус дружбы и входящих/исходящих заявок", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.areFriends через FriendsUseCase", "Требуется пользовательский токен с правом friends"),
        Capability("friends_get_mutual", "Общие друзья двух профилей", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.getMutual через FriendsUseCase", "Результат ограничен приватностью профилей и доступом VK API"),
        Capability("friends_get_requests", "Входящие и исходящие заявки", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.getRequests через FriendsUseCase", "Требуется пользовательский токен с правом friends"),
        Capability("friends_add", "Добавление и принятие заявок", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.add через FriendsUseCase; нативные действия в рекомендациях и входящих заявках", "VK может вернуть отказ из-за ограничений аккаунта или приватности"),
        Capability("friends_delete", "Отклонение и отмена заявок", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.delete через FriendsUseCase; нативные действия для входящих и исходящих заявок", "Результат операции определяется статусом заявки на стороне VK"),
        Capability("friends_get_suggestions", "Рекомендации друзей", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "friends.getSuggestions через FriendsUseCase", "Рекомендации зависят от алгоритмов и доступности VK API"),
        Capability("users_followers", "Подписчики профиля", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "users.getFollowers через FriendsUseCase", "Состав профилей зависит от доступных полей и приватности VK"),
        Capability("users_search", "Поиск пользователей", CapabilityArea.SEARCH, CapabilityStatus.AVAILABLE_NATIVE, "users.search через UsersRepository; фильтры online, has_photo, sort, city и country; пагинация и переходы в профиль", "Результаты ограничены настройками приватности и доступом VK"),
        Capability("users_subscriptions", "Подписки пользователя", CapabilityArea.FRIENDS, CapabilityStatus.AVAILABLE_NATIVE, "users.getSubscriptions через UsersRepository", "Метод возвращает раздельные идентификаторы пользователей и сообществ; приватные данные не раскрываются"),
        Capability("groups_search", "Поиск сообществ", CapabilityArea.SEARCH, CapabilityStatus.AVAILABLE_NATIVE, "groups.search через GroupsUseCase", "Результаты зависят от доступности VK API"),
        Capability("groups_get_by_id", "Получение сообществ по ID или короткому имени", CapabilityArea.COMMUNITIES, CapabilityStatus.AVAILABLE_NATIVE, "groups.getById через GroupsUseCase", "Детали и дополнительные поля зависят от доступности VK API"),
        Capability("groups_members", "Участники сообщества", CapabilityArea.COMMUNITIES, CapabilityStatus.AVAILABLE_NATIVE, "groups.getMembers через GroupsUseCase; нативный предпросмотр первых 10 участников", "VK может ограничивать список по типу сообщества, правам и приватности"),
        Capability("groups_join", "Вступление в сообщества", CapabilityArea.COMMUNITIES, CapabilityStatus.AVAILABLE_NATIVE, "groups.join через GroupsUseCase; нативное действие в результатах поиска", "Закрытые сообщества могут требовать одобрения заявки"),
        Capability("groups_leave", "Выход из сообществ", CapabilityArea.COMMUNITIES, CapabilityStatus.AVAILABLE_NATIVE, "groups.leave через GroupsUseCase; нативное действие в результатах поиска", "Операция зависит от текущего статуса участия и ограничений VK"),
        Capability("groups_get", "Сообщества groups.get", CapabilityArea.COMMUNITIES, CapabilityStatus.AVAILABLE_NATIVE, "Существующий API/domain слой", "Нужна end-to-end проверка экрана и обработчика"),
        Capability("feed", "Лента VK", CapabilityArea.FEED, CapabilityStatus.FALLBACK_AVAILABLE, "Сохранённый официальный WebView fallback", "newsfeed.get ранее возвращал VK error 15 / 1133"),
        Capability("messages_list", "Список диалогов", CapabilityArea.MESSAGES, CapabilityStatus.FALLBACK_AVAILABLE, "Существующие native use cases и официальный WebView fallback", "Нативный API-доступ ранее отклонялся VK; экран и контракты сохраняются"),
        Capability("messages_chat", "Нативный экран переписки", CapabilityArea.MESSAGES, CapabilityStatus.NOT_IMPLEMENTED, "Существующие domain/use case механизмы", "Требуется закончить account-scoped data flow и проверить доступность операций"),
        Capability("messages_longpoll", "События сообщений / Long Poll", CapabilityArea.MESSAGES, CapabilityStatus.NOT_IMPLEMENTED, "Существующие LongPollUseCase и parser", "Требуется интеграция с активной сессией и тест reconnect"),
        Capability("communities_pages", "Страницы сообществ", CapabilityArea.COMMUNITIES, CapabilityStatus.FALLBACK_AVAILABLE, "Нативный API слой и сохранённый web fallback", "Нужно проверить полный пользовательский сценарий"),
        Capability("search", "Поиск VK", CapabilityArea.SEARCH, CapabilityStatus.FALLBACK_AVAILABLE, "Сохранённый web fallback", "Нативные операции не подтверждены текущим аудитом"),
        Capability("photos", "Фото и альбомы VK", CapabilityArea.PHOTOS, CapabilityStatus.FALLBACK_AVAILABLE, "Сохранённый web fallback", "photos.getAlbums ранее возвращал VK error 15"),
        Capability("stories", "Истории VK", CapabilityArea.STORIES, CapabilityStatus.NOT_IMPLEMENTED, "Локальные черновики историй", "Серверные stories операции не подтверждены"),
        Capability("settings", "Настройки приложения", CapabilityArea.SETTINGS, CapabilityStatus.AVAILABLE_LOCAL, "Локальные настройки YAGODKA"),
        Capability("themes", "Темы и персонализация", CapabilityArea.SETTINGS, CapabilityStatus.AVAILABLE_LOCAL, "Собственная тема и настройки интерфейса"),
        Capability("privacy_lock", "Локальная блокировка и приватность", CapabilityArea.PRIVACY, CapabilityStatus.AVAILABLE_LOCAL, "Системная биометрия и локальные режимы приватности"),
        Capability("backup", "Экспорт и восстановление настроек", CapabilityArea.BACKUP, CapabilityStatus.AVAILABLE_LOCAL, "Allow-listed локальный backup без credentials"),
        Capability("downloads", "Менеджер загрузок", CapabilityArea.DOWNLOADS, CapabilityStatus.NOT_IMPLEMENTED, "Требуется единая очередь и возобновление задач"),
        Capability("local_media", "Локальная медиатека и плеер", CapabilityArea.MEDIA, CapabilityStatus.AVAILABLE_LOCAL, "Локальные файлы и разрешённые источники"),
        Capability("voice_studio", "Voice Studio", CapabilityArea.VOICE, CapabilityStatus.AVAILABLE_LOCAL, "Локальная запись, предпрослушивание и экспорт"),
        Capability("video_remote", "Сетевые видео VK", CapabilityArea.MEDIA, CapabilityStatus.FALLBACK_AVAILABLE, "Раздел сохраняется как fallback", "Нативный сетевой источник/API не подтверждён; не добавлять обходные источники")
    )

    fun byArea(): Map<CapabilityArea, List<Capability>> = all.groupBy(Capability::area)

    fun count(status: CapabilityStatus): Int = all.count { it.status == status }
}
