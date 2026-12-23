package dev.meloda.fast.model.database

import androidx.room.Entity
import androidx.room.PrimaryKey
import dev.meloda.fast.model.AccountDto

@Entity(tableName = "accounts")
data class AccountEntity(
    @PrimaryKey(autoGenerate = false)
    val userId: Long,
    val accessToken: String,
    val fastToken: String?,
    val trustedHash: String?,
    val exchangeToken: String?
) {
    fun mapToDto(): AccountDto = AccountDto(
        userId = userId,
        accessToken = accessToken,
        fastToken = fastToken,
        trustedHash = trustedHash,
        exchangeToken = exchangeToken
    )
}
