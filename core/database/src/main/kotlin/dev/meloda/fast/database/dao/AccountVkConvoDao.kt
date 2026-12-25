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

    @Query("SELECT * FROM account_convos WHERE accountId = :accountId ORDER BY lastCmId DESC, id DESC LIMIT :limit OFFSET :offset")
    suspend fun getPage(accountId: Long, limit: Int, offset: Int): List<AccountVkConvoEntity>

    @Query("SELECT * FROM account_convos WHERE accountId = :accountId AND id IN (:ids)")
    suspend fun getByIds(accountId: Long, ids: List<Long>): List<AccountVkConvoEntity>

    @Query("UPDATE account_convos SET inReadCmId = :cmId, unreadCount = :unreadCount WHERE accountId = :accountId AND id = :peerId")
    suspend fun updateReadIncoming(accountId: Long, peerId: Long, cmId: Long, unreadCount: Int): Int

    @Query("UPDATE account_convos SET outReadCmId = :cmId, unreadCount = :unreadCount WHERE accountId = :accountId AND id = :peerId")
    suspend fun updateReadOutgoing(accountId: Long, peerId: Long, cmId: Long, unreadCount: Int): Int

    @Query("UPDATE account_convos SET isArchived = :archived WHERE accountId = :accountId AND id = :peerId")
    suspend fun updateArchived(accountId: Long, peerId: Long, archived: Boolean): Int

    @Query("UPDATE account_convos SET lastCmId = :cmId WHERE accountId = :accountId AND id = :peerId")
    suspend fun updateLastCmId(accountId: Long, peerId: Long, cmId: Long): Int

    @Query("UPDATE account_convos SET majorId = :majorId WHERE accountId = :accountId AND id = :peerId")
    suspend fun updateMajorId(accountId: Long, peerId: Long, majorId: Int): Int

    @Query("UPDATE account_convos SET minorId = :minorId WHERE accountId = :accountId AND id = :peerId")
    suspend fun updateMinorId(accountId: Long, peerId: Long, minorId: Int): Int

    @Query("DELETE FROM account_convos WHERE accountId = :accountId")
    suspend fun clearAccount(accountId: Long): Int
}
