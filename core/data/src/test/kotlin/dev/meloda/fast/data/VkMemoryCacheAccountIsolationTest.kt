package dev.meloda.fast.data

import dev.meloda.fast.model.api.domain.OnlineStatus
import dev.meloda.fast.model.api.domain.VkUser
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

class VkMemoryCacheAccountIsolationTest {
    @Before
    fun setUp() {
        AccountSessionContext().clear()
        VkMemoryCache.clear()
    }

    @After
    fun tearDown() {
        VkMemoryCache.clear()
        AccountSessionContext().clear()
    }

    @Test
    fun sameEntityIdIsIsolatedBetweenAccounts() {
        AccountSessionContext().activate(101L)
        val firstAccountUser = user(id = 7L, firstName = "Account A")
        VkMemoryCache.appendUsers(listOf(firstAccountUser))

        AccountSessionContext().activate(202L)
        assertNull(VkMemoryCache.getUser(7L))

        val secondAccountUser = user(id = 7L, firstName = "Account B")
        VkMemoryCache.appendUsers(listOf(secondAccountUser))
        assertEquals("Account B", VkMemoryCache.getUser(7L)?.firstName)

        AccountSessionContext().activate(101L)
        assertEquals("Account A", VkMemoryCache.getUser(7L)?.firstName)
    }

    @Test
    fun clearingOneAccountDoesNotClearAnotherAccount() {
        AccountSessionContext().activate(101L)
        VkMemoryCache.appendUsers(listOf(user(id = 7L, firstName = "Account A")))

        AccountSessionContext().activate(202L)
        VkMemoryCache.appendUsers(listOf(user(id = 7L, firstName = "Account B")))
        VkMemoryCache.clearAccount(101L)

        assertEquals("Account B", VkMemoryCache.getUser(7L)?.firstName)
        AccountSessionContext().activate(101L)
        assertNull(VkMemoryCache.getUser(7L))
    }


    @Test
    fun delayedResponseWriteStaysWithRequestAccountAfterSwitch() {
        AccountSessionContext().activate(202L)
        val delayedAccountUser = user(id = 7L, firstName = "Account A response")
        VkMemoryCache.appendUsers(101L, listOf(delayedAccountUser))

        assertNull(VkMemoryCache.getUser(7L))
        AccountSessionContext().activate(101L)
        assertEquals("Account A response", VkMemoryCache.getUser(7L)?.firstName)
    }

    @Test
    fun legacyAppendWithoutActiveAccountIsIgnored() {
        VkMemoryCache.appendUsers(listOf(user(id = 7L, firstName = "Guest")))
        assertNull(VkMemoryCache.getUser(7L))
    }

    private fun user(id: Long, firstName: String) = VkUser(
        id = id,
        firstName = firstName,
        lastName = "Test",
        onlineStatus = OnlineStatus.Offline,
        photo50 = null,
        photo100 = null,
        photo200 = null,
        photo400Orig = null,
        lastSeen = null,
        lastSeenStatus = null,
        birthday = null
    )
}
