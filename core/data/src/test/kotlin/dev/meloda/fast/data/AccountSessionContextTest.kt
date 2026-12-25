package dev.meloda.fast.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class AccountSessionContextTest {
    @Test
    fun startsWithoutAnActiveAccount() {
        val context = AccountSessionContext()

        assertEquals(AccountSessionContext.NO_ACCOUNT, context.activeAccountId)
        assertFalse(context.hasActiveAccount)
    }

    @Test
    fun activatesAndClearsOnlyExpectedAccount() {
        val context = AccountSessionContext()
        context.activate(101L)

        assertEquals(101L, context.activeAccountId)
        assertTrue(context.hasActiveAccount)
        assertFalse(context.clear(202L))
        assertEquals(101L, context.activeAccountId)
        assertTrue(context.clear(101L))
        assertEquals(AccountSessionContext.NO_ACCOUNT, context.activeAccountId)
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsNonPositiveAccountIds() {
        AccountSessionContext().activate(0L)
    }
}
