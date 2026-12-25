package dev.meloda.fast.data.api.messages

import com.slack.eithernet.ApiResult
import dev.meloda.fast.common.VkConstants
import dev.meloda.fast.data.VkGroupsMap
import dev.meloda.fast.data.VkMemoryCache
import dev.meloda.fast.data.VkUsersMap
import dev.meloda.fast.data.AccountOwnedEntityCache
import dev.meloda.fast.model.api.data.VkAttachmentHistoryMessageData
import dev.meloda.fast.model.api.data.VkChatData
import dev.meloda.fast.model.api.data.VkContactData
import dev.meloda.fast.model.api.data.VkGroupData
import dev.meloda.fast.model.api.data.VkUserData
import dev.meloda.fast.model.api.data.asDomain
import dev.meloda.fast.model.api.domain.VkAttachment
import dev.meloda.fast.model.api.domain.VkAttachmentHistoryMessage
import dev.meloda.fast.model.api.domain.VkConvo
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkMessage
import dev.meloda.fast.model.api.domain.VkUser
import dev.meloda.fast.model.api.requests.MessagesCreateChatRequest
import dev.meloda.fast.model.api.requests.MessagesDeleteRequest
import dev.meloda.fast.model.api.requests.MessagesEditRequest
import dev.meloda.fast.model.api.requests.MessagesGetByIdRequest
import dev.meloda.fast.model.api.requests.MessagesGetChatRequest
import dev.meloda.fast.model.api.requests.MessagesGetConvoMembersRequest
import dev.meloda.fast.model.api.requests.MessagesGetHistoryAttachmentsRequest
import dev.meloda.fast.model.api.requests.MessagesGetHistoryRequest
import dev.meloda.fast.model.api.requests.MessagesMarkAsImportantRequest
import dev.meloda.fast.model.api.requests.MessagesMarkAsReadRequest
import dev.meloda.fast.model.api.requests.MessagesPinMessageRequest
import dev.meloda.fast.model.api.requests.MessagesRemoveChatUserRequest
import dev.meloda.fast.model.api.requests.MessagesSendRequest
import dev.meloda.fast.model.api.requests.MessagesUnpinMessageRequest
import dev.meloda.fast.model.api.responses.MessagesGetConvoMembersResponse
import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse
import dev.meloda.fast.model.api.responses.MessagesSendResponse
import dev.meloda.fast.network.AccountRequestContext
import dev.meloda.fast.network.RestApiErrorDomain
import dev.meloda.fast.network.mapApiDefault
import dev.meloda.fast.network.mapApiResult
import dev.meloda.fast.network.service.messages.MessagesService
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class MessagesRepositoryImpl(
    private val messagesService: MessagesService,
    private val entityCache: AccountOwnedEntityCache
) : MessagesRepository {

    override suspend fun getHistory(
        convoId: Long,
        offset: Int?,
        count: Int?
    ): ApiResult<MessagesHistoryInfo, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val requestModel = MessagesGetHistoryRequest(
            count = count,
            offset = offset,
            peerId = convoId,
            extended = true,
            startMessageId = null,
            rev = null,
            fields = VkConstants.ALL_FIELDS
        )

        AccountRequestContext.withAccount(accountCache.accountId) { messagesService.getHistory(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                val response = apiResponse.requireResponse()

                val profilesList = response.profiles.orEmpty().map(VkUserData::mapToDomain)
                val groupsList = response.groups.orEmpty().map(VkGroupData::mapToDomain)
                val contactsList = response.contacts.orEmpty().map(VkContactData::mapToDomain)

                val usersMap = VkUsersMap.forUsers(profilesList)
                val groupsMap = VkGroupsMap.forGroups(groupsList)

                VkMemoryCache.appendUsers(accountCache.accountId, profilesList)
                VkMemoryCache.appendGroups(accountCache.accountId, groupsList)
                VkMemoryCache.appendContacts(accountCache.accountId, contactsList)

                val messages = response.items.map { item ->
                    item.asDomain().let { message ->
                        message.copy(
                            user = usersMap.messageUser(message),
                            group = groupsMap.messageGroup(message),
                            actionUser = usersMap.messageActionUser(message),
                            actionGroup = groupsMap.messageActionGroup(message),
                            replyMessage = message.replyMessage.let { replyMessage ->
                                replyMessage?.copy(
                                    user = usersMap.messageUser(replyMessage),
                                    group = groupsMap.messageGroup(replyMessage),
                                    actionUser = usersMap.messageActionUser(replyMessage),
                                    actionGroup = groupsMap.messageActionGroup(replyMessage),
                                )
                            }
                        ).also { VkMemoryCache.putMessage(accountCache.accountId, message.id, it) }
                    }
                }

                val convos = response.convos.orEmpty().map { item ->
                    val message = messages.firstOrNull { it.id == item.lastMessageId }
                    item.asDomain(message)
                        .let { convo ->
                            convo.copy(
                                user = usersMap.convoUser(convo),
                                group = groupsMap.convoGroup(convo)
                            ).also { VkMemoryCache.putConvo(accountCache.accountId, convo.id, it) }
                        }
                }

                launch(Dispatchers.IO) {
                    accountCache.storeConvos(convos)
                    accountCache.storeMessages(messages)
                    accountCache.storeUsers(profilesList)
                    accountCache.storeGroups(groupsList)
                }

                MessagesHistoryInfo(
                    messages = messages,
                    convos = convos
                )
            },
            errorMapper = { error ->
                error?.toDomain()
            }
        )
    }

    override suspend fun getById(
        peerCmIds: List<Long>?,
        peerId: Long?,
        messagesIds: List<Long>?,
        cmIds: List<Long>?,
        extended: Boolean?,
        fields: String?
    ): ApiResult<List<VkMessage>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val requestModel = MessagesGetByIdRequest(
            peerCmIds = peerCmIds,
            peerId = peerId,
            messagesIds = messagesIds,
            cmIds = cmIds,
            extended = extended,
            fields = fields
        )

        AccountRequestContext.withAccount(accountCache.accountId) { messagesService.getById(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                val response = apiResponse.requireResponse()

                val messages = response.items

                val profilesList = response.profiles.orEmpty().map(VkUserData::mapToDomain)
                val groupsList = response.groups.orEmpty().map(VkGroupData::mapToDomain)
                val contactsList = response.contacts.orEmpty().map(VkContactData::mapToDomain)

                val usersMap = VkUsersMap.forUsers(profilesList)
                val groupsMap = VkGroupsMap.forGroups(groupsList)

                val domainMessages = messages.map { message ->
                    message.asDomain().copy(
                        user = usersMap.messageUser(message),
                        group = groupsMap.messageGroup(message),
                        actionUser = usersMap.messageActionUser(message),
                        actionGroup = groupsMap.messageActionGroup(message),
                        replyMessage = message.replyMessage?.asDomain().let { replyMessage ->
                            replyMessage?.copy(
                                user = usersMap.messageUser(replyMessage),
                                group = groupsMap.messageGroup(replyMessage),
                                actionUser = usersMap.messageActionUser(replyMessage),
                                actionGroup = groupsMap.messageActionGroup(replyMessage),
                            )
                        }
                    )
                }

                launch(Dispatchers.IO) {
                    accountCache.storeMessages(domainMessages)
                    accountCache.storeUsers(profilesList)
                    accountCache.storeGroups(groupsList)
                }

                VkMemoryCache.appendUsers(accountCache.accountId, profilesList)
                VkMemoryCache.appendGroups(accountCache.accountId, groupsList)
                VkMemoryCache.appendContacts(accountCache.accountId, contactsList)

                domainMessages
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun send(
        peerId: Long,
        randomId: Long,
        message: String?,
        forward: String?,
        attachments: List<VkAttachment>?,
        formatData: VkMessage.FormatData?
    ): ApiResult<MessagesSendResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesSendRequest(
            peerId = peerId,
            randomId = randomId,
            message = message,
            forward = forward,
            attachments = attachments,
            formatData = formatData
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.send(requestModel.map) }.mapApiDefault()
    }

    override suspend fun markAsRead(
        peerId: Long,
        startMessageId: Long?
    ): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesMarkAsReadRequest(
            peerId = peerId,
            startMessageId = startMessageId
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.markAsRead(requestModel.map) }.mapApiDefault()
    }

    override suspend fun getHistoryAttachments(
        peerId: Long,
        count: Int?,
        offset: Int?,
        attachmentTypes: List<String>,
        cmId: Long
    ): ApiResult<List<VkAttachmentHistoryMessage>, RestApiErrorDomain> =
        withContext(Dispatchers.IO) {
            val accountCache = entityCache.bindToActiveAccount()
            val requestModel = MessagesGetHistoryAttachmentsRequest(
                peerId = peerId,
                extended = true,
                count = count,
                offset = offset,
                preserveOrder = true,
                attachmentTypes = attachmentTypes,
                cmId = cmId,
                fields = VkConstants.ALL_FIELDS
            )

            AccountRequestContext.withAccount(accountCache.accountId) { messagesService.getHistoryAttachments(requestModel.map) }.mapApiResult(
                successMapper = { apiResponse ->
                    val response = apiResponse.requireResponse()

                    val profilesList = response.profiles.orEmpty().map(VkUserData::mapToDomain)
                    val groupsList = response.groups.orEmpty().map(VkGroupData::mapToDomain)
                    val contactsList = response.contacts.orEmpty().map(VkContactData::mapToDomain)

                    VkMemoryCache.appendUsers(accountCache.accountId, profilesList)
                    VkMemoryCache.appendGroups(accountCache.accountId, groupsList)
                    VkMemoryCache.appendContacts(accountCache.accountId, contactsList)

                    launch(Dispatchers.IO) {
                        accountCache.storeUsers(profilesList)
                        accountCache.storeGroups(groupsList)
                    }

                    response.items.map(VkAttachmentHistoryMessageData::toDomain)
                },
                errorMapper = { error ->
                    error?.toDomain()
                }
            )
        }

    override suspend fun createChat(
        userIds: List<Long>?,
        title: String?
    ): ApiResult<Long, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesCreateChatRequest(
            userIds = userIds,
            title = title
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.createChat(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                apiResponse.requireResponse().chatId
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun pin(
        peerId: Long,
        messageId: Long?,
        cmId: Long?
    ): ApiResult<VkMessage, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesPinMessageRequest(
            peerId = peerId,
            messageId = messageId,
            cmId = cmId
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.pin(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                apiResponse.requireResponse().asDomain()
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun unpin(
        peerId: Long
    ): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesUnpinMessageRequest(peerId = peerId)
        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.unpin(requestModel.map) }.mapApiDefault()
    }

    override suspend fun markAsImportant(
        peerId: Long,
        messageIds: List<Long>?,
        cmIds: List<Long>?,
        important: Boolean
    ): ApiResult<List<Long>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val accountCache = entityCache.bindToActiveAccount()
        val requestModel = MessagesMarkAsImportantRequest(
            messagesIds = messageIds.orEmpty(),
            important = important
        )
        AccountRequestContext.withAccount(accountCache.accountId) { messagesService.markAsImportant(requestModel.map) }.mapApiResult(
            successMapper = { apiResponse ->
                val markedCmIds = apiResponse.requireResponse().marked.map { it.cmId }
                launch(Dispatchers.IO) {
                    markedCmIds.forEach { cmId ->
                        accountCache.updateMessageImportant(peerId, cmId, important)
                    }
                }
                markedCmIds
            },
            errorMapper = { error -> error?.toDomain() }
        )
    }

    override suspend fun delete(
        peerId: Long,
        messageIds: List<Long>?,
        cmIds: List<Long>?,
        spam: Boolean,
        deleteForAll: Boolean
    ): ApiResult<List<Any>, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesDeleteRequest(
            peerId = peerId,
            messagesIds = messageIds,
            cmIds = cmIds,
            isSpam = spam,
            deleteForAll = deleteForAll
        )
        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.delete(requestModel.map) }.mapApiDefault()
    }

    override suspend fun storeMessages(messages: List<VkMessage>) {
        entityCache.storeMessages(messages)
    }

    override suspend fun getCachedHistory(peerId: Long, count: Int, offset: Int): MessagesHistoryInfo =
        MessagesHistoryInfo(
            messages = entityCache.getMessages(peerId, count, offset),
            convos = entityCache.getConvosByIds(listOf(peerId))
        )

    override suspend fun edit(
        peerId: Long,
        messageId: Long?,
        cmId: Long?,
        message: String?,
        lat: Float?,
        long: Float?,
        attachments: List<VkAttachment>?,
        notParseLinks: Boolean,
        keepSnippets: Boolean,
        keepForwardedMessages: Boolean
    ): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesEditRequest(
            peerId = peerId,
            messageId = messageId,
            cmId = cmId,
            message = message,
            lat = lat,
            long = long,
            attachments = attachments,
            notParseLinks = notParseLinks,
            keepSnippets = keepSnippets,
            keepForwardedMessages = keepForwardedMessages
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.edit(requestModel.map) }.mapApiDefault()
    }

    override suspend fun getChat(
        chatId: Long,
        fields: String?
    ): ApiResult<VkChatData, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesGetChatRequest(
            chatId = chatId,
            fields = fields
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.getChat(requestModel.map) }.mapApiDefault()
    }

    override suspend fun getConvoMembers(
        peerId: Long,
        offset: Int?,
        count: Int?,
        extended: Boolean?,
        fields: String?
    ): ApiResult<MessagesGetConvoMembersResponse, RestApiErrorDomain> =
        withContext(Dispatchers.IO) {
            val requestModel = MessagesGetConvoMembersRequest(
                peerId = peerId,
                offset = offset,
                count = count,
                extended = extended,
                fields = fields
            )

            AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.getConvoMembers(requestModel.map) }.mapApiDefault()
        }

    override suspend fun removeChatUser(
        chatId: Long,
        memberId: Long
    ): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val requestModel = MessagesRemoveChatUserRequest(
            chatId = chatId,
            memberId = memberId
        )

        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.removeChatUser(requestModel.map) }.mapApiDefault()
    }

    override suspend fun getMessageReadPeers(
        peerId: Long,
        cmId: Long
    ): ApiResult<MessagesGetReadPeersResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) {
            messagesService.getMessageReadPeers(
                mapOf(
                    "peer_id" to peerId.toString(),
                    "cmid" to cmId.toString(),
                    "extended" to "1",
                    "fields" to VkConstants.USER_FIELDS
                )
            )
        }.mapApiDefault()
    }
}
