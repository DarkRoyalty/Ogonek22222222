package com.vknofeelings.app.data

data class FeedPost(val id: Long, val author: String, val handle: String, val time: String, val text: String, val likes: Int, val comments: Int, val isLiked: Boolean = false, val isSaved: Boolean = false)
data class ChatPreview(val id: Long, val title: String, val subtitle: String, val time: String, val unread: Int = 0)
enum class ClientSection(val title: String) { HOME("Главная"), FEED("Лента"), MESSAGES("Сообщения"), SERVICES("Сервисы"), PROFILE("Профиль"), SETTINGS("Настройки") }
