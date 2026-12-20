#!/usr/bin/env python3
"""Install an isolated Room cache for YAGODKA VK feed snapshots."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
base = root / "core/database/src/main/kotlin/dev/meloda/fast/database/yagodka"
base.mkdir(parents=True, exist_ok=True)

source = r'''package dev.meloda.fast.database.yagodka

import androidx.room.Dao
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Database
import androidx.room.RoomDatabase

@Entity(tableName = "feed_posts")
data class YagodkaFeedPostCacheEntity(
    @PrimaryKey val cacheKey: String,
    val ownerId: Long?,
    val postId: Long?,
    val authorName: String,
    val authorAvatarUrl: String?,
    val publishedAt: String,
    val text: String,
    val detail: String,
    val imageUrlsJson: String,
    val isLiked: Boolean,
    val likesCount: Int,
    val cachedAt: Long
)

@Dao
interface YagodkaFeedCacheDao {
    @Query("SELECT * FROM feed_posts ORDER BY cachedAt DESC")
    suspend fun getLatest(): List<YagodkaFeedPostCacheEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun replaceAll(posts: List<YagodkaFeedPostCacheEntity>)

    @Query("DELETE FROM feed_posts WHERE cachedAt < :olderThan")
    suspend fun deleteOlderThan(olderThan: Long)

    @Query("DELETE FROM feed_posts")
    suspend fun clear()
}

@Database(entities = [YagodkaFeedPostCacheEntity::class], version = 1, exportSchema = false)
abstract class YagodkaFeedDatabase : RoomDatabase() {
    abstract fun feedCacheDao(): YagodkaFeedCacheDao
}
'''
target = base / "YagodkaFeedCache.kt"
target.write_text(source, encoding="utf-8")

di = root / "core/database/src/main/kotlin/dev/meloda/fast/database/di/DatabaseModule.kt"
content = di.read_text(encoding="utf-8")
if "YagodkaFeedDatabase" not in content:
    anchor = "import dev.meloda.fast.database.CacheDatabase\n"
    if content.count(anchor) != 1:
        raise RuntimeError("DatabaseModule import anchor missing or ambiguous")
    content = content.replace(anchor, anchor + "import dev.meloda.fast.database.yagodka.YagodkaFeedDatabase\nimport dev.meloda.fast.database.yagodka.YagodkaFeedCacheDao\n", 1)
    anchor = "    single { get<CacheDatabase>().convoDao() }\n"
    if content.count(anchor) != 1:
        raise RuntimeError("DatabaseModule registration anchor missing or ambiguous")
    addition = anchor + '''
    // Separate feed cache database: feed schema changes never wipe message/conversation cache.
    single {
        Room.databaseBuilder(get(), YagodkaFeedDatabase::class.java, "yagodka-feed-cache")
            .fallbackToDestructiveMigration(true)
            .build()
    }
    single { get<YagodkaFeedDatabase>().feedCacheDao() }
'''
    content = content.replace(anchor, addition, 1)
    di.write_text(content, encoding="utf-8")

print("YAGODKA isolated Room feed cache and Koin binding generated.")
