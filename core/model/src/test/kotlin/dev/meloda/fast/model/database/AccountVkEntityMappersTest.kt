package dev.meloda.fast.model.database

import dev.meloda.fast.model.api.PeerType
import dev.meloda.fast.model.api.domain.OnlineStatus
import dev.meloda.fast.model.api.domain.VkConvo
import dev.meloda.fast.model.api.domain.VkMessage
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

    @Test
    fun conversationRoundTripPreservesAccountAndPeerIdentity() {
        val convo = VkConvo.EMPTY.copy(
            id = 2_000_000_123L,
            title = "Local chat",
            peerType = PeerType.CHAT,
            unreadCount = 4,
            isArchived = true
        )
        val entity = convo.asAccountEntity(101L)
        val restored = entity.asExternalModel()

        assertEquals(101L, entity.accountId)
        assertEquals(convo.id, restored.id)
        assertEquals(PeerType.CHAT, restored.peerType)
        assertEquals("Local chat", restored.title)
        assertEquals(4, restored.unreadCount)
        assertEquals(true, restored.isArchived)
    }

    @Test
    fun messageRoundTripPreservesSpamAndPeerIdentity() {
        val message = VkMessage(
            id = 901L, cmId = 12L, text = "cached", isOut = false,
            peerId = 2_000_000_123L, fromId = 77L, date = 100,
            randomId = 0L, action = null, actionMemberId = null,
            actionText = null, actionCmId = null, actionMessage = null,
            updateTime = null, pinnedAt = null, isPinned = false,
            isImportant = false, isSpam = true, forwards = emptyList(),
            attachments = emptyList(), replyMessage = null, formatData = null,
            geoType = null, user = null, group = null, actionUser = null,
            actionGroup = null, isDeleted = false
        )
        val entity = message.asAccountEntity(202L)
        val restored = entity.asExternalModel()

        assertEquals(202L, entity.accountId)
        assertEquals(message.id, restored.id)
        assertEquals(message.peerId, restored.peerId)
        assertEquals(message.fromId, restored.fromId)
        assertEquals(true, restored.isSpam)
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
