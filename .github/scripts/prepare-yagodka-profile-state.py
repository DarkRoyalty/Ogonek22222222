#!/usr/bin/env python3
"""Expose only profile values already present in the existing VK users.get response."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
state = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/model/ProfileScreenState.kt"
state.write_text("""package dev.meloda.fast.profile.model

data class ProfileScreenState(
    val isLoading: Boolean,
    val avatarUrl: String?,
    val fullName: String?,
    val friendsCount: Int? = null,
    val mutualFriendsCount: Int? = null,
    val followersCount: Int? = null,
    val city: String? = null,
    val workplace: String? = null,
    val status: String? = null,
    val photos: List<String> = emptyList(),
    val online: Boolean? = null,
    val isFriend: Boolean? = null,
    val friendStatus: Int? = null,
    val coverUrl: String? = null,
    val friendAvatarUrls: List<String> = emptyList()
) {
    companion object {
        val EMPTY = ProfileScreenState(
            isLoading = false,
            avatarUrl = null,
            fullName = null
        )
    }
}
""", encoding="utf-8")

view_model = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt"
source = view_model.read_text(encoding="utf-8")
old_local = """avatarUrl = user?.photo200,
                            fullName = user?.fullName"""
new_local = """avatarUrl = user?.photo200,
                            fullName = user?.fullName,
                            online = user?.onlineInfo?.let { info ->
                                when {
                                    info.isOnline == true || info.isOnlineMobile == true -> true
                                    info.isOnline == false && info.isOnlineMobile == false -> false
                                    else -> null
                                }
                            }"""
old_remote = """avatarUrl = user.photo200,
                            fullName = user.fullName"""
new_remote = """avatarUrl = user.photo200,
                            fullName = user.fullName,
                            online = user.onlineInfo?.let { info ->
                                when {
                                    info.isOnline == true || info.isOnlineMobile == true -> true
                                    info.isOnline == false && info.isOnlineMobile == false -> false
                                    else -> null
                                }
                            }"""
if old_local in source:
    source = source.replace(old_local, new_local, 1)
elif new_local not in source:
    raise SystemExit("ProfileViewModel local user mapping anchor not found")
if old_remote in source:
    source = source.replace(old_remote, new_remote, 1)
elif new_remote not in source:
    raise SystemExit("ProfileViewModel remote user mapping anchor not found")
view_model.write_text(source, encoding="utf-8")
print("ProfileScreenState expanded; online presence mapped from the existing users.get response.")
