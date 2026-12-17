package com.vknofeelings.app.data

/**
 * Data boundary for the client. Replace this demo implementation with a real
 * backend repository when the service API is ready. No VK connection is faked.
 */
interface NoFeelingsRepository {
    fun getFeed(): List<FeedPost>
    fun getChats(): List<ChatPreview>
}

class DemoNoFeelingsRepository : NoFeelingsRepository {
    override fun getFeed() = listOf(
        FeedPost(1, "No Feelings", "@nofeelings", "сейчас", "Добро пожаловать в VK No Feelings. Новый клиент создаётся с нуля: собственный интерфейс, навигация и независимая архитектура.", 128, 14),
        FeedPost(2, "Разработка", "@nofeelings_dev", "12 минут назад", "Первый этап — обновлённая оболочка приложения. Следом подключим серверную синхронизацию и реальные источники данных.", 42, 6),
        FeedPost(3, "Сообщество", "@community", "вчера", "Здесь появятся публикации, обсуждения и обновления. Сейчас показаны демонстрационные материалы.", 87, 9)
    )
    override fun getChats() = listOf(
        ChatPreview(1, "Избранное", "Заметки и сохранённые сообщения", "12:40"),
        ChatPreview(2, "Команда", "Макет нового клиента готовится", "Вчера", 2),
        ChatPreview(3, "Друзья", "До скорой встречи!", "Пн")
    )
}
