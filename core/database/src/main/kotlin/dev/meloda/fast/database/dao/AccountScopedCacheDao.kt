package dev.meloda.fast.database.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import dev.meloda.fast.model.database.AccountScopedCacheEntity

@Dao
interface AccountScopedCacheDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(value: AccountScopedCacheEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(values: List<AccountScopedCacheEntity>)

    @Query("SELECT * FROM account_scoped_cache WHERE accountId = :accountId AND namespace = :namespace ORDER BY updatedAtMillis DESC")
    suspend fun getNamespace(accountId: Long, namespace: String): List<AccountScopedCacheEntity>

    @Query("SELECT * FROM account_scoped_cache WHERE accountId = :accountId AND namespace = :namespace AND entityKey = :entityKey LIMIT 1")
    suspend fun get(accountId: Long, namespace: String, entityKey: String): AccountScopedCacheEntity?

    @Query("DELETE FROM account_scoped_cache WHERE accountId = :accountId")
    suspend fun clearAccount(accountId: Long): Int

    @Query("DELETE FROM account_scoped_cache WHERE accountId = :accountId AND namespace = :namespace")
    suspend fun clearNamespace(accountId: Long, namespace: String): Int
}
