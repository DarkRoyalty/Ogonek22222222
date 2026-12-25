package dev.meloda.fast.data

import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.yield
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class AccountLifecycleCoordinatorTest {

    @Test
    fun lifecycleTransitionWaitsForAccountOwnedOperation() = runBlocking {
        val coordinator = AccountLifecycleCoordinator()
        val accountOperationStarted = CompletableDeferred<Unit>()
        val releaseAccountOperation = CompletableDeferred<Unit>()
        val lifecycleOperationStarted = CompletableDeferred<Unit>()

        val accountOperation = launch {
            coordinator.withAccountAccess(
                accountId = 101L,
                isAccountActive = { true }
            ) {
                accountOperationStarted.complete(Unit)
                releaseAccountOperation.await()
            }
        }

        accountOperationStarted.await()

        val lifecycleOperation = launch {
            coordinator.withLifecycleLock {
                lifecycleOperationStarted.complete(Unit)
            }
        }

        yield()
        assertFalse(lifecycleOperationStarted.isCompleted)

        releaseAccountOperation.complete(Unit)
        accountOperation.join()
        lifecycleOperation.join()

        assertTrue(lifecycleOperationStarted.isCompleted)
    }

    @Test
    fun staleAccountOperationIsRejectedBeforeExecutingBlock() = runBlocking {
        val coordinator = AccountLifecycleCoordinator()
        var executed = false

        val result = coordinator.withAccountAccess(
            accountId = 101L,
            isAccountActive = { false }
        ) {
            executed = true
        }

        assertNull(result)
        assertFalse(executed)
    }
}
