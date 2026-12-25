package dev.meloda.fast.model.database

import dev.meloda.fast.model.api.domain.VkConvo
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkMessage
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.api.data.parseUserOnlineState

fun VkConvo.asAccountEntity(accountId: Long): AccountVkConvoEntity {
    require(accountId > 0L)
    return AccountVkConvoEntity(
        accountId, id, localId, ownerId, title, photo50, photo100, photo200, isPhantom,
        lastCmId, inReadCmId, outReadCmId, inRead, outRead, lastMessageId, unreadCount,
        membersCount, canChangePin, canChangeInfo, majorId, minorId, pinnedMessageId,
        peerType.value, isArchived
    )
}

fun VkMessage.asAccountEntity(accountId: Long): AccountVkMessageEntity {
    require(accountId > 0L)
    return AccountVkMessageEntity(
        accountId, id, cmId, text, isOut, peerId, fromId, date, randomId, action?.value,
        actionMemberId, actionText, actionCmId, actionMessage, updateTime, isImportant,
        forwards.orEmpty().map(VkMessage::id), emptyList(), replyMessage?.id, geoType,
        pinnedAt, isPinned, isDeleted, isSpam
    )
}

fun VkUser.asAccountEntity(accountId: Long): AccountVkUserEntity {
    require(accountId > 0L)
    return AccountVkUserEntity(
        accountId, id, firstName, lastName, onlineStatus.isOnline(), onlineStatus.isMobile(),
        onlineStatus.appId, lastSeen, lastSeenStatus, birthday, photo50, photo100, photo200,
        photo400Orig
    )
}

fun VkGroupDomain.asAccountEntity(accountId: Long): AccountVkGroupEntity {
    require(accountId > 0L)
    return AccountVkGroupEntity(
        accountId, id, name, screenName, photo50, photo100, photo200, membersCount
    )
}

fun AccountVkUserEntity.asExternalModel(): VkUser = VkUser(
    id = id,
    firstName = firstName,
    lastName = lastName,
    onlineStatus = parseUserOnlineState(
        isOnline = isOnline,
        isOnlineMobile = isOnlineMobile,
        status = lastSeenStatus,
        appId = onlineAppId
    ),
    photo50 = photo50,
    photo100 = photo100,
    photo200 = photo200,
    photo400Orig = photo400Orig,
    lastSeen = lastSeen,
    lastSeenStatus = lastSeenStatus,
    birthday = birthday
)

fun AccountVkConvoEntity.asExternalModel(): VkConvo =
    VkConvoEntity(
        id = id, localId = localId, ownerId = ownerId, title = title,
        photo50 = photo50, photo100 = photo100, photo200 = photo200,
        isPhantom = isPhantom, lastCmId = lastCmId, inReadCmId = inReadCmId,
        outReadCmId = outReadCmId, inRead = inRead, outRead = outRead,
        lastMessageId = lastMessageId, unreadCount = unreadCount,
        membersCount = membersCount, canChangePin = canChangePin,
        canChangeInfo = canChangeInfo, majorId = majorId, minorId = minorId,
        pinnedMessageId = pinnedMessageId, peerType = peerType, isArchived = isArchived
    ).asExternalModel()

fun AccountVkMessageEntity.asExternalModel(): VkMessage =
    VkMessageEntity(
        id = id, cmId = cmId, text = text, isOut = isOut, peerId = peerId,
        fromId = fromId, date = date, randomId = randomId, action = action,
        actionMemberId = actionMemberId, actionText = actionText,
        actionCmId = actionCmId, actionMessage = actionMessage,
        updateTime = updateTime, isImportant = isImportant, forwardIds = forwardIds,
        attachments = attachments, replyMessageId = replyMessageId, geoType = geoType,
        pinnedAt = pinnedAt, isPinned = isPinned, isDeleted = isDeleted, isSpam = isSpam
    ).asExternalModel().copy(isSpam = isSpam)

fun AccountVkGroupEntity.asExternalModel(): VkGroupDomain = VkGroupDomain(
    id = id, name = name, screenName = screenName, photo50 = photo50,
    photo100 = photo100, photo200 = photo200, membersCount = membersCount
)
