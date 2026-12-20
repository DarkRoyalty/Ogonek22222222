package com.vknofeelings.app.data

/**
 * Data boundary for real VK-backed content.
 * Until VK authorization and API synchronization are available, collections stay empty.
 * This repository intentionally contains no sample accounts, chats, or feed posts.
 */
interface NoFeelingsRepository {
    fun getFeed(): List<FeedPost>
    fun getChats(): List<ChatPreview>
}

class EmptyNoFeelingsRepository : NoFeelingsRepository {
    override fun getFeed(): List<FeedPost> = emptyList()
    override fun getChats(): List<ChatPreview> = emptyList()
}
