#!/usr/bin/env python3
"""Verify VK profile layout, nullable live state, preserved routes and VK Video exclusion."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
checks = {
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/model/ProfileScreenState.kt": (
        "friendsCount: Int?", "mutualFriendsCount: Int?", "followersCount: Int?",
        "isOwnProfile: Boolean = true", "loadError: String?",
        "city: String?", "workplace: String?", "statusText: String?",
        "photos: List<String>", "online: Boolean?", "isFriend: Boolean?",
        "friendStatus: Int?", "coverUrl: String?", "friendAvatars: List<String>"
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt": (
        "PROFILE_USER_FIELDS", "userId = user.id", "birthday = user.birthday",
        "friendsCount = user.friendsCount", "statusText = user.statusText",
        "fun loadProfile(userId: Long?)", "userId = userId",
        "isOwnProfile = false", "isOwnProfile = true", "loadTargetProfilePhotos(user.id)",
        "loadProfileExtras(user.id)", "online = user?.onlineStatus?.isOnline()",
        "online = user.onlineStatus.isOnline()"
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt": (
        "ProfileCover(screenState", "Сообщение", "У Вас в друзьях",
        "Добавить в друзья", "Подписчики", "Подробная информация",
        ".statusBarsPadding()", "showAppInfo", "showDetails",
        "newsfeedService.addFriend", "!screenState.isOwnProfile",
        "Информация о приложении", "screenState.birthday", "screenState.userId",
        "onBack: () -> Unit", "onRetry: () -> Unit", "state.isOwnProfile",
        "screenState.loadError", "onMessageClicked(screenState.userId)",
        "ФОТОГРАФИИ ", "screenState.photos.take(6).chunked(3)",
        "screenState.city", "screenState.workplace", "screenState.statusText", "screenState.friendAvatars", "state.online",
        'ProfileQuickAction("История"', 'ProfileQuickAction("Запись"', 'ProfileQuickAction("Фото"',
        "onOpenStory", "onOpenVoice"
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt": (
        "ProfileRoute(", "screenState = screenState",
        'composable("profile/{userId}")', "viewModel.loadProfile(userId)",
        "onMessageClicked = onMessageClicked", "onBack = onBack"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt": (
        "yagodka_profile_photos", "yagodka_profile_music",
        "yagodka_profile_subscriptions", "onOpenFriends =",
        "onOpenPhotos =", "onOpenMusic =", "onOpenSubscriptions =",
        'navController.navigate("profile/$userId")'
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt": (
        "initialTab: Int = 0",
        'listOf("Фото", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос")',
        "indexOf(selectedTab).coerceAtLeast(0)"
    ),

    "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt": (
        "onProfileClicked: (userid: Long) -> Unit = {}", "onProfileClicked(id)",
        "onProfileClicked(friend.userId)", "friendRequestRows.forEach"
    ),
    "feature/friends/src/main/kotlin/dev/meloda/fast/friends/navigation/FriendsNavigation.kt": (
        "onProfileClicked: (userId: Long) -> Unit = {}", "onProfileClicked = onProfileClicked"
    ),
    "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt": (
        "onProfileClicked: (UiFriend) -> Unit = {}", "onProfileClicked(friend)"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt": (
        "postOwnerId = id", 'row.key.startsWith("person_")',
        'row.key.startsWith("notification_")', "onOpenProfile: (Long) -> Unit = {}"
    ),
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt": (
        "onProfileClicked: (Long) -> Unit = {}", "onProfileClicked(convo.id)",
        "convo.peerType == PeerType.USER"
    ),
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/navigation/ConvosNavigation.kt": (
        'navController.navigate("profile/$userId")'
    ),
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt": (
        "canOpenProfile", "Modifier.clickable(onClick = onProfileClicked)"
    ),
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt": (
        "onOpenProfile: (Long) -> Unit = {}", "canOpenProfile = screenState.convo.peerType == PeerType.USER"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt": (
        "initialTab: Int = 0", "load(initialTab.coerceIn(0, 3))",
        "onOpenProfile: (Long) -> Unit = {}", "row.postOwnerId?.takeIf { it > 0L }?.let(onOpenProfile)"
    ),
}
failures = []
for relative, required in checks.items():
    path = root / relative
    if not path.is_file():
        failures.append(f"missing generated source: {relative}")
        continue
    source = path.read_text(encoding="utf-8")
    for token in required:
        if token not in source:
            failures.append(f"{relative}: missing {token!r}")
# RootScreen belonged to the retired Fast Messenger navigation tree. The canonical
# app routes its own profile through MainActivity/YagodkaNativeProfileScreen instead.
legacy_root = root / "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
if not legacy_root.is_file():
    canonical_main = root.parent.parent / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
    if not canonical_main.is_file() or "YagodkaNativeProfileScreen(" not in canonical_main.read_text(encoding="utf-8"):
        failures.append("profile navigation: neither legacy RootScreen nor canonical MainActivity profile route exists")

profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
if profile.is_file():
    source = profile.read_text(encoding="utf-8")
    for token in ('ProfileActionRow("Друзья"', 'ProfileActionRow("Фотографии"', 'ProfileActionRow("Музыка"', 'ProfileActionRow("Подписки"'):
        if token in source:
            failures.append(f"legacy profile menu still present: {token}")
media = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
if media.is_file():
    source = media.read_text(encoding="utf-8")
    if 'listOf("Фото", "Видео", "Музыка", "Документы")' in source:
        failures.append("Media Hub still exposes a VK Video tab")
    if "service.getMyVideos(" in source or "loadMoreVideos(" in source or 'Видео · ${videos.size}' in source:
        failures.append("Media Hub still fetches or displays the VK Video catalog")
discovery = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
if discovery.is_file():
    source = discovery.read_text(encoding="utf-8")
    if "service.searchVideos(" in source or '"Видео" to "video"' in source:
        failures.append("Discovery still exposes VK Video search/feed")
home = root / "feature/home/src/main/kotlin/dev/meloda/fast/yagodka/home/YagodkaHomeScreen.kt"
if home.is_file():
    source = home.read_text(encoding="utf-8")
    if "getMyVideos(" in source or "https://vk.com/video" in source:
        failures.append("Home still fetches or opens VK Video")
if failures:
    raise SystemExit("YAGODKA profile verification failed:\n- " + "\n- ".join(failures))
print("YAGODKA VK profile state, conditional sections, layout and preserved routes verified.")
