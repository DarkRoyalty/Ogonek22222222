#!/usr/bin/env python3
"""Load purchased VK sticker packs and expose their native sticker IDs to chat UI."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: {label}: expected one anchor, found {count}: {old[:140]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def append_file(relative: str, content: str, marker: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if marker in source:
        return
    path.write_text(source.rstrip() + "\n\n" + content + "\n", encoding="utf-8")


# VK may omit product_id inside individual sticker objects returned by store.getProducts.
# The enclosing product already carries the authoritative product ID.
sticker_data = "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkStickerData.kt"
patch(
    sticker_data,
    '@Json(name = "product_id") val productId: Long,',
    '@Json(name = "product_id") val productId: Long = 0L,',
    "optional sticker product id for store responses"
)

# VK message history may include sticker_pack_preview objects without can_purchase.
# This flag is only informational in the preview model, so default it safely.
sticker_preview = "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkStickerPackPreviewData.kt"
patch(
    sticker_preview,
    "    val can_purchase: Boolean,",
    "    val can_purchase: Boolean = false,",
    "optional can_purchase flag in message sticker pack previews"
)

# Response models: store.getProducts returns purchased products with sticker arrays.
responses = "core/model/src/main/kotlin/dev/meloda/fast/model/api/responses/MessagesResponse.kt"
# The earlier favorite-sticker stage already adds VkStickerData.
# Keep this stage safe if that import is present, and add it only if absent.
response_source = (root / responses).read_text(encoding="utf-8")
sticker_import = "import dev.meloda.fast.model.api.data.VkStickerData\n"
if response_source.count(sticker_import) == 0:
    patch(
        responses,
        "import dev.meloda.fast.model.api.data.VkMessageData\n",
        "import dev.meloda.fast.model.api.data.VkMessageData\n" + sticker_import,
        "sticker data model import"
    )
elif response_source.count(sticker_import) != 1:
    raise RuntimeError(f"{responses}: expected exactly one VkStickerData import")
append_file(
    responses,
    """@JsonClass(generateAdapter = true)
data class StoreGetStickerPacksResponse(
    val count: Int,
    val items: List<StoreStickerPackData>
)

@JsonClass(generateAdapter = true)
data class StoreStickerPackData(
    val id: Long,
    val title: String?,
    val stickers: List<VkStickerData>?
)""",
    "data class StoreGetStickerPacksResponse"
)

domain = root / "core/model/src/main/kotlin/dev/meloda/fast/model/api/domain/VkStickerPackDomain.kt"
domain.parent.mkdir(parents=True, exist_ok=True)
if not domain.exists():
    domain.write_text(
        """package dev.meloda.fast.model.api.domain

data class VkStickerPackDomain(
    val id: Long,
    val title: String,
    val stickers: List<VkStickerDomain>,
    val previewUrl: String?
)
""",
        encoding="utf-8"
    )

service = "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt"
patch(
    service,
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\nimport dev.meloda.fast.model.api.responses.StoreGetStickerPacksResponse\n",
    "sticker pack service response import"
)
patch(
    service,
    """    suspend fun getMessageReadPeers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetReadPeersResponse>, RestApiError>
""",
    """    suspend fun getMessageReadPeers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<MessagesGetReadPeersResponse>, RestApiError>

    @FormUrlEncoded
    @POST("store.getProducts")
    suspend fun getPurchasedStickerPacks(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<StoreGetStickerPacksResponse>, RestApiError>
""",
    "purchased sticker packs endpoint"
)

repository = "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepository.kt"
patch(
    repository,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "sticker pack repository import"
)
patch(
    repository,
    "    suspend fun getFavoriteStickers(): ApiResult<List<VkStickerDomain>, RestApiErrorDomain>\n",
    """    suspend fun getFavoriteStickers(): ApiResult<List<VkStickerDomain>, RestApiErrorDomain>
    suspend fun getPurchasedStickerPacks(): ApiResult<List<VkStickerPackDomain>, RestApiErrorDomain>
""",
    "sticker pack repository contract"
)

repository_impl = "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt"
patch(
    repository_impl,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "sticker pack repository implementation import"
)
patch(
    repository_impl,
    "    override suspend fun getFavoriteStickers(): ApiResult<List<VkStickerDomain>, RestApiErrorDomain> =\n",
    """    override suspend fun getPurchasedStickerPacks(): ApiResult<List<VkStickerPackDomain>, RestApiErrorDomain> =
        withContext(Dispatchers.IO) {
            messagesService.getPurchasedStickerPacks(
                mapOf(
                    "type" to "stickers",
                    "filters" to "purchased",
                    "extended" to "1"
                )
            ).mapApiResult(
                successMapper = { response ->
                    response.requireResponse().items.map { product ->
                        VkStickerPackDomain(
                            id = product.id,
                            title = product.title?.takeIf { it.isNotBlank() } ?: "Набор \${product.id}",
                            stickers = product.stickers.orEmpty().map { sticker ->\n                                sticker.copy(\n                                    productId = sticker.productId.takeIf { it > 0L } ?: product.id\n                                ).toDomain()\n                            },
                            previewUrl = product.stickers.orEmpty().firstNotNullOfOrNull {
                                it.images?.firstOrNull()?.url
                            }
                        )
                    }
                },
                errorMapper = { error -> error?.toDomain() }
            )
        }

    override suspend fun getFavoriteStickers(): ApiResult<List<VkStickerDomain>, RestApiErrorDomain> =
""",
    "purchased sticker pack repository implementation"
)

use_case = "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCase.kt"
patch(
    use_case,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "sticker pack usecase import"
)
patch(
    use_case,
    "    fun getFavoriteStickers(): Flow<State<List<VkStickerDomain>>>\n",
    """    fun getFavoriteStickers(): Flow<State<List<VkStickerDomain>>>
    fun getPurchasedStickerPacks(): Flow<State<List<VkStickerPackDomain>>>
""",
    "sticker pack usecase contract"
)

use_case_impl = "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt"
patch(
    use_case_impl,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "sticker pack usecase implementation import"
)
patch(
    use_case_impl,
    "    override fun getFavoriteStickers(): Flow<State<List<VkStickerDomain>>> = flowNewState {\n",
    """    override fun getPurchasedStickerPacks(): Flow<State<List<VkStickerPackDomain>>> = flowNewState {
        repository.getPurchasedStickerPacks().mapToState()
    }

    override fun getFavoriteStickers(): Flow<State<List<VkStickerDomain>>> = flowNewState {
""",
    "purchased sticker pack usecase implementation"
)

vm_interface = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt"
patch(
    vm_interface,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "sticker pack viewmodel import"
)
patch(
    vm_interface,
    "    val favoriteStickers: StateFlow<List<VkStickerDomain>>\n",
    "    val favoriteStickers: StateFlow<List<VkStickerDomain>>\n    val stickerPacks: StateFlow<List<VkStickerPackDomain>>\n",
    "sticker pack viewmodel state contract"
)

vm = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
patch(
    vm,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "sticker pack viewmodel implementation import"
)
patch(
    vm,
    "    override val favoriteStickers = MutableStateFlow<List<VkStickerDomain>>(emptyList())\n",
    "    override val favoriteStickers = MutableStateFlow<List<VkStickerDomain>>(emptyList())\n    override val stickerPacks = MutableStateFlow<List<VkStickerPackDomain>>(emptyList())\n",
    "sticker pack viewmodel state"
)
patch(
    vm,
    "        loadFavoriteStickers()\n",
    "        loadFavoriteStickers()\n        loadPurchasedStickerPacks()\n",
    "load purchased sticker packs with chat"
)
patch(
    vm,
    "    private fun loadFavoriteStickers() {\n",
    """    private fun loadPurchasedStickerPacks() {
        messagesUseCase.getPurchasedStickerPacks().listenValue(viewModelScope) { state ->
            // Sticker packs are optional UI data. A VK response without a product_id
            // must not surface a blocking/global error over the chat composer.
            state.processState(
                error = { },
                success = { packs -> stickerPacks.setValue { packs } }
            )
        }
    }

    private fun loadFavoriteStickers() {
""",
    "purchased sticker pack loading"
)

route = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
patch(
    route,
    "    val favoriteStickers by viewModel.favoriteStickers.collectAsStateWithLifecycle()\n",
    "    val favoriteStickers by viewModel.favoriteStickers.collectAsStateWithLifecycle()\n    val stickerPacks by viewModel.stickerPacks.collectAsStateWithLifecycle()\n",
    "route sticker pack state"
)
patch(
    route,
    "        favoriteStickers = favoriteStickers.toImmutableList(),\n",
    "        favoriteStickers = favoriteStickers.toImmutableList(),\n        stickerPacks = stickerPacks.toImmutableList(),\n",
    "route sticker pack data"
)

screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
patch(
    screen,
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "import dev.meloda.fast.model.api.domain.VkStickerDomain\nimport dev.meloda.fast.model.api.domain.VkStickerPackDomain\n",
    "screen sticker pack import"
)
patch(
    screen,
    "    favoriteStickers: ImmutableList<VkStickerDomain> = emptyImmutableList(),\n",
    "    favoriteStickers: ImmutableList<VkStickerDomain> = emptyImmutableList(),\n    stickerPacks: ImmutableList<VkStickerPackDomain> = emptyImmutableList(),\n",
    "screen sticker pack state"
)
patch(
    screen,
    "    var selectedEmojiCategory by remember { mutableStateOf(\"Недавние\") }\n",
    "    var selectedEmojiCategory by remember { mutableStateOf(\"Недавние\") }\n    var selectedStickerPackId by remember { mutableStateOf<Long?>(null) }\n",
    "selected sticker pack UI state"
)
patch(
    screen,
    """                        } else if (favoriteStickers.values.isEmpty()) {
                            Text(
                                text = "В избранном VK пока нет стикеров. Добавьте наборы в избранное в своём аккаунте VK.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(vertical = 24.dp)
                            )
                        } else {
                            LazyVerticalGrid(
""",
    """                        } else {
                            androidx.compose.foundation.layout.Row(
                                modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                                horizontalArrangement = Arrangement.spacedBy(4.dp)
                            ) {
                                TextButton(onClick = { selectedStickerPackId = null }) {
                                    Text(
                                        "Избранное",
                                        color = if (selectedStickerPackId == null)
                                            MaterialTheme.colorScheme.primary
                                        else MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                                stickerPacks.values.forEach { pack ->
                                    TextButton(onClick = { selectedStickerPackId = pack.id }) {
                                        Text(
                                            pack.title,
                                            color = if (selectedStickerPackId == pack.id)
                                                MaterialTheme.colorScheme.primary
                                            else MaterialTheme.colorScheme.onSurfaceVariant,
                                            maxLines = 1
                                        )
                                    }
                                }
                            }
                            val selectedStickerList = if (selectedStickerPackId == null) {
                                favoriteStickers.values
                            } else {
                                stickerPacks.values.firstOrNull { it.id == selectedStickerPackId }?.stickers.orEmpty()
                            }
                            if (selectedStickerList.isEmpty()) {
                                Text(
                                    if (stickerPacks.values.isEmpty() && favoriteStickers.values.isEmpty())
                                        "У аккаунта VK пока нет доступных наборов стикеров."
                                    else "В этом наборе пока нет стикеров.",
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.padding(vertical = 24.dp)
                                )
                            } else {
                            LazyVerticalGrid(
""",
    "show purchased sticker pack selector"
)
patch(
    screen,
    "                                items(favoriteStickers.values, key = { it.id }) { sticker ->\n",
    "                                items(selectedStickerList, key = { it.id }) { sticker ->\n",
    "render selected sticker pack items"
)
patch(
    screen,
    """                            }
                        }
                    }
                }
            }

            when {
""",
    """                            }
                            }
                        }
                    }
                }
            }

            when {
""",
    "close selected sticker list state"
)

print("Purchased VK sticker packs, pack selection, sticker previews and native sticker_id sending are wired.")
