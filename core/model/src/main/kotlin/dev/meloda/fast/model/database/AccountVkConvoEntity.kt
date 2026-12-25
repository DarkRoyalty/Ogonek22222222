package dev.meloda.fast.model.database

import androidx.room.Entity

@Entity(tableName = "account_convos", primaryKeys = ["accountId", "id"])
data class AccountVkConvoEntity(
    val accountId: Long,
    val id: Long,
    val localId: Long,
    val ownerId: Long?,
    val title: String?,
    val photo50: String?,
    val photo100: String?,
    val photo200: String?,
    val isPhantom: Boolean,
    val lastCmId: Long,
    val inReadCmId: Long,
    val outReadCmId: Long,
    val inRead: Long,
    val outRead: Long,
    val lastMessageId: Long?,
    val unreadCount: Int,
    val membersCount: Int?,
    val canChangePin: Boolean,
    val canChangeInfo: Boolean,
    val majorId: Int,
    val minorId: Int,
    val pinnedMessageId: Long?,
    val peerType: String,
    val isArchived: Boolean
)
