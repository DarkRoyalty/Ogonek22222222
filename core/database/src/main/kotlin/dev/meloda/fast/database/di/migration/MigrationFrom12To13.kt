package dev.meloda.fast.database.di.migration

import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

/**
 * Adds an isolated cache store without touching legacy shared cache tables.
 * Existing cached rows are retained; feature repositories can migrate them
 * lazily once their owning account is known.
 */
val migrationFrom12To13 = object : Migration(12, 13) {
    override fun migrate(db: SupportSQLiteDatabase) {
        db.execSQL(
            """
            CREATE TABLE IF NOT EXISTS account_scoped_cache (
                accountId INTEGER NOT NULL,
                namespace TEXT NOT NULL,
                entityKey TEXT NOT NULL,
                payload TEXT NOT NULL,
                updatedAtMillis INTEGER NOT NULL,
                PRIMARY KEY(accountId, namespace, entityKey)
            )
            """.trimIndent()
        )
        db.execSQL(
            "CREATE INDEX IF NOT EXISTS index_account_scoped_cache_accountId_namespace " +
                "ON account_scoped_cache(accountId, namespace)"
        )
    }
}
