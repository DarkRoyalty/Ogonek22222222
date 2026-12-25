package dev.meloda.fast.database.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import dev.meloda.fast.model.database.AccountVkUserEntity

@Dao
interface AccountVkUserDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(values: List<AccountVkUserEntity>)

    @Query("SELECT * FROM account_users WHERE accountId = :accountId AND id IN (:ids)")
    suspend fun getByIds(accountId: Long, ids: List<Long>): List<AccountVkUserEntity>

    @Query("DELETE FROM account_users WHERE accountId = :accountId")
    suspend fun clearAccount(accountId: Long): Int
}
