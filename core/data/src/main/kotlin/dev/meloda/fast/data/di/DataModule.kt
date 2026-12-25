package dev.meloda.fast.data.di

import dev.meloda.fast.data.AccountSessionContext
import dev.meloda.fast.data.AccessTokenInterceptor
import dev.meloda.fast.data.AccountCacheCleaner
import dev.meloda.fast.data.AccountOwnedEntityCache
import dev.meloda.fast.data.AccountLifecycleCoordinator
import dev.meloda.fast.data.AccountScopedCacheStore
import dev.meloda.fast.data.FastMessengerSessionProvider
import dev.meloda.fast.data.EncryptedSessionVault
import dev.meloda.fast.data.SessionVault
import dev.meloda.fast.data.VaultFastMessengerSessionProvider
import dev.meloda.fast.data.api.account.AccountRepository
import dev.meloda.fast.data.api.account.AccountRepositoryImpl
import dev.meloda.fast.data.api.audios.AudiosRepository
import dev.meloda.fast.data.api.convos.ConvosRepository
import dev.meloda.fast.data.api.convos.ConvosRepositoryImpl
import dev.meloda.fast.data.api.files.FilesRepository
import dev.meloda.fast.data.api.friends.FriendsRepository
import dev.meloda.fast.data.api.friends.FriendsRepositoryImpl
import dev.meloda.fast.data.api.groups.GroupsRepository
import dev.meloda.fast.data.api.groups.GroupsRepositoryImpl
import dev.meloda.fast.data.api.longpoll.LongPollRepository
import dev.meloda.fast.data.api.longpoll.LongPollRepositoryImpl
import dev.meloda.fast.data.api.messages.MessagesRepository
import dev.meloda.fast.data.api.messages.MessagesRepositoryImpl
import dev.meloda.fast.data.api.photos.PhotosRepository
import dev.meloda.fast.data.api.users.UsersRepository
import dev.meloda.fast.data.api.users.UsersRepositoryImpl
import dev.meloda.fast.data.api.videos.VideosRepository
import dev.meloda.fast.data.db.AccountsRepository
import dev.meloda.fast.data.db.AccountsRepositoryImpl
import dev.meloda.fast.database.di.databaseModule
import dev.meloda.fast.datastore.di.dataStoreModule
import dev.meloda.fast.network.AccountRequestIdentityProvider
import dev.meloda.fast.network.AccountRequestContext
import dev.meloda.fast.network.di.networkModule
import okhttp3.Interceptor
import org.koin.android.ext.koin.androidContext
import org.koin.core.module.dsl.singleOf
import org.koin.core.qualifier.named
import org.koin.dsl.bind
import org.koin.dsl.module

val dataModule = module {
    includes(
        databaseModule,
        dataStoreModule,
        networkModule,
    )

    singleOf(::AccountRepositoryImpl) bind AccountRepository::class
    singleOf(::AccountCacheCleaner)
    singleOf(::AccountOwnedEntityCache)
    singleOf(::AccountLifecycleCoordinator)
    singleOf(::AccountScopedCacheStore)
    singleOf(::AccountSessionContext)
    single<AccountRequestIdentityProvider> {
        AccountRequestIdentityProvider {
            AccountRequestContext.currentAccountId()
                ?: get<AccountSessionContext>().activeAccountId.takeIf { it > 0L }
        }
    }

    singleOf(::AudiosRepository)

    // Legacy OAuth/Auth repositories are intentionally not registered.
    // Convos, message history, and Long Poll remain registered below.
    singleOf(::ConvosRepositoryImpl) bind ConvosRepository::class

    singleOf(::FilesRepository)

    singleOf(::LongPollRepositoryImpl) bind LongPollRepository::class

    singleOf(::MessagesRepositoryImpl) bind MessagesRepository::class

    singleOf(::PhotosRepository)

    singleOf(::UsersRepositoryImpl) bind UsersRepository::class

    singleOf(::VideosRepository)

    singleOf(::AccountsRepositoryImpl) bind AccountsRepository::class

    singleOf(::FriendsRepositoryImpl) bind FriendsRepository::class

    singleOf(::GroupsRepositoryImpl) bind GroupsRepository::class

    singleOf(::VaultFastMessengerSessionProvider) bind FastMessengerSessionProvider::class

    single<SessionVault> { EncryptedSessionVault(androidContext()) }

    single<Interceptor>(named("token_interceptor")) {
        AccessTokenInterceptor(get())
    }
}
