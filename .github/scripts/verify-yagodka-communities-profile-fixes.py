#!/usr/bin/env python3
"""Verify VK Communities structure and profile identity/stat navigation."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
checks = {
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt": (
        "YagodkaCommunitiesScreen(",
        "Мои подписки",
        "Все сообщества ",
        "Управляемые ",
        "Для вас",
        "Поиск сообществ",
        "searchCommunityCatalog",
        "service.getCommunities(",
        "service.getCommunityCatalogInfo(",
        "service.searchCommunities(",
        "service.joinCommunity(",
        "service.leaveCommunity(",
        "communityTypeLabel(item)",
        "membersCount =",
        "isAdmin =",
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt": (
        "clickable(onClick = onOpenFriends)",
        "screenState.isOwnProfile",
        "Text(\"Друзья\"",
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt": (
        "fun loadOwnProfile()",
        "fun loadProfile(userId: Long?)",
        "userId == null || userId <= 0L",
        "activeProfileUserId != userId",
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt": (
        'composable("profile/{userId}")',
        "viewModel.loadProfile(userId)",
        "screenState.userId != userId || screenState.isOwnProfile",
        "viewModel.loadOwnProfile()",
    ),
}
failures = []
for relative, required in checks.items():
    path = root / relative
    if not path.is_file():
        failures.append("missing generated source: " + relative)
        continue
    source = path.read_text(encoding="utf-8")
    for token in required:
        if token not in source:
            failures.append(relative + ": missing " + repr(token))

friends = root / "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
if friends.is_file():
    source = friends.read_text(encoding="utf-8")
    for token in (
        'getSharedPreferences("yagodka_friends_local"',
        'putStringSet("important_ids"',
        'val importantFriends = filteredFriends.filter',
        'val regularFriends = filteredFriends.filterNot',
        'onToggleImportant = toggleImportant',
    ):
        if token not in source:
            failures.append("FriendsList.kt: missing " + repr(token))
    if "importantFriends" in source and "regularFriends" in source:
        if source.index("importantFriends") > source.index("regularFriends"):
            failures.append("Important friends must be displayed before regular friends.")

discovery = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
if discovery.is_file():
    source = discovery.read_text(encoding="utf-8")
    if "Недавно посещали" in source:
        failures.append("recent visits are shown without a local history source")
    if "unreadCount" in source or "notificationCount" in source:
        failures.append("unread community badges were added without an unread source")

if failures:
    raise SystemExit("Communities/profile verification failed:\n- " + "\n- ".join(failures))
print("VK Communities structure, existing API reuse and profile identity/stat navigation verified.")
