package dev.meloda.fast.database.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import dev.meloda.fast.model.database.AccountVkGroupEntity

@Dao
interface AccountVkGroupDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(values: List<AccountVkGroupEntity>)

    @Query("SELECT * FROM account_groups WHERE accountId = :accountId AND id IN (:ids)")
    suspend fun getByIds(accountId: Long, ids: List<Long>): List<AccountVkGroupEntity>

    @Query("DELETE FROM account_groups WHERE accountId = :accountId")
    suspend fun clearAccount(accountId: Long): Int
}
