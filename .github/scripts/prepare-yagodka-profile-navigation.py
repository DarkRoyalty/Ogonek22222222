#!/usr/bin/env python3
"""Connect profile menu entries to real in-app YAGODKA destinations."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def remove_all(relative: str, old: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count < 1:
        raise RuntimeError(f"{relative}: expected at least one {label} anchor, found {count}")
    path.write_text(source.replace(old, ""), encoding="utf-8")


def remove_if_present(relative: str, old: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if old not in source:
        print(f"Skip {label}: already absent from generated source.")
        return
    path.write_text(source.replace(old, ""), encoding="utf-8")


# Profile navigation adapter: keep the feature module independent of app routes.
route = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
replace_once(
    route,
    """    onPhotoClicked: (url: String) -> Unit
) {""",
    """    onPhotoClicked: (url: String) -> Unit,
    onMessageClicked: () -> Unit,
    onOpenFriends: () -> Unit,
    onOpenPhotos: () -> Unit,
    onOpenMusic: () -> Unit,
    onOpenSubscriptions: () -> Unit,
    onOpenBirthdays: () -> Unit = {}
) {""",
    "profile route callback parameters"
)
replace_once(
    route,
    """            onSettingsButtonClicked = onSettingsButtonClicked,
            onPhotoClicked = onPhotoClicked,
        )""",
    """            onSettingsButtonClicked = onSettingsButtonClicked,
            onPhotoClicked = onPhotoClicked,
            onMessageClicked = onMessageClicked,
            onOpenFriends = onOpenFriends,
            onOpenPhotos = onOpenPhotos,
            onOpenMusic = onOpenMusic,
            onOpenSubscriptions = onOpenSubscriptions,
            onOpenBirthdays = onOpenBirthdays
        )""",
    "profile route callback forwarding"
)

# The Media Hub already owns the live VK photo gallery and local Music Center.
media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
replace_once(
    media,
    """fun YagodkaMediaHubScreen(
    onPhotoClicked: (String) -> Unit,
    onNavigateToMessagesHistory: ((Long, String?) -> Unit)? = null,
) {""",
    """fun YagodkaMediaHubScreen(
    onPhotoClicked: (String) -> Unit,
    onNavigateToMessagesHistory: ((Long, String?) -> Unit)? = null,
    initialTab: Int = 0,
) {""",
    "Media Hub initial tab"
)
replace_once(
    media,
    "var selectedTab by remember { mutableIntStateOf(0) }",
    "var selectedTab by remember { mutableIntStateOf(if (initialTab in setOf(0, 2, 3)) initialTab else 0) }",
    "Media Hub selected tab state"
)
replace_once(
    media,
    """            listOf("Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос").forEachIndexed { index, title ->
                Tab(selected = selectedTab == index, onClick = { selectedTab = index }, text = { Text(title) })
            }""",
    """            listOf("Фото", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос").forEachIndexed { index, title ->
                val destinationTab = listOf(0, 2, 3, 4, 5, 6, 7)[index]
                Tab(selected = selectedTab == destinationTab, onClick = { selectedTab = destinationTab }, text = { Text(title) })
            }""",
    "Media Hub tabs without VK Video"
)
replace_once(
    media,
    "ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp)",
    "ScrollableTabRow(selectedTabIndex = listOf(0, 2, 3).indexOf(selectedTab).coerceAtLeast(0), edgePadding = 12.dp)",
    "Media Hub selected tab index mapping"
)

# Do not fetch, count, or expose the VK Video catalog. Ordinary video attachments in chats are separate.
replace_once(
    media,
    '                        Text("Видео · ${videos.size}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.secondary)\n',
    "",
    "remove VK Video count"
)
replace_once(
    media,
    '            videoError = "Не удалось определить аккаунт VK."\n',
    "",
    "remove VK Video account error"
)
replace_once(
    media,
    '        videos = emptyList()\n',
    "",
    "remove VK Video reset"
)
replace_once(
    media,
    '        videoOffset = 0\n',
    "",
    "remove VK Video offset reset"
)
replace_once(
    media,
    '        videoTotal = 0\n',
    "",
    "remove VK Video total reset"
)
remove_all(
    media,
    '        videoError = null\n',
    "remove VK Video error reset"
)
replace_once(
    media,
    '''        val videoResult = runCatching {
            val payload = service.getMyVideos(
                mapOf("owner_id" to accountId.toString(), "count" to "40", "offset" to "0")
            ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            videoTotal = (payload["count"] as? Number)?.toInt() ?: 0
            parseMediaEntries(payload, accountId, true)
        }
''',
    "",
    "remove VK Video API request"
)
replace_once(
    media,
    '        videos = videoResult.getOrDefault(emptyList()).distinctBy { it.key }\n',
    "",
    "remove VK Video result assignment"
)
replace_once(
    media,
    '        videoOffset = videos.size\n',
    "",
    "remove VK Video offset assignment"
)
replace_once(
    media,
    '        videoError = videoResult.exceptionOrNull()?.message\n',
    "",
    "remove VK Video error assignment"
)
replace_once(
    media,
    '                                    onClick = { if (selectedTab == 0) loadMorePhotos() else loadMoreVideos() },\n',
    '                                    onClick = { loadMorePhotos() },\n',
    "remove VK Video pagination action"
)
remove_if_present(
    media,
    '''    fun loadMoreVideos() {
        if (accountId == null || videoLoadingMore || videoOffset >= videoTotal) return
        scope.launch {
            videoLoadingMore = true
            videoError = null
            runCatching {
                val page = service.getMyVideos(mapOf("owner_id" to accountId.toString(), "count" to "40", "offset" to videoOffset.toString()))
                    .successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                videoTotal = (page["count"] as? Number)?.toInt() ?: videoTotal
                val next = parseMediaEntries(page, accountId, true)
                videos = (videos + next).distinctBy { it.key }
                videoOffset += (page["items"] as? List<*>)?.size ?: next.size
            }.onFailure { videoError = it.message ?: "Не удалось загрузить видео." }
            videoLoadingMore = false
        }
    }
''',
    "remove VK Video pagination"
)

# Discovery's Communities tab is the real subscriptions destination.
discovery = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
replace_once(
    discovery,
    "fun YagodkaDiscoveryScreen() {",
    "fun YagodkaDiscoveryScreen(initialTab: Int = 0) {",
    "Discovery initial tab"
)
replace_once(
    discovery,
    "var tab by remember { mutableIntStateOf(0) }",
    "var tab by remember { mutableIntStateOf(initialTab.coerceIn(0, 3)) }",
    "Discovery selected tab state"
)
replace_once(
    discovery,
    "LaunchedEffect(service) { load(0) }",
    "LaunchedEffect(service, initialTab) { load(initialTab.coerceIn(0, 3)) }",
    "Discovery initial data load"
)

# App-level destinations and profile callbacks.
main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
replace_once(
    main,
    """                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(
                                onClose = { navController.popBackStack() },
                                onNavigateToMessagesHistory = onNavigateToMessagesHistory
                            )
                        }
                        composable<YagodkaDiscoveryHub> {""",
    """                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(onClose = { navController.popBackStack() })
                        }
                        composable("yagodka_profile_photos") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 0)
                        }
                        composable("yagodka_profile_music") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 2)
                        }
                        composable("yagodka_profile_subscriptions") {
                            YagodkaDiscoveryScreen(initialTab = 1)
                        }
                        composable("yagodka_profile_birthdays") {
                            YagodkaBirthdaysScreen(
                                onOpenProfile = { userId -> navController.navigate("profile/$userId") },
                                onBack = { navController.popBackStack() }
                            )
                        }
                        composable<YagodkaDiscoveryHub> {""",
    "profile section destinations"
)
replace_once(
    main,
    """                            profileScreen(
                                activity = activity,
                                onSettingsButtonClicked = onSettingsButtonClicked,
                                onPhotoClicked = onPhotoClicked
                            )""",
    """                            profileScreen(
                                activity = activity,
                                onSettingsButtonClicked = onSettingsButtonClicked,
                                onPhotoClicked = onPhotoClicked,
                                onMessageClicked = { currentUserId?.let(onMessageClicked) },
                                onOpenFriends = {
                                    selectedItemIndex = friendsIndex
                                    navController.navigate(Friends) { launchSingleTop = true }
                                },
                                onOpenPhotos = {
                                    navController.navigate("yagodka_profile_photos") { launchSingleTop = true }
                                },
                                onOpenMusic = {
                                    navController.navigate("yagodka_profile_music") { launchSingleTop = true }
                                },
                                onOpenSubscriptions = {
                                    navController.navigate("yagodka_profile_subscriptions") { launchSingleTop = true }
                                },
                                onOpenBirthdays = {
                                    navController.navigate("yagodka_profile_birthdays") { launchSingleTop = true }
                                }
                            )""",
    "profile menu navigation wiring"
)

print("YAGODKA profile menu is connected to internal Friends, Photos, Music and Subscriptions destinations.")
