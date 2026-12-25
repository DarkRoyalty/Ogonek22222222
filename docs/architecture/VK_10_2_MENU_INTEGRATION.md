# VK 10.2 (62837) — menu integration evidence

## Input artifact

- File: `com.vkontakte.android_62837_rs.apk`
- Package/version: `com.vkontakte.android`, 10.2 (62837)
- Size: 210,591,690 bytes
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- The APK was inspected from the user's ChatGPT Library copy. The APK itself is not copied into this repository.

## Confirmed archive structure

- 19,922 ZIP entries.
- 21 DEX files.
- `AndroidManifest.xml` and `resources.arsc` are present.
- The APK contains a dedicated left-menu resource: `res/menu/vk_left_menu.xml`.
- The left-menu resource contains 30 `item` entries. Each item references its own icon, ID and title resource.
- Related layouts include `res/layout/left_menu_item.xml`, `left_menu_item2.xml`, `left_menu_item_me.xml`, and responsive variants.
- Related color resources include `color_list_left_menu_icons.xml` and `color_list_left_menu_text.xml`.

## Confirmed host classes

- `com.vkontakte.android.MainActivity`
- `com.vk.navigation.NavigationDelegateActivity`
- `com.vkontakte.android.ui.widget.MenuListView`
- `com.vkontakte.android.ui.bottomnavigation.BottomNavigationView`

The `MenuListView` class is in `classes10.dex`. Its DEX class data confirms constructor, internal methods, `getListView()`, `setCurrentItemId()`, `setExpansion()`, and window/state lifecycle methods. The class also contains obfuscated methods, so names alone are not sufficient to infer their behavior.

## Integration decision

Use the original VK menu and navigation as the host. Add YAGODKA entry points through a narrowly scoped, explicit integration layer; do not replace the menu wholesale and do not alter VK authentication, networking, account/session handling, or original destinations.

Proposed YAGODKA entries:
- YAGODKA Settings
- Voice Studio

Keep original VK menu entries and their handlers intact. Do not add a VK Clips entry or alter the Clips surface. Voice Studio must receive only the host-provided conversation list and return a selected result through the existing host adapter contract.

## Not yet verified

This inspection does **not** yet establish:
- the exact runtime resource ID resolved for `vk_left_menu`;
- the exact click/selection callback path from a menu item to navigation;
- the lifecycle owner and safest supported host hook for registering the adapter;
- whether the original APK can be safely repackaged with the desired UI changes.

Do not patch the APK based only on the resource name. The next required evidence is a decompiled call path from menu inflation through item selection to the host navigation dispatcher, plus a build/signature compatibility assessment.

## Signing and distribution constraint

Any modified APK signed with a project-controlled key will have a different signing certificate from the official VK APK. It cannot be installed as an in-place update over the official-signed package. Do not attempt signature spoofing, integrity-check bypasses, authentication bypasses, or private/undocumented API use.
