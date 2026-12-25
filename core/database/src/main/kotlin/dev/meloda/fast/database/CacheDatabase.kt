package dev.meloda.fast.database

import androidx.room.Database
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import dev.meloda.fast.database.dao.AccountScopedCacheDao
import dev.meloda.fast.database.dao.AccountVkConvoDao
import dev.meloda.fast.database.dao.AccountVkMessageDao
import dev.meloda.fast.database.dao.AccountVkUserDao
import dev.meloda.fast.database.dao.AccountVkGroupDao
import dev.meloda.fast.database.dao.ConvoDao
import dev.meloda.fast.database.dao.GroupDao
import dev.meloda.fast.database.dao.MessageDao
import dev.meloda.fast.database.dao.UserDao
import dev.meloda.fast.database.typeconverters.Converters
import dev.meloda.fast.model.database.AccountScopedCacheEntity
import dev.meloda.fast.model.database.AccountVkConvoEntity
import dev.meloda.fast.model.database.AccountVkMessageEntity
import dev.meloda.fast.model.database.AccountVkUserEntity
import dev.meloda.fast.model.database.AccountVkGroupEntity
import dev.meloda.fast.model.database.VkConvoEntity
import dev.meloda.fast.model.database.VkGroupEntity
import dev.meloda.fast.model.database.VkMessageEntity
import dev.meloda.fast.model.database.VkUserEntity

@Database(
    entities = [
        VkUserEntity::class,
        VkGroupEntity::class,
        VkMessageEntity::class,
        VkConvoEntity::class,
        AccountScopedCacheEntity::class,
        AccountVkConvoEntity::class,
        AccountVkMessageEntity::class,
        AccountVkUserEntity::class,
        AccountVkGroupEntity::class
    ],

    version = 14
)
@TypeConverters(Converters::class)
abstract class CacheDatabase : RoomDatabase() {
    abstract fun userDao(): UserDao
    abstract fun groupDao(): GroupDao
    abstract fun messageDao(): MessageDao
    abstract fun convoDao(): ConvoDao
    abstract fun accountScopedCacheDao(): AccountScopedCacheDao
    abstract fun accountVkConvoDao(): AccountVkConvoDao
    abstract fun accountVkMessageDao(): AccountVkMessageDao
    abstract fun accountVkUserDao(): AccountVkUserDao
    abstract fun accountVkGroupDao(): AccountVkGroupDao
}
