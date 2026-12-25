# VK 10.2 (62837) — menu integration evidence

## Input artifact

- File: `com.vkontakte.android_62837_rs.apk`
- Package/version: `com.vkontakte.android`, 10.2 (62837)
- Size: 210,591,690 bytes
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Inspected from the user's ChatGPT Library copy. The APK itself is not copied into this repository.

## Confirmed archive structure

- 19,922 ZIP entries and 21 DEX files.
- `AndroidManifest.xml` and `resources.arsc` are present.
- Dedicated left-menu resource: `res/menu/vk_left_menu.xml`.
- The left-menu resource contains 30 `item` entries. Every item references its own icon, ID and title resource.
- Related layouts: `res/layout/left_menu_item.xml`, `left_menu_item2.xml`, `left_menu_item_me.xml`, plus responsive variants.
- Related colors: `color_list_left_menu_icons.xml` and `color_list_left_menu_text.xml`.

## Confirmed host classes and call sites

- `com.vkontakte.android.MainActivity`
- `com.vk.navigation.NavigationDelegateActivity`
- `com.vkontakte.android.ui.widget.MenuListView`
- `com.vkontakte.android.ui.bottomnavigation.BottomNavigationView`

`MenuListView` is defined in `classes10.dex`. DEX method-reference inspection established:

- Constructor `MenuListView.<init>` builds a `RecyclerView`, installs its adapter and invokes the class's internal menu preparation method.
- Obfuscated instance method `MenuListView.e()` is the menu-inflation/preparation method. It obtains `VKActivity.getMenuInflater()`, calls `MenuInflater.inflate(...)`, then processes menu items, removes or changes some entries, collects visible items and notifies the adapter.
- Obfuscated instance method `MenuListView.d(...)` iterates menu items and reads `MenuItem.getItemId()`. This is a relevant selection/ID-processing point, but the complete downstream navigation dispatch is not yet resolved.
- `setCurrentItemId(...)` refreshes the RecyclerView adapter; it is not itself evidence of a navigation callback.
- `setExpansion(...)` controls menu presentation/expansion behavior.

Because some methods are obfuscated, method names alone are not sufficient to infer their complete behavior. The call-site observations above come from DEX method-reference analysis, not a full source decompilation.

## Integration decision

Use the original VK menu and navigation as the host. Add YAGODKA entry points through a narrowly scoped, explicit integration layer; do not replace the menu wholesale and do not alter VK authentication, networking, account/session handling, or original destinations.

Proposed YAGODKA entries:
- YAGODKA Settings
- Voice Studio

Keep original VK menu entries and handlers intact. Do not add a VK Clips entry or alter the Clips surface. Voice Studio must receive only the host-provided conversation list and return a selected result through the existing host adapter contract.

## Remaining verification before any APK patch

- Resolve the exact runtime resource ID for `vk_left_menu`.
- Trace the full click/selection callback from `MenuItem.getItemId()` to the host navigation dispatcher.
- Identify the lifecycle owner and a safe, supported adapter registration point.
- Validate the packaging/build process and signing compatibility.

Do not patch the APK based only on the resource name or a partial call path.

## Signing and distribution constraint

Any modified APK signed with a project-controlled key will have a different signing certificate from the official VK APK. It cannot be installed as an in-place update over the official-signed package. Do not attempt signature spoofing, integrity-check bypasses, authentication bypasses, or private/undocumented API use.
