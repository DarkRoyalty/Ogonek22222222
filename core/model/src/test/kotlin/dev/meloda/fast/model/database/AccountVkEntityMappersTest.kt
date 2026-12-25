package dev.meloda.fast.model.database

import dev.meloda.fast.model.api.domain.OnlineStatus
import dev.meloda.fast.model.api.domain.VkUser
import org.junit.Assert.assertEquals
import org.junit.Test

class AccountVkEntityMappersTest {
    @Test
    fun identicalVkUserIdsAreStoredUnderSeparateAccountKeys() {
        val user = VkUser(
            id = 77L,
            firstName = "Test",
            lastName = "User",
            onlineStatus = OnlineStatus.Offline,
            photo50 = null,
            photo100 = null,
            photo200 = null,
            photo400Orig = null,
            lastSeen = null,
            lastSeenStatus = null,
            birthday = null
        )

        val firstAccount = user.asAccountEntity(1001L)
        val secondAccount = user.asAccountEntity(2002L)

        assertEquals(77L, firstAccount.id)
        assertEquals(77L, secondAccount.id)
        assertEquals(1001L, firstAccount.accountId)
        assertEquals(2002L, secondAccount.accountId)
    }

    @Test(expected = IllegalArgumentException::class)
    fun accountOwnedMapperRejectsMissingAccountIdentity() {
        val user = VkUser(
            id = 77L,
            firstName = "Test",
            lastName = "User",
            onlineStatus = OnlineStatus.Offline,
            photo50 = null,
            photo100 = null,
            photo200 = null,
            photo400Orig = null,
            lastSeen = null,
            lastSeenStatus = null,
            birthday = null
        )
        user.asAccountEntity(0L)
    }
}
