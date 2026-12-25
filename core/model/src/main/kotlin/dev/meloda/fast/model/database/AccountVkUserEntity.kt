package dev.meloda.fast.model.database

import androidx.room.Entity

@Entity(tableName = "account_users", primaryKeys = ["accountId", "id"])
data class AccountVkUserEntity(
    val accountId: Long,
    val id: Long,
    val firstName: String,
    val lastName: String,
    val isOnline: Boolean,
    val isOnlineMobile: Boolean,
    val onlineAppId: Long?,
    val lastSeen: Int?,
    val lastSeenStatus: String?,
    val birthday: String?,
    val photo50: String?,
    val photo100: String?,
    val photo200: String?,
    val photo400Orig: String?
)
