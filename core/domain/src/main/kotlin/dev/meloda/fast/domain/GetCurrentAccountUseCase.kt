package dev.meloda.fast.domain

import dev.meloda.fast.data.AccountSessionContext
import dev.meloda.fast.data.db.AccountsRepository
import dev.meloda.fast.model.database.AccountEntity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class GetCurrentAccountUseCase(
    private val accountsRepository: AccountsRepository,
    private val accountSessionContext: AccountSessionContext
) {
    suspend operator fun invoke(): AccountEntity? = withContext(Dispatchers.IO) {
        val accountId = accountSessionContext.activeAccountId
            .takeIf { it > 0L }
        if (accountId == null) null else accountsRepository.getAccountById(accountId)
    }
}
