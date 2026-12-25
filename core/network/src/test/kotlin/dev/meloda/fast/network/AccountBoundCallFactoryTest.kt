package dev.meloda.fast.network

import okhttp3.OkHttpClient
import okhttp3.Protocol
import okhttp3.Request
import okhttp3.Response
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import kotlinx.coroutines.runBlocking

class AccountBoundCallFactoryTest {

    @Test
    fun capturesAccountAtCallCreationNotExecution() {
        var activeAccountId: Long? = 101L
        var observedAccountId: Long? = null
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                observedAccountId = chain.request().tag(AccountRequestTag::class.java)?.accountId
                Response.Builder()
                    .request(chain.request())
                    .protocol(Protocol.HTTP_1_1)
                    .code(200)
                    .message("OK")
                    .body("ok".toResponseBody())
                    .build()
            }
            .build()
        val factory = AccountBoundCallFactory(
            client,
            AccountRequestIdentityProvider { activeAccountId }
        )

        val call = factory.newCall(Request.Builder().url("https://api.vk.ru/method/users.get").build())
        activeAccountId = 202L
        call.execute().close()

        assertEquals(101L, observedAccountId)
        assertNull(AccountRequestContext.currentAccountId())
    }

    @Test
    fun coroutineOriginAccountWinsOverLaterActiveAccountChange() = runBlocking {
        var activeAccountId: Long? = 101L
        var observedAccountId: Long? = null
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                observedAccountId = chain.request().tag(AccountRequestTag::class.java)?.accountId
                Response.Builder()
                    .request(chain.request())
                    .protocol(Protocol.HTTP_1_1)
                    .code(200)
                    .message("OK")
                    .body("ok".toResponseBody())
                    .build()
            }
            .build()
        val factory = AccountBoundCallFactory(
            client,
            AccountRequestIdentityProvider {
                AccountRequestContext.currentAccountId() ?: activeAccountId
            }
        )

        val call = AccountRequestContext.withAccount(101L) {
            factory.newCall(Request.Builder().url("https://api.vk.ru/method/users.get").build())
        }
        activeAccountId = 202L
        call.execute().close()

        assertEquals(101L, observedAccountId)
    }

    @Test
    fun requestWithoutActiveAccountRemainsUntagged() {
        var observedTag: AccountRequestTag? = AccountRequestTag(999L)
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                observedTag = chain.request().tag(AccountRequestTag::class.java)
                Response.Builder()
                    .request(chain.request())
                    .protocol(Protocol.HTTP_1_1)
                    .code(200)
                    .message("OK")
                    .body("ok".toResponseBody())
                    .build()
            }
            .build()
        val factory = AccountBoundCallFactory(client, AccountRequestIdentityProvider { null })

        factory.newCall(Request.Builder().url("https://api.vk.ru/method/users.get").build())
            .execute().close()

        assertNull(observedTag)
    }
}
