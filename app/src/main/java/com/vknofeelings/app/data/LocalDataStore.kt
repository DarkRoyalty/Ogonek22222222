package com.vknofeelings.app.data

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

data class LocalMessage(val id: Long, val chatId: Long, val text: String, val mine: Boolean, val time: String)
data class LocalFile(val id: Long, val uri: String, val name: String, val mimeType: String, val addedAt: Long)

class LocalDataStore(context: Context) : SQLiteOpenHelper(context, "nofeelings_local.db", null, 1) {
    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE posts(id INTEGER PRIMARY KEY, author TEXT NOT NULL, handle TEXT NOT NULL, time TEXT NOT NULL, body TEXT NOT NULL, likes INTEGER NOT NULL, comments INTEGER NOT NULL, liked INTEGER NOT NULL, saved INTEGER NOT NULL)")
        db.execSQL("CREATE TABLE messages(id INTEGER PRIMARY KEY, chat_id INTEGER NOT NULL, body TEXT NOT NULL, mine INTEGER NOT NULL, time TEXT NOT NULL)")
        db.execSQL("CREATE TABLE files(id INTEGER PRIMARY KEY AUTOINCREMENT, uri TEXT NOT NULL UNIQUE, name TEXT NOT NULL, mime TEXT NOT NULL, added_at INTEGER NOT NULL)")
        seed(db)
    }

    private fun seed(db: SQLiteDatabase) {
        val posts = listOf(
            FeedPost(1, "No Feelings", "@nofeelings", "сейчас", "Добро пожаловать в VK No Feelings. Это автономный клиентский режим.", 128, 14),
            FeedPost(2, "Разработка", "@nofeelings_dev", "12 минут назад", "Локальные публикации и переписки теперь сохраняются на устройстве.", 42, 6),
            FeedPost(3, "Сообщество", "@community", "вчера", "Демонстрационные материалы. Подключение VK будет отдельным этапом.", 87, 9)
        )
        posts.forEach { insertPost(db, it) }
    }

    private fun insertPost(db: SQLiteDatabase, post: FeedPost) {
        val v = ContentValues().apply {
            put("id", post.id); put("author", post.author); put("handle", post.handle)
            put("time", post.time); put("body", post.text); put("likes", post.likes)
            put("comments", post.comments); put("liked", if (post.isLiked) 1 else 0)
            put("saved", if (post.isSaved) 1 else 0)
        }
        db.insertWithOnConflict("posts", null, v, SQLiteDatabase.CONFLICT_REPLACE)
    }

    @Synchronized fun getPosts(): List<FeedPost> {
        val result = mutableListOf<FeedPost>()
        readableDatabase.rawQuery("SELECT * FROM posts ORDER BY id DESC", null).use { c ->
            while (c.moveToNext()) result += FeedPost(c.getLong(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4), c.getInt(5), c.getInt(6), c.getInt(7) == 1, c.getInt(8) == 1)
        }
        return result
    }

    @Synchronized fun addPost(text: String) {
        val id = System.currentTimeMillis()
        insertPost(writableDatabase, FeedPost(id, "Гостевой профиль", "@guest", "только что", text, 0, 0))
    }

    @Synchronized fun toggleLike(id: Long) {
        writableDatabase.execSQL("UPDATE posts SET liked=1-liked, likes=likes + CASE liked WHEN 0 THEN 1 ELSE -1 END WHERE id=?", arrayOf(id))
    }

    @Synchronized fun toggleSaved(id: Long) {
        writableDatabase.execSQL("UPDATE posts SET saved=1-saved WHERE id=?", arrayOf(id))
    }

    @Synchronized fun getMessages(chatId: Long): List<LocalMessage> {
        val result = mutableListOf<LocalMessage>()
        readableDatabase.rawQuery("SELECT id,chat_id,body,mine,time FROM messages WHERE chat_id=? ORDER BY id", arrayOf(chatId.toString())).use { c ->
            while (c.moveToNext()) result += LocalMessage(c.getLong(0), c.getLong(1), c.getString(2), c.getInt(3) == 1, c.getString(4))
        }
        if (result.isEmpty()) {
            addMessage(chatId, "Это локальная переписка VK No Feelings.", false)
            return getMessages(chatId)
        }
        return result
    }

    @Synchronized fun addMessage(chatId: Long, text: String, mine: Boolean) {
        val v = ContentValues().apply {
            put("id", System.currentTimeMillis()); put("chat_id", chatId); put("body", text)
            put("mine", if (mine) 1 else 0); put("time", "сейчас")
        }
        writableDatabase.insert("messages", null, v)
    }

    @Synchronized fun addFile(uri: String, name: String, mime: String) {
        val v = ContentValues().apply { put("uri", uri); put("name", name); put("mime", mime); put("added_at", System.currentTimeMillis()) }
        writableDatabase.insertWithOnConflict("files", null, v, SQLiteDatabase.CONFLICT_IGNORE)
    }

    @Synchronized fun getFiles(): List<LocalFile> {
        val result = mutableListOf<LocalFile>()
        readableDatabase.rawQuery("SELECT id,uri,name,mime,added_at FROM files ORDER BY added_at DESC", null).use { c ->
            while (c.moveToNext()) result += LocalFile(c.getLong(0), c.getString(1), c.getString(2), c.getString(3), c.getLong(4))
        }
        return result
    }

    @Synchronized fun deleteFile(id: Long) { writableDatabase.delete("files", "id=?", arrayOf(id.toString())) }
    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) = Unit
}