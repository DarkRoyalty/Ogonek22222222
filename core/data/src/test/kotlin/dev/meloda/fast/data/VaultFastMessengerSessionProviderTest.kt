package dev.meloda.fast.data

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

class VaultFastMessengerSessionProviderTest {

    private val context = AccountSessionContext()

    @Before
    fun setUp() {
        context.clear()
    }

    @After
    fun tearDown() {
        context.clear()
    }

    @Test
    fun explicitRequestAccountResolvesItsOwnCredentialAfterSwitch() {
        val vault = FakeSessionVault(
            mapOf(
                101L to SessionCredentials("token-account-a", null, null, null),
                202L to SessionCredentials("token-account-b", null, null, null)
            )
        )
        val provider = VaultFastMessengerSessionProvider(vault, context)
        context.activate(101L)

        // The Retrofit call has already captured account A; the user now switches to B.
        context.activate(202L)

        assertEquals("token-account-a", provider.getAccessToken(101L)?.value)
        assertEquals("token-account-b", provider.getAccessToken(202L)?.value)
    }

    @Test
    fun explicitAccountLookupNeverFallsBackToActiveAccount() {
        val vault = FakeSessionVault(
            mapOf(202L to SessionCredentials("token-account-b", null, null, null))
        )
        val provider = VaultFastMessengerSessionProvider(vault, context)
        context.activate(202L)

        assertNull(provider.getAccessToken(101L))
        assertNull(provider.getAccessToken(0L))
    }

    private class FakeSessionVault(
        private val sessions: Map<Long, SessionCredentials>
    ) : SessionVault {
        override fun read(accountId: Long) = sessions[accountId]
        override fun write(accountId: Long, credentials: SessionCredentials) = Unit
        override fun remove(accountId: Long) = Unit
        override fun readVkId(accountId: Long): VkIdOAuthCredentials? = null
        override fun writeVkId(accountId: Long, credentials: VkIdOAuthCredentials) = Unit
        override fun removeVkId(accountId: Long) = Unit
        override fun readPendingVkIdAuthorization(): PendingVkIdAuthorization? = null
        override fun writePendingVkIdAuthorization(attempt: PendingVkIdAuthorization) = Unit
        override fun clearPendingVkIdAuthorization() = Unit
    }
}
