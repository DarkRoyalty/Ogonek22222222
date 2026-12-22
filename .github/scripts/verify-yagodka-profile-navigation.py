#!/usr/bin/env python3
"""Verify the YAGODKA profile menu opens real in-app destinations."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
checks = {
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt": (
        "onOpenFriends", "onOpenPhotos", "onOpenMusic", "onOpenSubscriptions"
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt": (
        "ProfileActionRow(\"Друзья\"", "onOpenFriends",
        "ProfileActionRow(\"Фотографии\"", "onOpenPhotos",
        "ProfileActionRow(\"Музыка\"", "onOpenMusic",
        "ProfileActionRow(\"Подписки\"", "onOpenSubscriptions"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt": (
        "yagodka_profile_photos", "yagodka_profile_music",
        "yagodka_profile_subscriptions", "onOpenFriends =",
        "onOpenPhotos =", "onOpenMusic =", "onOpenSubscriptions ="
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt": (
        "initialTab: Int = 0", "listOf(\"Фото\", \"Музыка\", \"Документы\", \"Редактор\", \"Истории\", \"Видеостудия\", \"Голос\")", "indexOf(selectedTab).coerceAtLeast(0)"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt": (
        "initialTab: Int = 0", "load(initialTab.coerceIn(0, 3))"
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
profile = (root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt")
if profile.is_file():
    source = profile.read_text(encoding="utf-8")
    if "будет открыт во внутреннем интерфейсе" in source:
        failures.append("ProfileScreen still contains placeholder menu notifications")
media = (root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt")
if media.is_file():
    source = media.read_text(encoding="utf-8")
    if 'listOf("Фото", "Видео", "Музыка", "Документы")' in source:
        failures.append("Media Hub still exposes a VK Video tab")
    if "service.getMyVideos(" in source or "loadMoreVideos(" in source or 'Видео · ${videos.size}' in source:
        failures.append("Media Hub still fetches or displays the VK Video catalog")
discovery = (root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt")
if discovery.is_file():
    source = discovery.read_text(encoding="utf-8")
    if "service.searchVideos(" in source or '"Видео" to "video"' in source:
        failures.append("Discovery still exposes VK Video search/feed")
home = (root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt")
if home.is_file():
    source = home.read_text(encoding="utf-8")
    if "getMyVideos(" in source or "https://vk.com/video" in source:
        failures.append("Home still fetches or opens VK Video")
if failures:
    raise SystemExit("YAGODKA profile navigation verification failed:\n- " + "\n- ".join(failures))
print("YAGODKA profile menu routes and VK Video exclusion verified.")
