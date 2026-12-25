package dev.meloda.fast.database.di.migration

import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

/**
 * Creates account-owned copies of the legacy cache tables.
 * Existing shared tables remain untouched so an upgrade cannot guess ownership
 * of historical rows or silently attribute them to the currently logged-in user.
 */
val migrationFrom13To14 = object : Migration(13, 14) {
    override fun migrate(db: SupportSQLiteDatabase) {
        db.execSQL("""
            CREATE TABLE IF NOT EXISTS account_convos (
                accountId INTEGER NOT NULL, id INTEGER NOT NULL, localId INTEGER NOT NULL,
                ownerId INTEGER, title TEXT, photo50 TEXT, photo100 TEXT, photo200 TEXT,
                isPhantom INTEGER NOT NULL, lastCmId INTEGER NOT NULL, inReadCmId INTEGER NOT NULL,
                outReadCmId INTEGER NOT NULL, inRead INTEGER NOT NULL, outRead INTEGER NOT NULL,
                lastMessageId INTEGER, unreadCount INTEGER NOT NULL, membersCount INTEGER,
                canChangePin INTEGER NOT NULL, canChangeInfo INTEGER NOT NULL,
                majorId INTEGER NOT NULL, minorId INTEGER NOT NULL, pinnedMessageId INTEGER,
                peerType TEXT NOT NULL, isArchived INTEGER NOT NULL,
                PRIMARY KEY(accountId, id)
            )
        """.trimIndent())
        db.execSQL("""
            CREATE TABLE IF NOT EXISTS account_messages (
                accountId INTEGER NOT NULL, id INTEGER NOT NULL, cmId INTEGER NOT NULL,
                text TEXT, isOut INTEGER NOT NULL, peerId INTEGER NOT NULL, fromId INTEGER NOT NULL,
                date INTEGER NOT NULL, randomId INTEGER NOT NULL, action TEXT, actionMemberId INTEGER,
                actionText TEXT, actionCmId INTEGER, actionMessage TEXT, updateTime INTEGER,
                isImportant INTEGER NOT NULL, forwardIds TEXT, attachments TEXT, replyMessageId INTEGER,
                geoType TEXT, pinnedAt INTEGER, isPinned INTEGER NOT NULL, isDeleted INTEGER NOT NULL,
                isSpam INTEGER NOT NULL, PRIMARY KEY(accountId, id)
            )
        """.trimIndent())
        db.execSQL("""
            CREATE TABLE IF NOT EXISTS account_users (
                accountId INTEGER NOT NULL, id INTEGER NOT NULL, firstName TEXT NOT NULL,
                lastName TEXT NOT NULL, isOnline INTEGER NOT NULL, isOnlineMobile INTEGER NOT NULL,
                onlineAppId INTEGER, lastSeen INTEGER, lastSeenStatus TEXT, birthday TEXT,
                photo50 TEXT, photo100 TEXT, photo200 TEXT, photo400Orig TEXT,
                PRIMARY KEY(accountId, id)
            )
        """.trimIndent())
        db.execSQL("""
            CREATE TABLE IF NOT EXISTS account_groups (
                accountId INTEGER NOT NULL, id INTEGER NOT NULL, name TEXT NOT NULL,
                screenName TEXT NOT NULL, photo50 TEXT, photo100 TEXT, photo200 TEXT,
                membersCount INTEGER, PRIMARY KEY(accountId, id)
            )
        """.trimIndent())
        db.execSQL("CREATE INDEX IF NOT EXISTS index_account_convos_accountId ON account_convos(accountId)")
        db.execSQL("CREATE INDEX IF NOT EXISTS index_account_messages_accountId_peerId ON account_messages(accountId, peerId)")
        db.execSQL("CREATE INDEX IF NOT EXISTS index_account_users_accountId ON account_users(accountId)")
        db.execSQL("CREATE INDEX IF NOT EXISTS index_account_groups_accountId ON account_groups(accountId)")
    }
}
