#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{rel}: expected one anchor, found {n}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# 1) Friend request name and ID contrast.
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
p = root / friends
s = p.read_text(encoding="utf-8")
s = s.replace(
"""                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }
                                        .joinToString(" ").ifBlank { "Пользователь VK" }
                                )""",
"""                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }
                                        .joinToString(" ").ifBlank { "Пользователь VK" },
                                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSurface,
                                    fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
                                )"""
)
s = s.replace(
"""                                    "VK ID: $id",
                                    style = androidx.compose.material3.MaterialTheme.typography.bodySmall
""",
"""                                    "VK ID: $id",
                                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant,
                                    style = androidx.compose.material3.MaterialTheme.typography.bodySmall
"""
)
if "color = androidx.compose.material3.MaterialTheme.colorScheme.onSurface," not in s:
    raise RuntimeError("Friend request contrast patch did not apply")
p.write_text(s, encoding="utf-8")

# 2) Profile heading and nickname use explicit light theme colors.
profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile_source = (root / profile).read_text(encoding="utf-8")
legacy_heading = 'Text("Моя страница", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)'
if legacy_heading in profile_source:
    patch(profile, legacy_heading,
          'Text("Моя страница", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.onBackground)')
    profile_source = (root / profile).read_text(encoding="utf-8")
elif 'Text("Моя страница", color = Color.White' in profile_source:
    print("Profile heading already uses explicit light text color.")
else:
    raise RuntimeError("Profile heading missing from generated screen.")
if "Профиль VK" in profile_source and "color = MaterialTheme.colorScheme.onSurfaceVariant" not in profile_source:
    raise RuntimeError("Profile subtitle must use a light theme color.")
if "state.fullName?.takeIf" not in profile_source or "color = Color.White" not in profile_source:
    raise RuntimeError("Profile cover name must retain high-contrast white text.")

# 3) Persistent YAGODKA privacy preferences.
patch("core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
'    const val KEY_GENERAL = "general"\n',
'    const val KEY_YAGODKA_NO_TYPING = "yagodka_no_typing"\n'
'    const val DEFAULT_YAGODKA_NO_TYPING = true\n'
'    const val KEY_GENERAL = "general"\n')
patch("core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
"    object General {\n",
"""    object YagodkaPrivacy {
        var noTypingIndicator: Boolean
            get() = get(SettingsKeys.KEY_YAGODKA_NO_TYPING, SettingsKeys.DEFAULT_YAGODKA_NO_TYPING)
            set(value) = put(SettingsKeys.KEY_YAGODKA_NO_TYPING, value)
    }

    object General {
""")
patch("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
"        val privacyList = listOf(privacyTitle, privacyReadMode)",
"""        val yagodkaNoTyping = SettingsItem.Switch(
            key = SettingsKeys.KEY_YAGODKA_NO_TYPING,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_NO_TYPING,
            title = UiText.Simple("Неписалка"),
            text = UiText.Simple("Настройка отключения индикатора набора; будет применяться к отправке статуса набора.")
        )
        val privacyList = listOf(privacyTitle, privacyReadMode, yagodkaNoTyping)""")
patch("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
"            SettingsKeys.KEY_USE_CONTACT_NAMES -> {",
"""            SettingsKeys.KEY_YAGODKA_NO_TYPING -> {
                AppSettings.YagodkaPrivacy.noTypingIndicator =
                    newValue as? Boolean ?: SettingsKeys.DEFAULT_YAGODKA_NO_TYPING
            }
            SettingsKeys.KEY_USE_CONTACT_NAMES -> {""")
# 3b) The composer already follows IME insets. Do not apply IME padding
# a second time to the reverse LazyColumn spacer (it creates a keyboard-sized gap).
patch("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt",
"""                    .navigationBarsPadding()
                    .imePadding()
            )
        }

        items(""",
"""                    .navigationBarsPadding()
            )
        }

        items(""")
 
# 4) Settings categories become navigable folders with a dedicated detail page.
rel = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
p = root / rel
s = p.read_text(encoding="utf-8")
if "import androidx.compose.foundation.clickable\n" not in s:
    a = "import androidx.compose.foundation.combinedClickable\n"
    if s.count(a) != 1: raise RuntimeError("Settings clickable import anchor missing")
    s = s.replace(a, a + "import androidx.compose.foundation.clickable\n", 1)
a = '    var settingsSearch by rememberSaveable { mutableStateOf("") }\n'
if s.count(a) != 1: raise RuntimeError("Settings search state anchor missing")
s = s.replace(a, a + '    var openedSectionKey by rememberSaveable { mutableStateOf<String?>(null) }\n', 1)
# Keep the account summary and search affordance on the root Settings page only.
s = s.replace(
"""            item {
                SettingsAccountCard(
                    name = accountName,
                    photoUrl = accountPhoto
                )
            }
""",
"""            if (openedSectionKey == null) {
                item {
                    SettingsAccountCard(
                        name = accountName,
                        photoUrl = accountPhoto
                    )
                }
            }
""", 1)
s = s.replace("            if (searchExpanded) {",
              "            if (openedSectionKey == null && searchExpanded) {", 1)
a = """    }

    Scaffold(
        modifier = Modifier.fillMaxSize(),
"""
if s.count(a) != 1: raise RuntimeError("Settings selected folder anchor missing")
s = s.replace(a, """    }
    val openedSection = sections.firstOrNull { it.title?.key == openedSectionKey }

    Scaffold(
        modifier = Modifier.fillMaxSize(),
""", 1)
s = s.replace('                        text = stringResource(id = R.string.title_settings),\n',
'                        text = openedSection?.title?.title ?: stringResource(id = R.string.title_settings),\n', 1)
s = s.replace(
"""                    IconButton(onClick = { handleIntent(SettingsIntent.BackClick) }) {
""",
"""                    IconButton(onClick = {
                        if (openedSectionKey != null) openedSectionKey = null
                        else handleIntent(SettingsIntent.BackClick)
                    }) {
""", 1)
old = """            items(items = visibleSections) { section ->
                section.title?.takeIf { it.isVisible }?.let { title ->
                    Text(
                        text = title.title,
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(start = 20.dp, end = 16.dp, top = 20.dp, bottom = 10.dp),
                        color = SettingsReferencePalette.Accent,
                        fontSize = 16.sp,
                        fontWeight = FontWeight.SemiBold
                    )
                }
                SettingsSectionCard(
                    items = section.items,
                    onClick = onSettingsItemClicked,
                    onLongClick = onSettingsItemLongClicked,
                    onChanged = onSettingsItemValueChanged
                )
            }
"""
new = """            if (openedSectionKey == null) {
                items(items = visibleSections) { section ->
                    SettingsFolderRow(
                        title = section.title?.title ?: "Дополнительно",
                        description = "Открыть параметры раздела",
                        onClick = { openedSectionKey = section.title?.key }
                    )
                }
            } else {
                item {
                    if (openedSection != null) {
                        SettingsSectionCard(
                            items = openedSection.items,
                            onClick = onSettingsItemClicked,
                            onLongClick = onSettingsItemLongClicked,
                            onChanged = onSettingsItemValueChanged
                        )
                    } else {
                        Text("Раздел не найден", color = SettingsReferencePalette.SecondaryText)
                    }
                }
            }
"""
if s.count(old) != 1: raise RuntimeError("Settings category rendering anchor missing")
s = s.replace(old, new, 1)
s = s.replace(
"""            item {
                SettingsSearchField(
                    value = settingsSearch,
                    onValueChange = { settingsSearch = it }
                )
            }
""",
"""            if (openedSectionKey == null) {
                item {
                    SettingsSearchField(
                        value = settingsSearch,
                        onValueChange = { settingsSearch = it }
                    )
                }
            }
""", 1)
s = s.replace("            if (visibleSections.isEmpty()) {",
              "            if (openedSectionKey == null && visibleSections.isEmpty()) {", 1)
folder = """
private fun settingsFolderIcon(title: String): Int {
    val value = title.lowercase()
    return when {
        "оформ" in value || "тем" in value -> R.drawable.ic_widgets_fill_round_24
        "уведом" in value -> R.drawable.ic_perm_phone_msg_fill_round_24
        "приват" in value || "безопас" in value -> R.drawable.ic_visibility_off_round_24
        "голос" in value || "voice" in value -> R.drawable.ic_mic_round_24
        "памят" in value || "данн" in value || "хран" in value -> R.drawable.ic_archive_fill_round_24
        "о прилож" in value || "информац" in value -> R.drawable.ic_info_round_24
        "сообщ" in value || "чат" in value -> R.drawable.ic_sms_round_24
        "лент" in value || "новост" in value -> R.drawable.ic_image_fill_round_24
        "друз" in value || "профил" in value -> R.drawable.ic_person_round_24
        "музык" in value -> R.drawable.ic_music_note_round_24
        "сообществ" in value -> R.drawable.ic_group_round_24
        else -> R.drawable.ic_settings_round_24
    }
}

@Composable
private fun SettingsFolderRow(title: String, description: String, onClick: () -> Unit) {
    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp)
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(22.dp),
        color = SettingsReferencePalette.Card
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 18.dp, vertical = 18.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                painter = painterResource(id = settingsFolderIcon(title)),
                contentDescription = null,
                tint = SettingsReferencePalette.Accent,
                modifier = Modifier.size(25.dp)
            )
            Column(modifier = Modifier.weight(1f).padding(start = 15.dp)) {
                Text(title, color = SettingsReferencePalette.PrimaryText,
                    fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                Text(description, color = SettingsReferencePalette.SecondaryText, fontSize = 13.sp)
            }
            Text("›", color = SettingsReferencePalette.SecondaryText, fontSize = 27.sp)
        }
    }
}

"""
a = "@Composable\nprivate fun SettingsSearchField("
if s.count(a) != 1: raise RuntimeError("Settings folder composable anchor missing")
s = s.replace(a, folder + a, 1)
p.write_text(s, encoding="utf-8")
print("YAGODKA final feedback pass applied.")


# 5) Native VK sticker favorites and sending.
def patch_once(rel, old, new, label):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if new in s:
        print(label + ": already applied")
        return
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{rel}: {label}: expected one anchor, found {n}: {old[:100]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

def append_to_class(rel, addition, label):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if label in s:
        print(label + ": already applied")
        return
    if rel.endswith("MessagesResponse.kt"):
        p.write_text(s.rstrip() + "\n\n" + addition + "\n", encoding="utf-8")
        return
    i = s.rfind("}")
    if i < 0:
        raise RuntimeError(f"{rel}: class terminator missing for {label}")
    p.write_text(s[:i] + "\n" + addition + "\n" + s[i:], encoding="utf-8")

patch_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/responses/MessagesResponse.kt",
    "import dev.meloda.fast.model.api.data.VkUserData\n",
    "import dev.meloda.fast.model.api.data.VkUserData\nimport dev.meloda.fast.model.api.data.VkStickerData\n",
    "favorite sticker response import"
)
patch_once(
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt",
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\n",
    "import dev.meloda.fast.model.api.responses.MessagesSendResponse\nimport dev.meloda.fast.model.api.data.VkStickerData\n",
    "favorite sticker service sticker data import"
)
append_to_class(
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt",
    """@FormUrlEncoded
    @POST("store.getFavoriteStickers")
    suspend fun getFavoriteStickers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<List<VkStickerData>>, RestApiError>""",
    "getFavoriteStickers"
)

patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepository.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "favorite sticker repository import"
)
patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepository.kt",
    "    suspend fun markAsRead(\n",
    "    suspend fun getFavoriteStickers(): ApiResult<List<VkStickerDomain>, RestApiErrorDomain>\n\n    suspend fun markAsRead(\n",
    "favorite sticker repository contract"
)
patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "favorite sticker repository implementation import"
)
patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt",
    "    override suspend fun markAsRead(\n",
    """    override suspend fun getFavoriteStickers(): ApiResult<List<VkStickerDomain>, RestApiErrorDomain> =
        withContext(Dispatchers.IO) {
            messagesService.getFavoriteStickers(mapOf("count" to "200")).mapApiResult(
                successMapper = { response ->
                    response.requireResponse().map { it.toDomain() }
                },
                errorMapper = { error -> error?.toDomain() }
            )
        }

    override suspend fun markAsRead(
""",
    "favorite sticker repository implementation"
)

patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepository.kt",
    "        formatData: VkMessage.FormatData?\n    ): ApiResult<MessagesSendResponse, RestApiErrorDomain>\n",
    "        formatData: VkMessage.FormatData?,\n        stickerId: Long? = null\n    ): ApiResult<MessagesSendResponse, RestApiErrorDomain>\n",
    "repository sticker send contract"
)
patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt",
    "        formatData: VkMessage.FormatData?\n    ): ApiResult<MessagesSendResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {\n",
    "        formatData: VkMessage.FormatData?,\n        stickerId: Long?\n    ): ApiResult<MessagesSendResponse, RestApiErrorDomain> = withContext(Dispatchers.IO) {\n",
    "repository sticker send implementation signature"
)
patch_once(
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/messages/MessagesRepositoryImpl.kt",
    "            formatData = formatData\n        )\n\n        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.send",
    "            formatData = formatData,\n            stickerId = stickerId\n        )\n\n        AccountRequestContext.withAccount(entityCache.bindToActiveAccount().accountId) { messagesService.send",
    "repository sticker send request"
)

patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCase.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "favorite sticker usecase import"
)
patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCase.kt",
    "        formatData: VkMessage.FormatData?\n    ): Flow<State<MessagesSendResponse>>\n",
    "        formatData: VkMessage.FormatData?,\n        stickerId: Long? = null\n    ): Flow<State<MessagesSendResponse>>\n",
    "usecase sticker send contract"
)
patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCase.kt",
    "    fun markAsRead(\n",
    "    fun getFavoriteStickers(): Flow<State<List<VkStickerDomain>>>\n\n    fun markAsRead(\n",
    "favorite sticker usecase contract"
)
patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "favorite sticker usecase implementation import"
)

patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt",
    "        formatData: VkMessage.FormatData?\n    ): Flow<State<MessagesSendResponse>> = flowNewState {\n",
    "        formatData: VkMessage.FormatData?,\n        stickerId: Long?\n    ): Flow<State<MessagesSendResponse>> = flowNewState {\n",
    "usecase sticker send implementation signature"
)
patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt",
    "            formatData = formatData\n        ).mapToState()\n",
    "            formatData = formatData,\n            stickerId = stickerId\n        ).mapToState()\n",
    "usecase sticker send request"
)
patch_once(
    "core/domain/src/main/kotlin/dev/meloda/fast/domain/MessagesUseCaseImpl.kt",
    "    override fun markAsRead(\n",
    """    override fun getFavoriteStickers(): Flow<State<List<VkStickerDomain>>> = flowNewState {
        repository.getFavoriteStickers().mapToState()
    }

    override fun markAsRead(
""",
    "favorite sticker usecase implementation"
)

patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "viewmodel sticker import"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    "    val imagesToPreload: StateFlow<List<String>>\n",
    "    val imagesToPreload: StateFlow<List<String>>\n    val favoriteStickers: StateFlow<List<VkStickerDomain>>\n",
    "viewmodel sticker state contract"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    "    fun onEmojiButtonLongClicked()\n",
    "    fun onEmojiButtonLongClicked()\n    fun onStickerSelected(sticker: VkStickerDomain)\n",
    "viewmodel sticker callback contract"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "viewmodel sticker implementation import"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "    override val imagesToPreload = MutableStateFlow<List<String>>(emptyList())\n",
    "    override val imagesToPreload = MutableStateFlow<List<String>>(emptyList())\n    override val favoriteStickers = MutableStateFlow<List<VkStickerDomain>>(emptyList())\n",
    "viewmodel sticker state"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "        eventsHandler.onMessageMarkAsNotSpam(::handleMessageMarkedAsNotSpam)\n",
    "        eventsHandler.onMessageMarkAsNotSpam(::handleMessageMarkedAsNotSpam)\n        loadFavoriteStickers()\n",
    "load favorite stickers at chat start"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "    override fun onNavigationConsumed() {\n",
    """    private fun loadFavoriteStickers() {
        messagesUseCase.getFavoriteStickers().listenValue(viewModelScope) { state ->
            // Favorite stickers are optional chat decoration. A malformed or
            // unavailable VK sticker response must not block message composition.
            state.processState(
                error = { },
                success = { stickers -> favoriteStickers.setValue { stickers } }
            )
        }
    }

    override fun onStickerSelected(sticker: VkStickerDomain) {
        messagesUseCase.sendMessage(
            peerId = screenState.value.convoId,
            randomId = Random.nextInt().toLong(),
            message = null,
            forward = null,
            attachments = null,
            formatData = null,
            stickerId = sticker.id
        ).listenValue(viewModelScope) { state ->
            state.processState(
                error = ::handleError,
                success = { loadMessagesHistory(offset = 0) }
            )
        }
    }

    override fun onNavigationConsumed() {
""",
    "native VK sticker send callback"
)

patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    "    onEmojiButtonLongClicked: () -> Unit = {},\n",
    "    onEmojiButtonLongClicked: () -> Unit = {},\n    onEmojiButtonClicked: () -> Unit = {},\n",
    "input bar VK sticker click callback"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
    """                            onClick = {
                                if (AppSettings.General.enableHaptic) {
                                    view.performHapticFeedback(
                                        HapticFeedbackConstantsCompat.REJECT
                                    )
                                }
                            },
                            onLongClick = {""",
    """                            onClick = {
                                onEmojiButtonClicked()
                                if (AppSettings.General.enableHaptic) {
                                    view.performHapticFeedback(
                                        HapticFeedbackConstantsCompat.REJECT
                                    )
                                }
                            },
                            onLongClick = {""",
    "wire VK sticker picker click"
)

patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    "    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()\n",
    "    val showKeyboard by viewModel.showKeyboard.collectAsStateWithLifecycle()\n    val favoriteStickers by viewModel.favoriteStickers.collectAsStateWithLifecycle()\n",
    "route favorite sticker state"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    "        showEmojiButton = AppSettings.General.showEmojiButton,\n",
    "        showEmojiButton = true,\n",
    "always show VK sticker button"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    "        showAttachmentButton = AppSettings.General.showAttachmentButton,\n",
    "        showAttachmentButton = true,\n",
    "always show chat attachment button"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    "        messages = messages.toImmutableList(),\n",
    "        messages = messages.toImmutableList(),\n        favoriteStickers = favoriteStickers.toImmutableList(),\n",
    "route favorite sticker list"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    "        onEmojiButtonLongClicked = viewModel::onEmojiButtonLongClicked,\n",
    "        onEmojiButtonLongClicked = viewModel::onEmojiButtonLongClicked,\n        onStickerSelected = viewModel::onStickerSelected,\n",
    "route sticker selection callback"
)

patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import androidx.compose.foundation.layout.Box\n",
    "import androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Box\nimport androidx.compose.foundation.layout.aspectRatio\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.heightIn\n",
    "sticker picker clickable import"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import androidx.compose.foundation.lazy.rememberLazyListState\n",
    "import androidx.compose.foundation.lazy.rememberLazyListState\nimport androidx.compose.foundation.lazy.grid.GridCells\nimport androidx.compose.foundation.lazy.grid.LazyVerticalGrid\nimport androidx.compose.foundation.lazy.grid.items\n",
    "sticker picker grid imports"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import androidx.compose.material3.MaterialTheme\n",
    "import androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.ModalBottomSheet\nimport androidx.compose.material3.Text\n",
    "sticker picker material imports"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import androidx.compose.ui.unit.LayoutDirection\n",
    "import androidx.compose.ui.layout.ContentScale\nimport androidx.compose.ui.unit.LayoutDirection\n",
    "sticker picker content scale import"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.VkStickerDomain\n",
    "sticker picker domain import"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import kotlinx.coroutines.launch\n",
    "import kotlinx.coroutines.launch\nimport coil.compose.AsyncImage\n",
    "sticker picker image import"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "    messages: ImmutableList<VkMessage> = emptyImmutableList(),\n",
    "    messages: ImmutableList<VkMessage> = emptyImmutableList(),\n    favoriteStickers: ImmutableList<VkStickerDomain> = emptyImmutableList(),\n",
    "sticker picker screen state"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "    onEmojiButtonLongClicked: () -> Unit = {},\n",
    "    onEmojiButtonLongClicked: () -> Unit = {},\n    onStickerSelected: (VkStickerDomain) -> Unit = {},\n",
    "sticker picker screen callback"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "    val hazeState = remember { HazeState(true) }\n",
    "    val hazeState = remember { HazeState(true) }\n    var showStickerPicker by remember { mutableStateOf(false) }\n",
    "sticker picker visibility state"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "                onEmojiButtonLongClicked = onEmojiButtonLongClicked,\n",
    "                onEmojiButtonLongClicked = onEmojiButtonLongClicked,\n                onEmojiButtonClicked = { showStickerPicker = true },\n",
    "input bar opens VK sticker picker"
)
patch_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    """            when {
                screenState.isLoading && messages.values.isEmpty() -> {""",
    """            if (showStickerPicker) {
                ModalBottomSheet(onDismissRequest = { showStickerPicker = false }) {
                    androidx.compose.foundation.layout.Column(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp)
                    ) {
                        Text(
                            text = "Стикеры VK",
                            style = MaterialTheme.typography.titleLarge,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                        Text(
                            text = "Избранное",
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(top = 8.dp, bottom = 12.dp)
                        )
                        if (favoriteStickers.values.isEmpty()) {
                            Text(
                                text = "В избранном VK пока нет стикеров. Добавьте наборы в избранное в своём аккаунте VK.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(vertical = 24.dp)
                            )
                        } else {
                            LazyVerticalGrid(
                                columns = GridCells.Fixed(4),
                                modifier = Modifier.fillMaxWidth().heightIn(max = 440.dp),
                                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp),
                                horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp)
                            ) {
                                items(favoriteStickers.values, key = { it.id }) { sticker ->
                                    androidx.compose.foundation.layout.Box(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .aspectRatio(1f)
                                            .clickable {
                                                showStickerPicker = false
                                                onStickerSelected(sticker)
                                            },
                                        contentAlignment = Alignment.Center
                                    ) {
                                        AsyncImage(
                                            model = sticker.getUrl(width = 128),
                                            contentDescription = "Стикер VK",
                                            contentScale = ContentScale.Fit,
                                            modifier = Modifier.fillMaxSize().padding(4.dp)
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }

            when {
                screenState.isLoading && messages.values.isEmpty() -> {""",
    "render VK favorite sticker picker"
)

print("Native VK sticker favorites, picker and sticker_id sending integration generated.")
