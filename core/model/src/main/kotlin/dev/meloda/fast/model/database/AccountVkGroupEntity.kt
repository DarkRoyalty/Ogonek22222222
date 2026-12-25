package dev.meloda.fast.model.database

import androidx.room.Entity

@Entity(tableName = "account_groups", primaryKeys = ["accountId", "id"])
data class AccountVkGroupEntity(
    val accountId: Long,
    val id: Long,
    val name: String,
    val screenName: String,
    val photo50: String?,
    val photo100: String?,
    val photo200: String?,
    val membersCount: Int?
)
