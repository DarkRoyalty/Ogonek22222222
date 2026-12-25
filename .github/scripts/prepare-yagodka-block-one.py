#!/usr/bin/env python3
"""Complete YAGODKA NEXT block 1 using only existing screens and handlers."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# The canonical YAGODKA Compose shell owns Home, Services and Profile. This
# legacy generator mutates the retired Fast Messenger navigation tree and
# must not inject callbacks into the separately compiled YAGODKA app shell.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger block-one generator for canonical YAGODKA.")
    raise SystemExit(0)


def patch(relative: str, old: str, new: str, label: str, expected: int = 1) -> None:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"{label}: missing source {relative}")
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count == 0 and new in source:
        return
    if count != expected:
        raise RuntimeError(f"{label}: expected {expected} anchor(s), found {count}")
    path.write_text(source.replace(old, new), encoding="utf-8")


# Services: "Ещё" must open the existing local Tools hub; unsupported
# Stickers and VK Bookmarks remain absent until dedicated destinations exist.
services = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
# The previous VK Video catalog was explicitly removed; the remaining
# Video Studio is a local editor, not a VK Videos destination, so do not
# mislabel it as a VK service.
patch(
    services,
    '''        YagodkaServiceTile("Видео", "▶", Color(0xFFFF4B58), Color(0xFF416BEE), {
            navController?.navigate("yagodka_video_studio")
        }),''',
    '        // VK Video has no active in-app destination in this build.',
    "Hide unsupported VK Video service"
)
patch(
    services,
    'YagodkaServiceTile("Сообщества", "♙", Color(0xFFFFA43B), Color(0xFFE87524), {\n            navController?.navigate(YagodkaDiscoveryHub)\n        }),',
    'YagodkaServiceTile("Сообщества", "♙", Color(0xFFFFA43B), Color(0xFFE87524), {\n            navController?.navigate("yagodka_profile_subscriptions")\n        }),',
    "Communities tile opens the Communities tab"
)
patch(
    services,
    'YagodkaServiceTile("Ещё", "›", Color(0xFF302637), Color(0xFF1C1521), null, round = true)',
    'YagodkaServiceTile("Ещё", "›", Color(0xFF302637), Color(0xFF1C1521), { navController?.navigate("yagodka_tools") }, round = true)',
    "Services More destination"
)

# Add a dedicated route for the already implemented local Story Studio.
main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_path = root / main
main_source = main_path.read_text(encoding="utf-8")
if 'composable("yagodka_story_studio")' not in main_source:
    voice_anchor = '''                        composable("yagodka_voice_studio") {
                            YagodkaVoiceStudioScreen(onClose = { navController.popBackStack() })
                        }'''
    if main_source.count(voice_anchor) != 1:
        raise RuntimeError("Story Studio route: existing Voice Studio route anchor missing")
    main_source = main_source.replace(
        voice_anchor,
        voice_anchor + '''
                        composable("yagodka_story_studio") {
                            YagodkaStoryStudioScreen()
                        }''',
        1
    )
    main_path.write_text(main_source, encoding="utf-8")

# Expose the existing Story Studio and Voice Studio as profile quick actions.
route = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
patch(
    route,
    "    onOpenSubscriptions: () -> Unit,\n    onOpenBirthdays: () -> Unit = {},\n    onOpenTools: () -> Unit = {},\n    onOpenPrivacy: () -> Unit = {}\n",
    "    onOpenSubscriptions: () -> Unit,\n    onOpenBirthdays: () -> Unit = {},\n    onOpenTools: () -> Unit = {},\n    onOpenStory: () -> Unit = {},\n    onOpenVoice: () -> Unit = {},\n",
    "Profile navigation action parameters"
)
patch(
    route,
    "            onOpenTools = onOpenTools,\n",
    "            onOpenTools = onOpenTools,\n            onOpenStory = onOpenStory,\n            onOpenVoice = onOpenVoice,\n",
    "Foreign Profile navigation action forwarding",
    expected=2
)

screen = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
patch(
    screen,
    "    onOpenSubscriptions: () -> Unit = {},\n    onOpenBirthdays: () -> Unit = {},\n    onOpenTools: () -> Unit = {},\n",
    "    onOpenSubscriptions: () -> Unit = {},\n    onOpenBirthdays: () -> Unit = {},\n    onOpenTools: () -> Unit = {},\n    onOpenStory: () -> Unit = {},\n    onOpenVoice: () -> Unit = {},\n",
    "ProfileRoute action parameters"
)
patch(
    screen,
    "    onOpenSubscriptions: () -> Unit = {},\n    onOpenBirthdays: () -> Unit = {},\n    onOpenTools: () -> Unit = {}\n",
    "    onOpenSubscriptions: () -> Unit = {},\n    onOpenBirthdays: () -> Unit = {},\n    onOpenTools: () -> Unit = {},\n    onOpenStory: () -> Unit = {},\n    onOpenVoice: () -> Unit = {}\n",
    "ProfileScreen action parameters"
)

# Preserve the VK avatar while adding the same berry-violet ring used by Home stories.
profile_path = root / screen
profile_text = profile_path.read_text(encoding="utf-8")
border_import = "import androidx.compose.foundation.border\n"
if border_import not in profile_text:
    import_anchor = "import androidx.compose.foundation.background\n"
    if profile_text.count(import_anchor) != 1:
        raise RuntimeError("Profile avatar ring import anchor missing")
    profile_text = profile_text.replace(import_anchor, import_anchor + border_import, 1)
avatar_old = "Modifier.size(66.dp).clip(CircleShape).clickable { onPhotoClicked(avatar) }"
avatar_new = "Modifier.size(72.dp).border(2.5.dp, Brush.sweepGradient(listOf(Pink, Purple, Violet, Pink)), CircleShape).padding(2.5.dp).clip(CircleShape).clickable { onPhotoClicked(avatar) }"
if avatar_old in profile_text:
    profile_text = profile_text.replace(avatar_old, avatar_new, 1)
elif avatar_new not in profile_text:
    raise RuntimeError("Profile avatar ring modifier anchor missing")
profile_path.write_text(profile_text, encoding="utf-8")
patch(
    screen,
    "ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onBack, onRetry, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools)",
    "ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onBack, onRetry, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools, onOpenStory, onOpenVoice)",
    "Profile screen action forwarding"
)

actions = '''            if (screenState.isOwnProfile) {
                item {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 2.dp),
                        horizontalArrangement = Arrangement.SpaceEvenly,
                        verticalAlignment = Alignment.Top
                    ) {
                        ProfileQuickAction("История", "◉", onOpenStory)
                        ProfileQuickAction("Запись", "●", onOpenVoice)
                        ProfileQuickAction("Фото", "▧", onOpenPhotos)
                    }
                }
            }

'''
own_settings_button = """                    if (screenState.isOwnProfile) {
                        Surface(
                            modifier = Modifier.weight(1f).height(48.dp).clickable(onClick = onSettingsButtonClicked),
                            shape = RoundedCornerShape(15.dp),
                            color = Color(0xFF211727),
                            border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x55FF8CDC))
                        ) {
                            Box(contentAlignment = Alignment.Center) {
                                Text("Настройки", color = MainText, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                            }
                        }
                    }
"""
patch(
    screen,
    "                    }\n                }\n            }\n\n            requestError?.let { message ->",
    "                    }\n" + own_settings_button + "                }\n            }\n\n            requestError?.let { message ->",
    "Second own-profile button"
)

patch(
    screen,
    "            requestError?.let { message ->",
    actions + "            requestError?.let { message ->",
    "Profile quick actions placement"
)
helper = '''@Composable
private fun ProfileQuickAction(
    title: String,
    marker: String,
    onClick: () -> Unit
) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(7.dp),
        modifier = Modifier.clickable(onClick = onClick).padding(horizontal = 7.dp, vertical = 4.dp)
    ) {
        Box(
            modifier = Modifier.size(58.dp)
                .clip(CircleShape)
                .background(Brush.linearGradient(listOf(Pink, Purple, Violet))),
            contentAlignment = Alignment.Center
        ) {
            Text(marker, color = Color.White, fontSize = 23.sp, fontWeight = FontWeight.Bold)
        }
        Text(title, color = MainText, fontSize = 11.sp, fontWeight = FontWeight.SemiBold)
    }
}

'''
profile_source = (root / screen).read_text(encoding="utf-8")
if "private fun ProfileQuickAction(" not in profile_source:
    anchor = "@Composable\nprivate fun ProfileCover("
    if profile_source.count(anchor) != 1:
        raise RuntimeError("Profile quick action helper insertion point missing")
    profile_source = profile_source.replace(anchor, helper + anchor, 1)
    (root / screen).write_text(profile_source, encoding="utf-8")

# Wire profile actions to the real local destinations. No VK API calls are added.
main_source = main_path.read_text(encoding="utf-8")
profile_callback_anchor = '''                                onOpenSubscriptions = {
                                    navController.navigate("yagodka_profile_subscriptions") { launchSingleTop = true }
                                },
                                onOpenBirthdays = {
                                    navController.navigate("yagodka_profile_birthdays") { launchSingleTop = true }
                                },
                                onOpenTools = onOpenTools'''
profile_callback_value = profile_callback_anchor + ''',
                                onOpenStory = {
                                    navController.navigate("yagodka_story_studio") { launchSingleTop = true }
                                },
                                onOpenVoice = {
                                    navController.navigate("yagodka_voice_studio") { launchSingleTop = true }
                                }'''
if profile_callback_anchor in main_source:
    main_source = main_source.replace(profile_callback_anchor, profile_callback_value, 1)
elif "onOpenStory = {" not in main_source or "onOpenVoice = {" not in main_source:
    raise RuntimeError("MainScreen profile action callback anchor missing")
main_path.write_text(main_source, encoding="utf-8")

# Explicitly verify the block-1 contract at generation time.
home = (root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt").read_text(encoding="utf-8")
for marker in ("Ягодка NEXT", "Истории", "HomePostCard(post)", "Авторы для вас", "accountPhotoUrl"):
    if marker not in home:
        raise RuntimeError("Home block-1 contract missing: " + marker)
for forbidden in ("НЕДАВНЯЯ АКТИВНОСТЬ", "БЫСТРЫЙ ДОСТУП", "HomeQuickTile(Modifier"):
    if forbidden in home:
        raise RuntimeError("Removed Home section returned: " + forbidden)

services_source = (root / services).read_text(encoding="utf-8")
for required in ('GridCells.Fixed(4)', '"Друзья"', '"Сообщества"', '"Музыка"', '"Настройки"', '"Ещё"', 'navigate("yagodka_profile_subscriptions")', 'navigate("yagodka_tools")'):
    if required not in services_source:
        raise RuntimeError("Services block-1 contract missing: " + required)
for forbidden in ("VK Pay", "Мини-приложения", '"Стикеры"', '"Закладки"', '"Игры"', '"Шаги"', '"Маркет"', '"Тренировки"'):
    if forbidden in services_source:
        raise RuntimeError("Removed/unsupported Services tile returned: " + forbidden)

profile_source = (root / screen).read_text(encoding="utf-8")
for required in ('ProfileQuickAction("История"', 'ProfileQuickAction("Запись"', 'ProfileQuickAction("Фото"', "onOpenStory", "onOpenVoice"):
    if required not in profile_source:
        raise RuntimeError("Profile block-1 contract missing: " + required)
if "Трансляция" in profile_source:
    raise RuntimeError("Live broadcast action must stay hidden without a handler")

# Keep the older global UI verifier aligned with the stricter Services rule:
# local Video Studio is verified separately, but it is not a VK Video service tile.
verifier_path = root.parent.parent / ".github/scripts/verify-yagodka-ui.py"
if not verifier_path.is_file():
    raise RuntimeError("Strict UI verifier source is missing")
verifier_source = verifier_path.read_text(encoding="utf-8")
old_services_contract = '"Музыка", "Видео", "Настройки", "Ещё", "YagodkaDiscoveryHub", "yagodka_music", "yagodka_video_studio", "onOpenSettings"'
new_services_contract = '"Музыка", "Настройки", "Ещё", "YagodkaDiscoveryHub", "yagodka_music", "onOpenSettings"'
if old_services_contract in verifier_source:
    verifier_source = verifier_source.replace(old_services_contract, new_services_contract, 1)
elif "canonical YAGODKA NEXT app shell" not in verifier_source:
    raise RuntimeError("Strict UI verifier Services contract anchor missing")
# The canonical YAGODKA app shell verifier intentionally checks the current
# Compose entry point and does not retain the retired upstream Services tuple.
verifier_path.write_text(verifier_source, encoding="utf-8")

print("YAGODKA NEXT block 1: Home, Profile actions and Services verified against existing handlers.")
