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
- Parsed the binary XML attributes and confirmed all 30 item ID values (hex, in XML order):
  `0x7f0b1d74`, `0x7f0b1d66`, `0x7f0b1d72`, `0x7f0b1d7e`, `0x7f0b1d67`,
  `0x7f0b1d69`, `0x7f0b1d79`, `0x7f0b1d53`, `0x7f0b1d84`, `0x7f0b1d88`,
  `0x7f0b1d5b`, `0x7f0b1d83`, `0x7f0b1d6e`, `0x7f0b1d7a`, `0x7f0b1d61`,
  `0x7f0b1d68`, `0x7f0b1d64`, `0x7f0b1d65`, `0x7f0b1d52`, `0x7f0b1d60`,
  `0x7f0b1d78`, `0x7f0b1d70`, `0x7f0b1d8b`, `0x7f0b1d6f`, `0x7f0b1d62`,
  `0x7f0b1d50`, `0x7f0b1d85`, `0x7f0b1d57`, `0x7f0b1d8a`, `0x7f0b1d7f`.
- Related layouts: `res/layout/left_menu_item.xml`, `left_menu_item2.xml`, `left_menu_item_me.xml`, plus responsive variants.
- Related colors: `color_list_left_menu_icons.xml` and `color_list_left_menu_text.xml`.

## Confirmed host classes and call sites

- `com.vkontakte.android.MainActivity`
- `com.vk.navigation.NavigationDelegateActivity`
- `com.vkontakte.android.ui.widget.MenuListView`
- `com.vkontakte.android.ui.bottomnavigation.BottomNavigationView`

`MenuListView` is defined in `classes10.dex`. DEX class-data and method-reference inspection established:

- Constructor signature: `MenuListView.<init>(NavigationDelegateActivity, pig0)`. It creates a RecyclerView, installs its adapter and invokes `e(boolean)`.
- `MenuListView.e(boolean)` is the menu-inflation/preparation method. It obtains `VKActivity.getMenuInflater()`, calls `MenuInflater.inflate(...)`, processes menu items, changes/removes some entries, collects visible items and notifies the adapter.
- `MenuListView.d(int)` returns a `MenuItem` matching an ID; it calls `MenuItem.getItemId()`. It is a lookup helper, not the click handler.
- Inner class `MenuListView$i` has an `onClick()` method. Its DEX instructions call `MenuItem.getItemId()` and then `xsna.svb0.c(jhg0, int, boolean)`.
- The same click-family pattern also exists in `MenuListView$e` and `MenuListView$h`; their listener methods call the same route resolver, so this is not an isolated helper reference.
- `setCurrentItemId(int)` updates the RecyclerView adapter; it is not itself evidence of a navigation callback.
- `setExpansion(float)` controls menu presentation/expansion behavior.

## Resolved route and navigation chain

The route resolver is defined in `classes12.dex` as `xsna.svb0`.

1. `xsna.svb0.c(jhg0, int, boolean): Class` is a short forwarding method. Its DEX body delegates to `xsna.svb0.d(jhg0, int, boolean, Bundle, int)`, supplying a null Bundle and a default integer argument.
2. `xsna.svb0.d(...): Class` contains the large route-selection body. Confirmed `const-class` destinations include:
   - `UserProfileFragment`
   - `FriendsCatalogFragment`
   - `VoipCallServiceFragment`
   - `ProfileMainPhotosFragment`
   - `VideoCatalogFragment`
   - `MusicCatalogFragment` and `MusicOfflineCatalogFragment`
   - `AppsCatalogFragment`
   - `FavesFragment`
   - `MoneyTransfersFragment`
   - `HelpFragment`
   - `DocumentsViewFragment`
   - `StickersCatalogFragment`
   - `HomeFragment2`
   - `SettingsListFragment`
   - `EventsAppFragment`
   - `BirthdaysListFragment`
   - `StoryArchiveFragment`
   - `DebugTabsFragment`
   - `SuperAppFragment`
   - It also contains a `ClipsOwnerSwipeFragment` destination. This is an existing VK route in the original resolver, not an instruction to add a Clips entry to YAGODKA.
3. For the standard fragment route, `d(...)` calls `xsna.svb0.e(jhg0, Class, Bundle, boolean)`.
4. `e(...)` creates a `xsna.lkg0` navigation entry, invokes its context preparation method, and then calls the abstract host method `jhg0.D(Class, Bundle, boolean)`.
5. The host base `jhg0` is extended through `ei71` and `ox7`. Concrete host implementations include `pig0` and `aig0`. Their matching `D(Class, Bundle, boolean)` methods continue into their respective fragment-navigation paths:
   - `pig0.D` prepares a `pig0$d` navigation operation, updates the host's fragment/back-stack state under its lock, coordinates the sliding pane, and calls the host's follow-up navigation method.
   - `aig0.D` creates a `FragmentEntry` and forwards it to `aig0.J0(...)`.

This confirms the architectural boundary: the menu click does not directly start an arbitrary Activity. It resolves a fragment class and hands the destination to the original VK navigation host, which owns fragment-stack and presentation behavior.

### Limits of this reverse-engineering pass

- The DEX was inspected with a structural parser and instruction-reference analysis, not a full source decompiler. Obfuscated control flow has not been reconstructed statement-by-statement.
- The complete integer menu-ID-to-destination mapping has not yet been enumerated. The destination class set above is confirmed from class constants in the resolver, but should not be treated as a finished menu-item mapping table.
- The exact runtime resource integer for `vk_left_menu` and the precise safe lifecycle hook for registering an added entry are still unverified.
- The analysis establishes the original navigation chain; it does not establish a supported public extension API for injecting new menu rows into this proprietary APK.

## Integration decision

Use the original VK menu and navigation as the host. Add YAGODKA entry points through a narrowly scoped, explicit integration layer; do not replace the menu wholesale and do not alter VK authentication, networking, account/session handling, or original destinations.

Proposed YAGODKA entries:
- YAGODKA Settings
- Voice Studio

Keep original VK menu entries and their handlers intact. Do not add a VK Clips entry or alter the Clips surface. Voice Studio must receive only the host-provided conversation list and return a selected result through the existing host adapter contract.

The resolver's existing Music, Music Offline and Video destinations are part of the original VK application and must remain untouched. This project does not add a YAGODKA music/video replacement.

## Remaining verification before any APK patch

- Resolve the exact runtime resource ID for `vk_left_menu`.
- Enumerate the relevant menu item IDs and their route mapping from the binary menu resource and resolver control flow.
- Identify a safe, supported way to add YAGODKA rows without replacing original listeners or depending on brittle offsets. If no supported extension seam exists, stop before patching rather than modifying arbitrary DEX instructions.
- Validate the packaging/build process and signing compatibility.

Do not patch the APK based only on the resource name or a partial call path.

## Signing and distribution constraint

Any modified APK signed with a project-controlled key will have a different signing certificate from the official VK APK. It cannot be installed as an in-place update over the official-signed package. Do not attempt signature spoofing, integrity-check bypasses, authentication bypasses, or private/undocumented API use.
