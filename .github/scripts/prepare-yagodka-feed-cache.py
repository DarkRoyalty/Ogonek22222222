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
    val filterKey: String,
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
abstract class YagodkaFeedCacheDao {
    @Query("SELECT * FROM feed_posts WHERE filterKey = :filterKey ORDER BY cachedAt DESC")
    abstract suspend fun getLatest(filterKey: String): List<YagodkaFeedPostCacheEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    abstract suspend fun insertAll(posts: List<YagodkaFeedPostCacheEntity>)

    @Query("DELETE FROM feed_posts WHERE cachedAt < :olderThan")
    abstract suspend fun deleteOlderThan(olderThan: Long)

    @Query("DELETE FROM feed_posts")
    abstract suspend fun clear()

    @androidx.room.Transaction
    open suspend fun replaceSnapshot(posts: List<YagodkaFeedPostCacheEntity>) {
        clear()
        insertAll(posts)
    }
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
    anchor = "    single { cacheDB().convoDao() }\n"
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


repository = root / "core/data/src/main/kotlin/dev/meloda/fast/data/api/yagodka/YagodkaFeedCacheRepository.kt"
repository.parent.mkdir(parents=True, exist_ok=True)
repository.write_text("package dev.meloda.fast.data.api.yagodka\n\nimport dev.meloda.fast.database.yagodka.YagodkaFeedCacheDao\nimport dev.meloda.fast.database.yagodka.YagodkaFeedPostCacheEntity\n\nclass YagodkaFeedCacheRepository(\n    private val cacheDao: YagodkaFeedCacheDao\n) {\n    suspend fun getSnapshot(filterKey: String): List<YagodkaFeedPostCacheEntity> = cacheDao.getLatest(filterKey)\n\n    suspend fun replaceSnapshot(posts: List<YagodkaFeedPostCacheEntity>) {\n        cacheDao.replaceSnapshot(posts)\n    }\n\n    suspend fun pruneOlderThan(timestampMillis: Long) {\n        cacheDao.deleteOlderThan(timestampMillis)\n    }\n}\n", encoding="utf-8")

data_module = root / "core/data/src/main/kotlin/dev/meloda/fast/data/di/DataModule.kt"
content = data_module.read_text(encoding="utf-8")
if "YagodkaFeedCacheRepository" not in content:
    import_anchor = "import dev.meloda.fast.data.AccessTokenInterceptor\n"
    if content.count(import_anchor) != 1:
        raise RuntimeError("DataModule repository import anchor missing or ambiguous")
    content = content.replace(import_anchor, import_anchor + "import dev.meloda.fast.data.api.yagodka.YagodkaFeedCacheRepository\n", 1)
    bind_anchor = "    singleOf(::FriendsRepositoryImpl) bind FriendsRepository::class\n"
    if content.count(bind_anchor) != 1:
        raise RuntimeError("DataModule repository registration anchor missing or ambiguous")
    content = content.replace(bind_anchor, bind_anchor + "    singleOf(::YagodkaFeedCacheRepository)\n", 1)
    data_module.write_text(content, encoding="utf-8")


feed_repository = r'''package dev.meloda.fast.data.api.yagodka

import com.slack.eithernet.successOrElse
import dev.meloda.fast.database.yagodka.YagodkaFeedPostCacheEntity
import dev.meloda.fast.network.service.newsfeed.NewsfeedService

class YagodkaFeedRepository(
    private val service: NewsfeedService,
    private val cache: YagodkaFeedCacheRepository
) {
    suspend fun fetchFeed(filterKey: String, cursor: String? = null): Map<String, Any?> {
        val params = mutableMapOf(
            "count" to "30",
            "filters" to filterKey,
            "extended" to "1",
            "fields" to "photo_100"
        )
        if (!cursor.isNullOrBlank()) params["start_from"] = cursor
        return service.getNewsfeed(params)
            .successOrElse { throw IllegalStateException(it.toString()) }
            .requireResponse()
    }

    suspend fun fetchSubscriptionsFeed(filterKey: String, cursor: String? = null): Map<String, Any?> {
        val groups = service.getCommunities(
            mapOf("extended" to "1", "count" to "1000", "fields" to "photo_100")
        ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
        val groupSourceIds = (groups["items"] as? List<*>).orEmpty().mapNotNull { item ->
            val id = ((item as? Map<*, *>)?.get("id") as? Number)?.toLong()
            id?.let { "-$it" }
        }
        val friends = service.getFriends(mapOf("count" to "1000", "order" to "hints"))
            .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
        val friendSourceIds = (friends["items"] as? List<*>).orEmpty()
            .mapNotNull { (it as? Number)?.toLong()?.toString() }
        val sourceIds = (friendSourceIds + groupSourceIds).distinct()
        if (sourceIds.isEmpty()) return mapOf("items" to emptyList<Map<String, Any?>>())
        val params = mutableMapOf(
            "count" to "30",
            "filters" to filterKey,
            "source_ids" to sourceIds.joinToString(","),
            "extended" to "1",
            "fields" to "photo_100"
        )
        if (!cursor.isNullOrBlank()) params["start_from"] = cursor
        return service.getNewsfeed(params)
            .successOrElse { throw IllegalStateException(it.toString()) }
            .requireResponse()
    }

    suspend fun getCachedSnapshot(filterKey: String): List<YagodkaFeedPostCacheEntity> =
        cache.getSnapshot(filterKey)

    suspend fun replaceCachedSnapshot(posts: List<YagodkaFeedPostCacheEntity>) {
        cache.replaceSnapshot(posts)
    }
}
'''
feed_repository_path = root / "core/data/src/main/kotlin/dev/meloda/fast/data/api/yagodka/YagodkaFeedRepository.kt"
feed_repository_path.parent.mkdir(parents=True, exist_ok=True)
feed_repository_path.write_text(feed_repository, encoding="utf-8")

if "YagodkaFeedRepository" not in content:
    import_anchor = "import dev.meloda.fast.data.api.yagodka.YagodkaFeedCacheRepository\n"
    if content.count(import_anchor) != 1:
        raise RuntimeError("DataModule feed repository import anchor missing or ambiguous")
    content = content.replace(import_anchor, import_anchor + "import dev.meloda.fast.data.api.yagodka.YagodkaFeedRepository\n", 1)
    bind_anchor = "    singleOf(::YagodkaFeedCacheRepository)\n"
    if content.count(bind_anchor) != 1:
        raise RuntimeError("DataModule feed repository registration anchor missing or ambiguous")
    content = content.replace(bind_anchor, bind_anchor + "    singleOf(::YagodkaFeedRepository)\n", 1)
    data_module.write_text(content, encoding="utf-8")

print("YAGODKA isolated Room feed cache, API repository and Koin bindings generated.")
