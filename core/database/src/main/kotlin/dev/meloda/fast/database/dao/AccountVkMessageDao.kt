package dev.meloda.fast.database.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import dev.meloda.fast.model.database.AccountVkMessageEntity

@Dao
interface AccountVkMessageDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(values: List<AccountVkMessageEntity>)

    @Query("SELECT * FROM account_messages WHERE accountId = :accountId AND peerId = :peerId AND isDeleted = 0 AND isSpam = 0 ORDER BY date DESC")
    suspend fun getHistory(accountId: Long, peerId: Long): List<AccountVkMessageEntity>

    @Query("SELECT * FROM account_messages WHERE accountId = :accountId AND peerId = :peerId AND isDeleted = 0 AND isSpam = 0 ORDER BY date DESC LIMIT :limit OFFSET :offset")
    suspend fun getHistoryPage(accountId: Long, peerId: Long, limit: Int, offset: Int): List<AccountVkMessageEntity>

    @Query("SELECT * FROM account_messages WHERE accountId = :accountId AND id IN (:ids)")
    suspend fun getByIds(accountId: Long, ids: List<Long>): List<AccountVkMessageEntity>

    @Query("DELETE FROM account_messages WHERE accountId = :accountId")
    suspend fun clearAccount(accountId: Long): Int
}
