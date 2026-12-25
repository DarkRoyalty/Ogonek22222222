package com.vknofeelings.app

import com.vknofeelings.app.ui.YagodkaPage
import com.vknofeelings.yagodka.runtime.FeatureAvailability
import com.vknofeelings.yagodka.runtime.FeatureCategory
import com.vknofeelings.yagodka.runtime.FeatureDescriptor
import com.vknofeelings.yagodka.runtime.FeatureRegistry

/**
 * Single inventory of YAGODKA-owned screens currently connected to navigation.
 *
 * This catalog describes availability; it does not own navigation, authentication,
 * VK requests, or screen callbacks. Music, video, and clips are intentionally
 * omitted from the original-client migration scope.
 */
object YagodkaFeatureCatalog {
    private val descriptors = listOf(
        FeatureDescriptor("screen.home", "Главная", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.feed", "Лента", FeatureCategory.FEED),
        FeatureDescriptor("screen.messages", "Сообщения", FeatureCategory.MESSAGING),
        FeatureDescriptor("screen.messages.web", "Сообщения VK", FeatureCategory.MESSAGING),
        FeatureDescriptor("screen.chat", "Переписка", FeatureCategory.MESSAGING),
        FeatureDescriptor("screen.profile", "Профиль", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.services", "Сервисы", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.communities", "Сообщества", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.communities.web", "Сообщества VK", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.friends", "Друзья", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.friends.web", "Друзья VK", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.photos", "Фотографии", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.voice", "Голосовое сообщение", FeatureCategory.VOICE),
        FeatureDescriptor("screen.settings", "Настройки", FeatureCategory.APPEARANCE),
        FeatureDescriptor("screen.search", "Поиск", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.notifications", "Уведомления", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.auth", "Подключение VK", FeatureCategory.PRIVACY),
        FeatureDescriptor("screen.auth.diagnostics", "Доступ и разрешения", FeatureCategory.DIAGNOSTICS),
        FeatureDescriptor("screen.wall", "Стена", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.bookmarks", "Закладки", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.gifts", "Подарки", FeatureCategory.PROFILE),
        FeatureDescriptor("screen.answers", "Ответы", FeatureCategory.NAVIGATION),
        FeatureDescriptor("screen.full-profile", "Полный профиль", FeatureCategory.PROFILE),
    )

    fun createRegistry(): FeatureRegistry = FeatureRegistry().apply {
        descriptors.forEach { register(it) }
    }

    fun isRegistered(registry: FeatureRegistry, page: YagodkaPage): Boolean =
        featureId(page)?.let(registry::find) != null

    fun featureId(page: YagodkaPage): String? = when (page) {
        YagodkaPage.HOME -> "screen.home"
        YagodkaPage.FEED -> "screen.feed"
        YagodkaPage.MESSAGES -> "screen.messages"
        YagodkaPage.MESSAGES_WEB -> "screen.messages.web"
        YagodkaPage.CHAT -> "screen.chat"
        YagodkaPage.PROFILE -> "screen.profile"
        YagodkaPage.SERVICES -> "screen.services"
        YagodkaPage.COMMUNITIES -> "screen.communities"
        YagodkaPage.COMMUNITIES_WEB -> "screen.communities.web"
        YagodkaPage.FRIENDS -> "screen.friends"
        YagodkaPage.FRIENDS_WEB -> "screen.friends.web"
        YagodkaPage.PHOTOS -> "screen.photos"
        YagodkaPage.VOICE -> "screen.voice"
        YagodkaPage.SETTINGS -> "screen.settings"
        YagodkaPage.SEARCH -> "screen.search"
        YagodkaPage.NOTIFICATIONS -> "screen.notifications"
        YagodkaPage.AUTH -> "screen.auth"
        YagodkaPage.AUTH_DIAGNOSTICS -> "screen.auth.diagnostics"
        YagodkaPage.WALL -> "screen.wall"
        YagodkaPage.BOOKMARKS -> "screen.bookmarks"
        YagodkaPage.GIFTS -> "screen.gifts"
        YagodkaPage.ANSWERS -> "screen.answers"
        YagodkaPage.FULL_PROFILE -> "screen.full-profile"
        YagodkaPage.MEDIA,
        YagodkaPage.MUSIC,
        YagodkaPage.VIDEO -> null
    }
}
