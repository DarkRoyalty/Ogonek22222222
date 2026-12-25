package dev.meloda.fast.model.database

import androidx.room.Entity

/**
 * Account-partitioned cache envelope.
 *
 * The payload is opaque JSON owned by a feature repository. Composite identity
 * prevents records from different VK accounts from overwriting one another.
 */
@Entity(
    tableName = "account_scoped_cache",
    primaryKeys = ["accountId", "namespace", "entityKey"]
)
data class AccountScopedCacheEntity(
    val accountId: Long,
    val namespace: String,
    val entityKey: String,
    val payload: String,
    val updatedAtMillis: Long
)
