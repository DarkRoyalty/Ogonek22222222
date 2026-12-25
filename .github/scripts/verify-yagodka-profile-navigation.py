#!/usr/bin/env python3
"""Verify VK profile layout, nullable live state, preserved routes, VK Music and VK Video."""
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
        'listOf("Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос")',
        "selectedTabIndex = selectedTab"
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
profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
if profile.is_file():
    source = profile.read_text(encoding="utf-8")
    for token in ('ProfileActionRow("Друзья"', 'ProfileActionRow("Фотографии"', 'ProfileActionRow("Музыка"', 'ProfileActionRow("Подписки"'):
        if token in source:
            failures.append(f"legacy profile menu still present: {token}")
media = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
if media.is_file():
    source = media.read_text(encoding="utf-8")
    if 'listOf("Фото", "Видео", "Музыка"' not in source:
        failures.append("Media Hub must retain Photos, VK Video and Music tabs")
    if "service.getMyVideos(" not in source or "loadMoreVideos(" not in source:
        failures.append("Media Hub must retain VK Video catalog loading and pagination")
    if "2 -> YagodkaMusicCenterScreen()" not in source:
        failures.append("Media Hub must retain the YAGODKA Music Center route")
    if "YagodkaMusicQueueStore" not in source:
        failures.append("Media Hub must retain the local music queue store")
    if '"Клипы"' in source or '"VK Клипы"' in source:
        failures.append("VK Clips must not be exposed as a Media Hub tab")
music_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMusicCenterScreen.kt"
if not music_screen.is_file() or "fun YagodkaMusicCenterScreen()" not in music_screen.read_text(encoding="utf-8"):
    failures.append("YAGODKA Music Center implementation is missing")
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
