package dev.meloda.fast.model.database

import androidx.room.Entity

@Entity(tableName = "account_messages", primaryKeys = ["accountId", "id"])
data class AccountVkMessageEntity(
    val accountId: Long,
    val id: Long,
    val cmId: Long,
    val text: String?,
    val isOut: Boolean,
    val peerId: Long,
    val fromId: Long,
    val date: Int,
    val randomId: Long,
    val action: String?,
    val actionMemberId: Long?,
    val actionText: String?,
    val actionCmId: Long?,
    val actionMessage: String?,
    val updateTime: Int?,
    val isImportant: Boolean,
    val forwardIds: List<Long>?,
    val attachments: List<String>?,
    val replyMessageId: Long?,
    val geoType: String?,
    val pinnedAt: Int?,
    val isPinned: Boolean,
    val isDeleted: Boolean,
    val isSpam: Boolean
)
