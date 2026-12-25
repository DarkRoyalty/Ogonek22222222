package dev.meloda.fast.database.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import dev.meloda.fast.model.database.AccountVkConvoEntity

@Dao
interface AccountVkConvoDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(values: List<AccountVkConvoEntity>)

    @Query("SELECT * FROM account_convos WHERE accountId = :accountId ORDER BY id DESC")
    suspend fun getAll(accountId: Long): List<AccountVkConvoEntity>

    @Query("SELECT * FROM account_convos WHERE accountId = :accountId ORDER BY id DESC LIMIT :limit OFFSET :offset")
    suspend fun getPage(accountId: Long, limit: Int, offset: Int): List<AccountVkConvoEntity>

    @Query("SELECT * FROM account_convos WHERE accountId = :accountId AND id IN (:ids)")
    suspend fun getByIds(accountId: Long, ids: List<Long>): List<AccountVkConvoEntity>

    @Query("DELETE FROM account_convos WHERE accountId = :accountId")
    suspend fun clearAccount(accountId: Long): Int
}
