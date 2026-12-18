#!/usr/bin/env python3
"""Add VK's real reaction asset catalog to Messages 2.0."""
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

urls = "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesUrls.kt"
patch(urls,
    '    const val GET_MESSAGE_READ_PEERS = "$URL/messages.getMessageReadPeers"\n',
    '    const val GET_MESSAGE_READ_PEERS = "$URL/messages.getMessageReadPeers"\n'
    '    const val GET_REACTIONS_ASSETS = "$URL/messages.getReactionsAssets"\n')

service = "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt"
patch(service,
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactionsAssetsResponse\n")
patch(service,
    """    suspend fun getReactedPeers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetReactedPeersResponse>, RestApiError>
}""",
    """    suspend fun getReactedPeers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetReactedPeersResponse>, RestApiError>

    @FormUrlEncoded
    @POST(MessagesUrls.GET_REACTIONS_ASSETS)
    suspend fun getReactionsAssets(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetReactionsAssetsResponse>, RestApiError>
}""")

models = root / "core/model/src/main/kotlin/dev/meloda/fast/model/api/responses/MessagesGetReactionsAssetsResponse.kt"
if models.exists():
    raise RuntimeError("MessagesGetReactionsAssetsResponse.kt already exists; refusing to overwrite")
models.write_text('''package dev.meloda.fast.model.api.responses

import com.squareup.moshi.Json
import com.squareup.moshi.JsonClass

@JsonClass(generateAdapter = true)
data class MessagesGetReactionsAssetsResponse(
    @Json(name = "version") val version: Long? = null,
    @Json(name = "assets") val assets: List<MessageReactionAsset> = emptyList(),
    @Json(name = "override_assets") val overrideAssets: List<MessageReactionAsset> = emptyList(),
    @Json(name = "reaction_ids") val reactionIds: List<Int> = emptyList()
)

@JsonClass(generateAdapter = true)
data class MessageReactionAsset(
    @Json(name = "reaction_id") val reactionId: Int,
    @Json(name = "links") val links: MessageReactionAssetLinks? = null
)

@JsonClass(generateAdapter = true)
data class MessageReactionAssetLinks(
    @Json(name = "static") val staticUrl: String? = null,
    @Json(name = "small_animation") val smallAnimationUrl: String? = null,
    @Json(name = "big_animation") val bigAnimationUrl: String? = null
)
''', encoding="utf-8")

repo_file = "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepository.kt"
patch(repo_file,
    "import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReadPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactionsAssetsResponse\n")
patch(repo_file,
    """    suspend fun getReactedPeers(
        peerId: Long,
        cmId: Long,
        reactionId: Int?
    ): ApiResult<MessagesGetReactedPeersResponse, RestApiErrorDomain>

    suspend fun getReactionsAssets(
        clientVersion: Int?
    ): ApiResult<MessagesGetReactionsAssetsResponse, RestApiErrorDomain>
}""",
    """    suspend fun getMessageReadPeers(
        peerId: Long,
        cmId: Long
    ): ApiResult<MessagesGetReadPeersResponse, RestApiErrorDomain>

    suspend fun getReactionsAssets(
        clientVersion: Int?
    ): ApiResult<MessagesGetReactionsAssetsResponse, RestApiErrorDomain>
}""")

impl_file = "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt"
patch(impl_file,
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactionsAssetsResponse\n")
patch(impl_file,
    """        messagesService.getReactedPeers(params).mapApiDefault()
    }
}""",
    """        messagesService.getReactedPeers(params).mapApiDefault()
    }

    override suspend fun getReactionsAssets(
        clientVersion: Int?
    ): ApiResult<MessagesGetReactionsAssetsResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {
        val params = clientVersion?.let { mapOf("client_version" to it.toString()) } ?: emptyMap()
        messagesService.getReactionsAssets(params).mapApiDefault()
    }
}""")

domain = "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCase.kt"
patch(domain,
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactionsAssetsResponse\n")
patch(domain,
    "    fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): Flow<State<MessagesGetReactedPeersResponse>>\n",
    "    fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): Flow<State<MessagesGetReactedPeersResponse>>\n"
    "    fun getReactionsAssets(clientVersion: Int? = null): Flow<State<MessagesGetReactionsAssetsResponse>>\n")

domain_impl = "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt"
patch(domain_impl,
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesGetReactedPeersResponse\n"
    "import dev.meloda.fast.model.api.responses.MessagesGetReactionsAssetsResponse\n")
patch(domain_impl,
    """    override fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): Flow<State<MessagesGetReactedPeersResponse>> = flowNewState {
        repository.getReactedPeers(peerId, cmId, reactionId).mapToState()
    }
}""",
    """    override fun getReactedPeers(peerId: Long, cmId: Long, reactionId: Int?): Flow<State<MessagesGetReactedPeersResponse>> = flowNewState {
        repository.getReactedPeers(peerId, cmId, reactionId).mapToState()
    }

    override fun getReactionsAssets(clientVersion: Int?): Flow<State<MessagesGetReactionsAssetsResponse>> = flowNewState {
        repository.getReactionsAssets(clientVersion).mapToState()
    }
}""")

print("VK reaction asset catalog is wired through service, repository and domain.")
