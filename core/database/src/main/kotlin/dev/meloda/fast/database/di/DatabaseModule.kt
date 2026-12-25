package dev.meloda.fast.database.di

import androidx.room.Room
import dev.meloda.fast.database.AccountsDatabase
import dev.meloda.fast.database.CacheDatabase
import dev.meloda.fast.database.di.migration.migrationFrom2To3
import dev.meloda.fast.database.di.migration.migrationFrom12To13
import dev.meloda.fast.database.di.migration.migrationFrom13To14
import org.koin.core.scope.Scope
import org.koin.dsl.module

val databaseModule = module {
    single {
        Room.databaseBuilder(get(), AccountsDatabase::class.java, "accounts")
            .addMigrations(migrationFrom2To3)
            .build()
    }
    single { get<AccountsDatabase>().accountDao() }

    single {
        Room.databaseBuilder(get(), CacheDatabase::class.java, "cache")
            .addMigrations(migrationFrom12To13, migrationFrom13To14)
            .fallbackToDestructiveMigration(true)
            .build()
    }
    single { cacheDB().userDao() }
    single { cacheDB().groupDao() }
    single { cacheDB().messageDao() }
    single { cacheDB().convoDao() }
    single { cacheDB().accountScopedCacheDao() }
    single { cacheDB().accountVkConvoDao() }
    single { cacheDB().accountVkMessageDao() }
    single { cacheDB().accountVkUserDao() }
    single { cacheDB().accountVkGroupDao() }
}

private fun Scope.cacheDB(): CacheDatabase = get()
