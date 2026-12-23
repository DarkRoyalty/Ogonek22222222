#!/usr/bin/env python3
"""Harden YAGODKA profile identity and make own-profile friend statistics clickable."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative, old, new, label):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
patch(profile,
"""                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Column(Modifier.weight(1f)) {""",
"""                                Row(
                                    modifier = if (screenState.isOwnProfile) {
                                        Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp))
                                            .clickable(onClick = onOpenFriends).padding(vertical = 4.dp)
                                    } else Modifier.fillMaxWidth(),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Column(Modifier.weight(1f)) {""",
"own profile friends statistic click")
patch(profile,
"""                                        Text("Друзья", color = MutedText, fontSize = 12.sp)
                                    }
                                    Row(horizontalArrangement = Arrangement.spacedBy((-8).dp)) {""",
"""                                        Text("Друзья", color = if (screenState.isOwnProfile) Pink else MutedText, fontSize = 12.sp)
                                    }
                                    if (screenState.isOwnProfile) {
                                        Text("›", color = Pink, fontSize = 24.sp)
                                    }
                                    Row(horizontalArrangement = Arrangement.spacedBy((-8).dp)) {""",
"friends statistic affordance")

vm = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt"
patch(vm,
"""    fun loadProfile(userId: Long?) {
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
""",
"""    private var activeProfileUserId: Long? = null

    fun loadOwnProfile() {
        activeProfileUserId = null
        screenState.setValue {
            ProfileScreenState.EMPTY.copy(isLoading = true, isOwnProfile = true)
        }
        getLocalAccountInfo()
    }

    fun loadProfile(userId: Long?) {
        if (userId == null || userId <= 0L) {
            activeProfileUserId = Long.MIN_VALUE
            screenState.setValue {
                ProfileScreenState.EMPTY.copy(
                    isLoading = false,
                    isOwnProfile = false,
                    loadError = "Не удалось открыть профиль: отсутствует корректный VK ID."
                )
            }
            return
        }
        if (UserConfig.userId != null && userId == UserConfig.userId) {
            loadOwnProfile()
            return
        }
        activeProfileUserId = userId
        screenState.setValue {
            ProfileScreenState.EMPTY.copy(isLoading = true, isOwnProfile = false, userId = userId)
        }
        loadAccountInfo(userId)
    }
""",
"separate own and target profile loaders")

patch(vm,
"""                error = { error ->
                    screenState.setValue { old -> old.copy(isLoading = false, loadError = error.toString()) }
                },""",
"""                error = { error ->
                    if (activeProfileUserId != userId) return@processState
                    screenState.setValue { old -> old.copy(isLoading = false, loadError = error.toString()) }
                },""",
"ignore stale profile error")

patch(vm,
"""                    val user = response ?: run {
""",
"""                    if (activeProfileUserId != userId) return@processState
                    val user = response ?: run {
""",
"ignore stale profile response")
patch(vm,
"""            }.onSuccess { urls ->
                screenState.setValue { old -> old.copy(photos = urls) }
""",
"""            }.onSuccess { urls ->
                if (activeProfileUserId == userId) {
                    screenState.setValue { old -> old.copy(photos = urls) }
                }
""",
"ignore stale target photo response")

route = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
patch(route,
"""        LaunchedEffect(userId) { viewModel.loadProfile(userId) }
        val screenState by viewModel.screenStateFlow.collectAsStateWithLifecycle()
        ProfileRoute(
            screenState = screenState,""",
"""        LaunchedEffect(userId) { viewModel.loadProfile(userId) }
        val screenState by viewModel.screenStateFlow.collectAsStateWithLifecycle()
        val displayState = when {
            userId == null || userId <= 0L ->
                dev.meloda.fast.profile.model.ProfileScreenState.EMPTY.copy(
                    isLoading = false, isOwnProfile = false,
                    loadError = "Не удалось открыть профиль: отсутствует корректный VK ID."
                )
            screenState.userId != userId || screenState.isOwnProfile ->
                dev.meloda.fast.profile.model.ProfileScreenState.EMPTY.copy(
                    isLoading = true, isOwnProfile = false, userId = userId
                )
            else -> screenState
        }
        ProfileRoute(
            screenState = displayState,""",
"prevent stale own profile from flashing on target route")
patch(route,
"""        LaunchedEffect(Unit) { viewModel.loadProfile(null) }""",
"""        LaunchedEffect(Unit) { viewModel.loadOwnProfile() }""",
"own profile route loader")

print("Profile identity guard, stale-request protection and own-profile friends-stat navigation installed.")
