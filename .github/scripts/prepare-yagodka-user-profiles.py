#!/usr/bin/env python3
"""Wire real VK user IDs to the existing YAGODKA profile screen."""
from pathlib import Path
import re
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(rel, old, new, label):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{rel}: expected one {label} anchor, found {n}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

def patch_all(rel, old, new, label):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n < 1:
        raise RuntimeError(f"{rel}: expected at least one {label} anchor, found {n}")
    p.write_text(s.replace(old, new), encoding="utf-8")


def ensure_import(rel, line, anchor):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if line not in s:
        if s.count(anchor) != 1:
            raise RuntimeError(f"{rel}: import anchor missing")
        p.write_text(s.replace(anchor, anchor + line, 1), encoding="utf-8")

# Reuse LoadUserByIdUseCase/users.get; no new VK method is introduced.
state = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/model/ProfileScreenState.kt"
patch(state, "    val isOwnProfile: Boolean = true,\n",
      "    val isOwnProfile: Boolean = true,\n    val loadError: String? = null,\n", "profile error state")
vm = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt"
ensure_import(vm, "import dev.meloda.fast.data.UserConfig\n", "import dev.meloda.fast.data.processState\n")
patch(vm, "    private fun getLocalAccountInfo() {\n", """    fun loadProfile(userId: Long?) {
        if (userId == null || userId == UserConfig.userId) {
            screenState.setValue {
                ProfileScreenState.EMPTY.copy(isLoading = true, isOwnProfile = true)
            }
            getLocalAccountInfo()
            return
        }
        screenState.setValue {
            ProfileScreenState.EMPTY.copy(isLoading = true, isOwnProfile = false, userId = userId)
        }
        loadAccountInfo(userId)
    }

    private fun getLocalAccountInfo() {
""", "public profile loader")
patch(vm, "    private fun loadAccountInfo() {\n", "    private fun loadAccountInfo(userId: Long? = null) {\n", "profile loader parameter")
patch(vm, "            any = ::loadAccountInfo\n", "            any = { loadAccountInfo(null) }\n", "zero-argument local profile reload callback")
patch(vm, "            userId = null,\n            fields = VkConstants.PROFILE_USER_FIELDS,",
      "            userId = userId,\n            fields = VkConstants.PROFILE_USER_FIELDS,", "users.get user_id")
patch(vm, """                error = { error ->
                    // TODO: 12/07/2024, Danil Nikolaev: if local info is null then show error view
                },""",
      """                error = { error ->
                    screenState.setValue { old -> old.copy(isLoading = false, loadError = error.toString()) }
                },""", "profile error")
patch(vm, "                    loadProfileExtras(user.id)\n",
      """                    if (user.id == UserConfig.userId) {
                        loadProfileExtras(user.id)
                    } else {
                        screenState.setValue { old -> old.copy(friendAvatars = emptyList()) }
                        loadTargetProfilePhotos(user.id)
                    }
""", "target profile extras")
patch(vm, """        // photos.get is a public VK API method; absent/denied albums leave the grid empty.
        viewModelScope.launch {""",
      """        loadTargetProfilePhotos(userId)
    }

    private fun loadTargetProfilePhotos(userId: Long) {
        // Reuse the already registered photos.get endpoint for the requested profile.
        viewModelScope.launch {""", "target photo loader")

patch(vm, "                    val user = requireNotNull(response)\n",
      """                    val user = response ?: run {
                        screenState.setValue { old ->
                            old.copy(isLoading = false, loadError = "Профиль недоступен: пользователь не найден или закрыл доступ.")
                        }
                        return@processState
                    }
""", "missing/deleted profile handling")

# Add the parameterized destination beside the existing own Profile route.
route = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
ensure_import(route, "import androidx.compose.runtime.LaunchedEffect\n", "import androidx.compose.runtime.getValue\n")
patch(route, "    onMessageClicked: () -> Unit,\n", "    onMessageClicked: (Long) -> Unit,\n    onBack: () -> Unit = {},\n", "profile route callback")
patch(route, "            onMessageClicked = onMessageClicked,\n",
      "            onMessageClicked = onMessageClicked,\n            onBack = onBack,\n", "profile route forwarding")
patch(route, """            onOpenBirthdays = onOpenBirthdays,
            onOpenTools = onOpenTools,
            onOpenPrivacy = onOpenPrivacy
        )
    }
}""",
      """            onOpenBirthdays = onOpenBirthdays,
            onOpenTools = onOpenTools,
            onOpenPrivacy = onOpenPrivacy
        )
    }

    composable("profile/{userId}") { entry ->
        val userId = entry.arguments?.getString("userId")?.toLongOrNull()
        val viewModel: ProfileViewModel = activity.getViewModel()
        LaunchedEffect(userId) { viewModel.loadProfile(userId) }
        val screenState by viewModel.screenStateFlow.collectAsStateWithLifecycle()
        ProfileRoute(
            screenState = screenState,
            onSettingsButtonClicked = onSettingsButtonClicked,
            onPhotoClicked = onPhotoClicked,
            onMessageClicked = onMessageClicked,
            onBack = onBack,
            onOpenFriends = onOpenFriends,
            onOpenPhotos = onOpenPhotos,
            onOpenMusic = onOpenMusic,
            onOpenSubscriptions = onOpenSubscriptions,
            onOpenBirthdays = onOpenBirthdays,
            onOpenTools = onOpenTools,
            onOpenPrivacy = onOpenPrivacy,
            onRetry = { viewModel.loadProfile(userId) }
        )
    }
}""", "user profile route")
patch(route, """        val viewModel: ProfileViewModel = activity.getViewModel()
        val screenState by viewModel.screenStateFlow.collectAsStateWithLifecycle()

        ProfileRoute(""",
      """        val viewModel: ProfileViewModel = activity.getViewModel()
        LaunchedEffect(Unit) { viewModel.loadProfile(null) }
        val screenState by viewModel.screenStateFlow.collectAsStateWithLifecycle()

        ProfileRoute(""", "own profile reset")

# Mode-aware profile controls, no self-message action, and a retry state for missing/closed profiles.
screen = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
patch_all(screen, "    onMessageClicked: () -> Unit = {},\n",
      "    onMessageClicked: (Long) -> Unit = {},\n    onBack: () -> Unit = {},\n    onRetry: () -> Unit = {},\n", "profile route args")
patch(screen,
      "    ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools, onOpenPrivacy)\n",
      "    ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onBack, onRetry, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools, onOpenPrivacy)\n",
      "profile screen call")
patch(screen, "            item { ProfileCover(screenState, { showAppInfo = true }, onPhotoClicked) }",
      "            item { ProfileCover(screenState, { showAppInfo = true }, onPhotoClicked, onBack) }", "profile cover")
patch(screen, """                    Surface(
                        modifier = Modifier.weight(1f).height(48.dp).clickable(onClick = onMessageClicked),
                        shape = RoundedCornerShape(15.dp),
                        color = Color.Transparent
                    ) {
                        Box(Modifier.background(Brush.horizontalGradient(listOf(Pink, Purple, Violet))), contentAlignment = Alignment.Center) {
                            Text("Сообщение", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 15.sp)
                        }
                    }
                    if (!screenState.isOwnProfile""",
      """                    if (!screenState.isOwnProfile && screenState.userId != null) {
                        Surface(
                            modifier = Modifier.weight(1f).height(48.dp).clickable { onMessageClicked(screenState.userId) },
                            shape = RoundedCornerShape(15.dp),
                            color = Color.Transparent
                        ) {
                            Box(Modifier.background(Brush.horizontalGradient(listOf(Pink, Purple, Violet))), contentAlignment = Alignment.Center) {
                                Text("Сообщение", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 15.sp)
                            }
                        }
                    }
                    if (!screenState.isOwnProfile""", "foreign message button")
patch(screen, """            if (screenState.isLoading && screenState.fullName == null) {
                item { Box(Modifier.fillMaxWidth().padding(24.dp), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = Pink) } }
            }""",
      """            if (screenState.isLoading && screenState.fullName == null) {
                item { Box(Modifier.fillMaxWidth().padding(24.dp), contentAlignment = Alignment.Center) { CircularProgressIndicator(color = Pink) } }
            } else if (screenState.fullName.isNullOrBlank()) {
                item {
                    YagodkaPanel(Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                        contentPadding = PaddingValues(18.dp), shape = RoundedCornerShape(20.dp)) {
                        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text(screenState.loadError ?: "Профиль недоступен: пользователь не найден или закрыл доступ.", color = MainText)
                            TextButton(onClick = onRetry) { Text("Повторить", color = Pink) }
                        }
                    }
                }
            }""", "profile retry UI")
patch(screen, "private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit) {",
      "private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit, onBack: () -> Unit) {",
      "profile cover back")
patch(screen, """        Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp).padding(top = 22.dp, bottom = 14.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("Моя страница", color = Color.White, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
            Spacer(Modifier.weight(1f))
            Surface(Modifier.size(40.dp).clickable(onClick = onMenu), shape = CircleShape, color = Color(0x667A647F)) {
                Box(contentAlignment = Alignment.Center) { Text("⋯", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold) }
            }
        }""",
      """        Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp).padding(top = 22.dp, bottom = 14.dp), verticalAlignment = Alignment.CenterVertically) {
            if (state.isOwnProfile) {
                Text("Моя страница", color = Color.White, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
            } else {
                Text("‹ Назад", color = Color.White, fontWeight = FontWeight.SemiBold, fontSize = 16.sp,
                    modifier = Modifier.clickable(onClick = onBack))
            }
            Spacer(Modifier.weight(1f))
            if (state.isOwnProfile) {
                Surface(Modifier.size(40.dp).clickable(onClick = onMenu), shape = CircleShape, color = Color(0x667A647F)) {
                    Box(contentAlignment = Alignment.Center) { Text("⋯", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold) }
                }
            }
        }""", "profile cover own/foreign header")

# Propagate a profile callback through the existing friends navigation chain.
nav = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/navigation/FriendsNavigation.kt"
patch(nav, "    onMessageClicked: (userId: Long) -> Unit,\n",
      "    onMessageClicked: (userId: Long) -> Unit,\n    onProfileClicked: (userId: Long) -> Unit = {},\n", "friends nav callback")
patch(nav, "            onMessageClicked = onMessageClicked,\n            onScrolledToTop = onScrolledToTop",
      "            onMessageClicked = onMessageClicked,\n            onProfileClicked = onProfileClicked,\n            onScrolledToTop = onScrolledToTop", "friends route callback")
rootFriends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/RootFriendsScreen.kt"
patch(rootFriends, "    onMessageClicked: (userid: Long) -> Unit,\n    onScrolledToTop: () -> Unit,",
      "    onMessageClicked: (userid: Long) -> Unit,\n    onProfileClicked: (userid: Long) -> Unit = {},\n    onScrolledToTop: () -> Unit,", "friends route profile callback")
# RootFriendsScreen is normalized by earlier UI generators; preserve its current indentation.
root_friends_path = root / rootFriends
root_friends_source = root_friends_path.read_text(encoding="utf-8")
root_friends_source, pager_callback_count = re.subn(
    r"(?m)^(\\s*)onMessageClicked = onMessageClicked,\\n(\\s*)setCanScrollBackward =",
    lambda match: match.group(1) + "onMessageClicked = onMessageClicked,\\n" + match.group(2) + "onProfileClicked = onProfileClicked,\\n" + match.group(2) + "setCanScrollBackward =",
    root_friends_source,
    count=1
)
if pager_callback_count == 0 and "onProfileClicked = onProfileClicked" not in root_friends_source:
    raise RuntimeError(f"{rootFriends}: friends pager callback anchor missing")
root_friends_path.write_text(root_friends_source, encoding="utf-8")
friendsScreen = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt"
patch(friendsScreen, "    onMessageClicked: (userid: Long) -> Unit = {},\n",
      "    onMessageClicked: (userid: Long) -> Unit = {},\n    onProfileClicked: (userid: Long) -> Unit = {},\n", "friends screen callback")
patch(friendsScreen, "                    onMessageClicked = onMessageClicked,\n                    setCanScrollBackward =",
      "                    onMessageClicked = onMessageClicked,\n                    onProfileClicked = onProfileClicked,\n                    setCanScrollBackward =", "friends list callback")
friendItem = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt"
patch(friendItem,
      """                    .clickable {
                        friend.photo400Orig
                            ?.extractUrl()
                            ?.let(onPhotoClicked)
                    },""",
      """                    .clickable { onProfileClicked(friend) },""",
      "friend avatar profile navigation")
friendsList = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
patch(friendsList, "    onMessageClicked: (userid: Long) -> Unit,\n",
      "    onMessageClicked: (userid: Long) -> Unit,\n    onProfileClicked: (userid: Long) -> Unit = {},\n", "friends list callback")
# FriendItem profile callbacks are installed by prepare-yagodka-friends-details-qr.py.
friends_list_path = root / friendsList
friends_list_source = friends_list_path.read_text(encoding="utf-8")
friend_item_calls = 0

def route_friend_item(match):
    global friend_item_calls
    body = match.group(1)
    if "onToggleImportant = toggleImportant" not in body:
        return match.group(0)
    friend_item_calls += 1
    body = re.sub(r"\s*onProfileClicked\s*=\s*\{[^}]*\},?", "", body)
    body = body.replace(
        "onToggleImportant = toggleImportant",
        "onToggleImportant = toggleImportant,\n                    onProfileClicked = { friend -> onProfileClicked(friend.userId) }"
    )
    return "FriendItem(" + body + "\n)"

friends_list_source = re.sub(
    r"FriendItem\((.*?)\n\s*\)",
    route_friend_item,
    friends_list_source,
    flags=re.DOTALL
)
if friend_item_calls != 2:
    raise RuntimeError(f"FriendsList: expected two friend item call sites, found {friend_item_calls}")
friends_list_path.write_text(friends_list_source, encoding="utf-8")
ensure_import(friendsList, "import androidx.compose.foundation.clickable\n", "import androidx.compose.foundation.layout.Arrangement\n")
patch(friendsList, """                            AsyncImage(
                                model = request["photo_100"] as? String,
                                contentDescription = null,
                                modifier = Modifier.size(44.dp).clip(CircleShape)
                            )""",
      """                            AsyncImage(
                                model = request["photo_100"] as? String,
                                contentDescription = null,
                                modifier = Modifier.size(44.dp).clip(CircleShape).clickable { onProfileClicked(id) }
                            )""", "request avatar")
patch(friendsList, """                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }""",
      """                            Column(modifier = Modifier.weight(1f).clickable { onProfileClicked(id) }) {
                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }""", "request name")
patch(friendsList, """                                    modifier = Modifier.size(48.dp).clip(CircleShape)
                                )
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(listOfNotNull(person["first_name"] as? String, person["last_name"] as? String).joinToString(" "))""",
      """                                    modifier = Modifier.size(48.dp).clip(CircleShape).clickable { onProfileClicked(id) }
                                )
                                Column(modifier = Modifier.weight(1f).clickable { onProfileClicked(id) }) {
                                    Text(listOfNotNull(person["first_name"] as? String, person["last_name"] as? String).joinToString(" "))""", "people search result")
patch(friendsList, """                                modifier = Modifier.size(52.dp).clip(CircleShape)
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(listOfNotNull(person["first_name"] as? String, person["last_name"] as? String).joinToString(" "))""",
      """                                modifier = Modifier.size(52.dp).clip(CircleShape).clickable { onProfileClicked(id) }
                            )
                            Column(modifier = Modifier.weight(1f).clickable { onProfileClicked(id) }) {
                                Text(listOfNotNull(person["first_name"] as? String, person["last_name"] as? String).joinToString(" "))""", "friend suggestions")
# MainScreen uses the existing profile destination and preserves the previous list in the back stack.
main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
patch(main, "                                onMessageClicked = onMessageClicked,\n                                onScrolledToTop = {",
      "                                onMessageClicked = onMessageClicked,\n                                onProfileClicked = { userId -> navController.navigate(\"profile/$userId\") },\n                                onScrolledToTop = {", "friends to profile route")
patch(main, "                                onMessageClicked = { currentUserId?.let(onMessageClicked) },",
      "                                onMessageClicked = onMessageClicked,\n                                onBack = { navController.popBackStack() },", "profile actions")
# Request the cover field that the existing users.get parser already understands.
vk_constants = "core/common/src/main/kotlin/dev/meloda/fast/common/VkConstants.kt"
patch(vk_constants,
      '"$USER_FIELDS,counters,city,career,friend_status"',
      '"$USER_FIELDS,counters,city,career,friend_status,cover"',
      "profile cover field")

# Feed authors are real user IDs on positive owners; route them in-app, never to a browser.
discovery = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
patch(discovery,
      "fun YagodkaDiscoveryScreen(initialTab: Int = 0) {",
      "fun YagodkaDiscoveryScreen(initialTab: Int = 0, onOpenProfile: (Long) -> Unit = {}) {",
      "discovery profile callback")
patch(discovery,
      """                            onAuthorClick = {
                                val ownerId = row.postOwnerId ?: 0L
                                val profileUrl = if (ownerId < 0) "https://vk.com/club${-ownerId}" else "https://vk.com/id${ownerId}"
                                android.widget.Toast.makeText(yagodkaSafeContext, "Внешний переход отключён: откройте соответствующий раздел Ягодки", android.widget.Toast.LENGTH_SHORT).show()
                            },""",
      """                            onAuthorClick = {
                                row.postOwnerId?.takeIf { it > 0L }?.let(onOpenProfile)
                            },""",
      "feed author in-app profile")
# Discovery people-search cards and notifications expose a user profile only when
# the payload contains a real positive from_id/user id.
patch(discovery,
      """                                url = "https://vk.com/id$id",
                                imageUrl = item["photo_100"] as? String
                            )""",
      """                                url = "https://vk.com/id$id",
                                imageUrl = item["photo_100"] as? String,
                                postOwnerId = id
                            )""",
      "discovery people search user ID")
patch(discovery,
      """                                (item["text"] as? String).orEmpty().ifBlank { "Событие аккаунта VK" })""",
      """                                (item["text"] as? String).orEmpty().ifBlank { "Событие аккаунта VK" },
                                postOwnerId = (item["from_id"] as? Number)?.toLong()?.takeIf { it > 0L })""",
      "notification actor user ID")
patch(discovery,
      """                        } else if (row.url != null) Modifier.clickable {
                            Toast.makeText(context, "Внутренний просмотр этого материала ещё подключается. Внешний переход отключён.", Toast.LENGTH_SHORT).show()
                        } else Modifier""",
      """                        } else if (row.postOwnerId != null &&
                            (row.key.startsWith("person_") || row.key.startsWith("notification_"))) {
                            Modifier.clickable { onOpenProfile(row.postOwnerId) }
                        } else if (row.url != null) Modifier.clickable {
                            Toast.makeText(context, "Внутренний просмотр этого материала ещё подключается. Внешний переход отключён.", Toast.LENGTH_SHORT).show()
                        } else Modifier""",
      "discovery people and notification profile click")

main_source = (root / main).read_text(encoding="utf-8")
discovery_calls = list(re.finditer(r"YagodkaDiscoveryScreen\s*\([^)]*\)", main_source))
if not discovery_calls:
    raise RuntimeError("MainScreen: YagodkaDiscoveryScreen call was not found")
match = discovery_calls[-1]
call_args = match.group(0)[match.group(0).find("(") + 1:-1].strip()
replacement = "YagodkaDiscoveryScreen(" + call_args + (", " if call_args else "") + 'onOpenProfile = { userId -> navController.navigate("profile/$userId") })'
main_source = main_source[:match.start()] + replacement + main_source[match.end():]
(root / main).write_text(main_source, encoding="utf-8")

# Chat header: keep the existing chat-materials click on the rest of the toolbar,
# while the avatar/name row opens a one-to-one user's in-app profile.
topbar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
patch(topbar,
      "    onTopBarClicked: () -> Unit = {},\n",
      "    onTopBarClicked: () -> Unit = {},\n    onProfileClicked: () -> Unit = {},\n    canOpenProfile: Boolean = false,\n",
      "chat topbar profile callback")
patch(topbar,
      """            Row(
//                modifier = Modifier.weight(1f),
                verticalAlignment = Alignment.CenterVertically
            ) {""",
      """            Row(
                modifier = if (canOpenProfile && !isPeerAccount && !isMessagesSelecting && !isEditing) Modifier.clickable(onClick = onProfileClicked) else Modifier,
                verticalAlignment = Alignment.CenterVertically
            ) {""",
      "chat identity row click")
container = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt"
patch(container,
      "    onTopBarClicked: () -> Unit = {},\n",
      "    onTopBarClicked: () -> Unit = {},\n    onProfileClicked: () -> Unit = {},\n    canOpenProfile: Boolean = false,\n",
      "chat topbar container callback")
patch(container,
      "            onTopBarClicked = onTopBarClicked,\n",
      "            onTopBarClicked = onTopBarClicked,\n            onProfileClicked = onProfileClicked,\n            canOpenProfile = canOpenProfile,\n",
      "chat topbar callback forwarding")
history = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
ensure_import(history, "import dev.meloda.fast.model.api.PeerType\n", "import dev.meloda.fast.model.api.domain.VkMessage\n")
patch(history,
      "    onTopBarClicked: () -> Unit = {},\n",
      "    onTopBarClicked: () -> Unit = {},\n    onOpenProfile: (Long) -> Unit = {},\n",
      "messages history profile callback")
patch(history,
      "                onTopBarClicked = onTopBarClicked,\n",
      """                onTopBarClicked = onTopBarClicked,
                canOpenProfile = screenState.convo.peerType == PeerType.USER && screenState.convoId != UserConfig.userId,
                onProfileClicked = { onOpenProfile(screenState.convoId) },
""",
      "chat header profile destination")
route_history = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
patch(route_history,
      "    onNavigateToPhotoViewer: (images: List<String>, index: Int) -> Unit,\n",
      "    onNavigateToPhotoViewer: (images: List<String>, index: Int) -> Unit,\n    onOpenProfile: (Long) -> Unit = {},\n",
      "messages history route callback")
patch(route_history,
      "        onTopBarClicked = viewModel::onTopBarClicked,\n",
      "        onTopBarClicked = viewModel::onTopBarClicked,\n        onOpenProfile = onOpenProfile,\n",
      "messages history profile forwarding")
nav_history = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/navigation/MessagesHistoryNavigation.kt"
patch(nav_history,
      "    onNavigateToPhotoViewer: (images: List<String>, index: Int) -> Unit,\n",
      "    onNavigateToPhotoViewer: (images: List<String>, index: Int) -> Unit,\n    onOpenProfile: (Long) -> Unit = {},\n",
      "messages history navigation callback")
patch(nav_history,
      "            onNavigateToPhotoViewer = onNavigateToPhotoViewer\n",
      "            onNavigateToPhotoViewer = onNavigateToPhotoViewer,\n            onOpenProfile = onOpenProfile\n",
      "messages history navigation forwarding")
# Register the same ProfileScreen route only for source variants that still own RootScreen.
# The current YAGODKA app uses MainActivity navigation; RootScreen was retired.
root_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
if (root / root_screen).exists():
    root_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
    ensure_import(root_screen, "import androidx.appcompat.app.AppCompatActivity\n", "import androidx.activity.compose.LocalActivity\n")
    ensure_import(root_screen, "import dev.meloda.fast.profile.navigation.profileScreen\n", "import dev.meloda.fast.navigation.mainScreen\n")
    patch(root_screen,
          """                            messagesHistoryScreen(
                                    onError = viewModel::onError,""",
          """                            (activity as? AppCompatActivity)?.let { profileActivity ->
                                    profileScreen(
                                        activity = profileActivity,
                                        onSettingsButtonClicked = navController::navigateToSettings,
                                        onPhotoClicked = { url ->
                                            photoViewerInfo = PhotoViewArguments(
                                                imageUrls = listOf(url),
                                                selectedIndex = null,
                                                cacheDirPath = context.applicationContext.cacheDir.path
                                            )
                                        },
                                        onMessageClicked = navController::navigateToMessagesHistory,
                                        onBack = navController::navigateUp,
                                        onOpenFriends = { navController.navigate(Main) },
                                        onOpenPhotos = {},
                                        onOpenMusic = {},
                                        onOpenSubscriptions = {}
                                    )
                                }
    
                                messagesHistoryScreen(
                                    onError = viewModel::onError,""",
          "root profile destination")
    patch(root_screen,
          """                                onNavigateToPhotoViewer = { photos, index ->
                                        photoViewerInfo = PhotoViewArguments(
                                            imageUrls = photos,
                                            selectedIndex = index,
                                            cacheDirPath = context.applicationContext.cacheDir.path
                                        )
                                    }
    """,
          """                                onNavigateToPhotoViewer = { photos, index ->
                                        photoViewerInfo = PhotoViewArguments(
                                            imageUrls = photos,
                                            selectedIndex = index,
                                            cacheDirPath = context.applicationContext.cacheDir.path
                                        )
                                    },
                                    onOpenProfile = { userId -> navController.navigate("profile/$userId") }
    """,
          "root chat-to-profile navigation")

# Conversation list identity: the row still opens the chat; only the avatar/name
# opens a one-to-one user's profile. VK group peer IDs (>= 2,000,000,000) are excluded.
convo_item = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
ensure_import(convo_item, "import dev.meloda.fast.model.api.PeerType\n", "import dev.meloda.fast.ui.model.vk.ConvoOption\n")
ensure_import(convo_item, "import androidx.compose.foundation.clickable\n", "import androidx.compose.foundation.combinedClickable\n")
patch(convo_item,
      "    convo: UiConvo,\n    modifier: Modifier = Modifier",
      "    convo: UiConvo,\n    onProfileClicked: (Long) -> Unit = {},\n    modifier: Modifier = Modifier",
      "conversation item profile callback")
patch(convo_item,
      "                Box(modifier = Modifier.size(48.dp)) {",
      """                Box(modifier = Modifier.size(48.dp).then(
                    if (!isUserAccount && convo.peerType == PeerType.USER) Modifier.clickable { onProfileClicked(convo.id) }
                    else Modifier
                )) {""",
      "conversation avatar profile click")
patch(convo_item,
      """                    Text(
                        text = localMeta?.alias?.takeIf { it.isNotBlank() } ?: convo.title,
                        minLines = 1,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontSize = 15.sp,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold,
                            lineHeight = 18.sp
                        ),
                        color = Color.White,
""",
      """                    Text(
                        text = localMeta?.alias?.takeIf { it.isNotBlank() } ?: convo.title,
                        modifier = if (!isUserAccount && convo.peerType == PeerType.USER) Modifier.clickable { onProfileClicked(convo.id) } else Modifier,
                        minLines = 1,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontSize = 15.sp,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold,
                            lineHeight = 18.sp
                        ),
                        color = Color.White,
""",
      "conversation title profile click")
convos_list = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt"
patch(convos_list,
      "    padding: PaddingValues\n",
      "    padding: PaddingValues,\n    onProfileClicked: (Long) -> Unit = {}\n",
      "conversations list profile callback")
patch(convos_list,
      "                convo = convo,\n",
      "                convo = convo,\n                onProfileClicked = onProfileClicked,\n",
      "conversation item callback forwarding")
convos_screen = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
patch(convos_screen,
      "    isArchive: Boolean,\n",
      "    isArchive: Boolean,\n    onProfileClicked: (Long) -> Unit = {},\n",
      "conversations screen profile callback")
patch(convos_screen,
      "                padding = padding\n",
      "                padding = padding,\n                onProfileClicked = onProfileClicked\n",
      "conversations list callback forwarding")
convos_route = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosRoute.kt"
patch(convos_route,
      "    isArchive: Boolean,\n",
      "    isArchive: Boolean,\n    onProfileClicked: (Long) -> Unit = {},\n",
      "conversations route profile callback")
patch(convos_route,
      "        isArchive = isArchive,\n",
      "        isArchive = isArchive,\n        onProfileClicked = onProfileClicked,\n",
      "conversations screen callback forwarding")
convos_nav = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/navigation/ConvosNavigation.kt"
patch(convos_nav,
      "        isArchive = viewModel.filter == ConvosFilter.ARCHIVE,\n",
      """        isArchive = viewModel.filter == ConvosFilter.ARCHIVE,
        onProfileClicked = { userId -> navController.navigate("profile/$userId") },
""",
      "conversation list in-app profile navigation")

# Some upstream profile variants already carry a subset of the fields added by
# prepare-yagodka-profile-data.py. Normalize duplicate named arguments in copy()
# calls so the generated Kotlin remains valid across the pinned source variants.
vm_path = root / vm
vm_source = vm_path.read_text(encoding="utf-8")
copy_pattern = re.compile(r"old\.copy\((.*?)\n\s*\)", re.DOTALL)
def dedupe_copy(match):
    body = match.group(1)
    seen = set()
    kept = []
    for line in body.splitlines():
        arg = re.match(r"(\s*)([A-Za-z_]\w*)\s*=", line)
        if arg:
            name = arg.group(2)
            if name in seen:
                continue
            seen.add(name)
        kept.append(line)
    return "old.copy(" + "\n".join(kept) + "\n)"
vm_source = copy_pattern.sub(dedupe_copy, vm_source)
vm_path.write_text(vm_source, encoding="utf-8")

print("Friends, requests, people search/suggestions, feed authors, conversation rows and chat headers use profile/{userId}.")
