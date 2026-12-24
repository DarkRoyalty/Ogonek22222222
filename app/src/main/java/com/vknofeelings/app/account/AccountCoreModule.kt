package com.vknofeelings.app.account

import org.koin.android.ext.koin.androidContext
import org.koin.dsl.module

val accountCoreModule = module {
    single { VkOfficialTokenStore(androidContext()) }
    single { VkAccountManager(androidContext(), get()) }
    single { VkTokenManager(get()) }
    single { AccountScopedPreferences(androidContext()) }
}
