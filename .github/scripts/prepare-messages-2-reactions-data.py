#!/usr/bin/env python3
"""Wire VK message reactions through data/domain layers; no UI mocks."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

repo_file = "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepository.kt"
patch(repo_file,
    "import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetMessagesReactionsResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n")
patch(repo_file,
    "    suspend fun getMessageReadPeers(\n        peerId: Long,\n        cmId: Long\n    ): ApiResult<MessagesGetReadPeersResponse, RestApiErrorDomain>\n",
    "    suspend fun getMessageReadPeers(\n        peerId: Long,\n        cmId: Long\n    ): ApiResult<MessagesGetReadPeersResponse, RestApiErrorDomain>\n\n"
    "    suspend fun getMessagesReactions(peerId: Long, cmIds: List<Long>): ApiResult<MessagesGetMessagesReactionsResponse, RestApiErrorDomain>\n"
    "    suspend fun sendReaction(peerId: Long, cmId: Long, reactionId: Int): ApiResult<Int, RestApiErrorDomain>\n"
    "    suspend fun deleteReaction(peerId: Long, cmId: Long): ApiResult<Int, RestApiErrorDomain>\n"
    "    suspend fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): ApiResult<MessagesGetReactedPeersResponse, RestApiErrorDomain>\n")

impl_file = "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt"
patch(impl_file,
    "import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetMessagesReactionsResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n")
patch(impl_file,
    """    override suspend fun getMessageReadPeers(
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
}""",
    """    override suspend fun getMessageReadPeers(
        peerId: Long,
        cmId: Long
    ): ApiResult<MessagesGetReadPeersResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        messagesService.getMessageReadPeers(
            mapOf(
                "peer_id" to peerId.toString(),
                "cmid" to cmId.toString(),
                "extended" to "1",
                "fields" to VkConstants.USER_FIELDS
            )
        ).mapApiDefault()
    }

    override suspend fun getMessagesReactions(
        peerId: Long,
        cmIds: List<Long>
    ): ApiResult<MessagesGetMessagesReactionsResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        messagesService.getMessagesReactions(
            mapOf("peer_id" to peerId.toString(), "cmids" to cmIds.joinToString(","))
        ).mapApiDefault()
    }

    override suspend fun sendReaction(
        peerId: Long,
        cmId: Long,
        reactionId: Int
    ): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        messagesService.sendReaction(
            mapOf("peer_id" to peerId.toString(), "cmid" to cmId.toString(), "reaction_id" to reactionId.toString())
        ).mapApiDefault()
    }

    override suspend fun deleteReaction(
        peerId: Long,
        cmId: Long
    ): ApiResult<Int, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        messagesService.deleteReaction(
            mapOf("peer_id" to peerId.toString(), "cmid" to cmId.toString())
        ).mapApiDefault()
    }

    override suspend fun getReactedPeers(
        peerId: Long,
        cmId: Long,
        reactionId: Int?
    ): ApiResult<MessagesGetReactedPeersResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val params = mutableMapOf("peer_id" to peerId.toString(), "cmid" to cmId.toString())
        reactionId?.let { params["reaction_id"] = it.toString() }
        messagesService.getReactedPeers(params).mapApiDefault()
    }
}""")

usecase_file = "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCase.kt"
patch(usecase_file,
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetMessagesReactionsResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n")
patch(usecase_file,
    "    fun delete(\n        peerId: Long,\n        messageIds: List<Long>? = null,\n        cmIds: List<Long>? = null,\n        spam: Boolean = false,\n        deleteForAll: Boolean = false\n    ): Flow<State<List<Any>>>\n",
    "    fun delete(\n        peerId: Long,\n        messageIds: List<Long>? = null,\n        cmIds: List<Long>? = null,\n        spam: Boolean = false,\n        deleteForAll: Boolean = false\n    ): Flow<State<List<Any>>>\n\n"
    "    fun getMessagesReactions(peerId: Long, cmIds: List<Long>): Flow<State<MessagesGetMessagesReactionsResponse>>\n"
    "    fun sendReaction(peerId: Long, cmId: Long, reactionId: Int): Flow<State<Int>>\n"
    "    fun deleteReaction(peerId: Long, cmId: Long): Flow<State<Int>>\n"
    "    fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): Flow<State<MessagesGetReactedPeersResponse>>\n")
impl_usecase = "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt"
patch(impl_usecase,
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetMessagesReactionsResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n")
patch(impl_usecase,
    """    override fun delete(
        peerId: Long,
        messageIds: List<Long>?,
        cmIds: List<Long>?,
        spam: Boolean,
        deleteForAll: Boolean
    ): Flow<State<List<Any>>> = flowNewState {
        repository.delete(
            peerId = peerId,
            messageIds = messageIds,
            cmIds = cmIds,
            spam = spam,
            deleteForAll = deleteForAll
        ).mapToState()
    }
}""",
    """    override fun delete(
        peerId: Long,
        messageIds: List<Long>?,
        cmIds: List<Long>?,
        spam: Boolean,
        deleteForAll: Boolean
    ): Flow<State<List<Any>>> = flowNewState {
        repository.delete(
            peerId = peerId,
            messageIds = messageIds,
            cmIds = cmIds,
            spam = spam,
            deleteForAll = deleteForAll
        ).mapToState()
    }

    override fun getMessagesReactions(peerId: Long, cmIds: List<Long>): Flow<State<MessagesGetMessagesReactionsResponse>> = flowNewState {
        repository.getMessagesReactions(peerId, cmIds).mapToState()
    }

    override fun sendReaction(peerId: Long, cmId: Long, reactionId: Int): Flow<State<Int>> = flowNewState {
        repository.sendReaction(peerId, cmId, reactionId).mapToState()
    }

    override fun deleteReaction(peerId: Long, cmId: Long): Flow<State<Int>> = flowNewState {
        repository.deleteReaction(peerId, cmId).mapToState()
    }

    override fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): Flow<State<MessagesGetReactedPeersResponse>> = flowNewState {
        repository.getReactedPeers(peerId, cmId, reactionId).mapToState()
    }
}""")

print("Messages 2.0 reaction API is now wired through repository and domain use case.")
