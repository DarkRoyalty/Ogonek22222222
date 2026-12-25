# VK 10.2 (62837) — menu integration evidence

## Input artifact

- File: `com.vkontakte.android_62837_rs.apk`
- Package/version: `com.vkontakte.android`, 10.2 (62837)
- Size: 210,591,690 bytes
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Inspected from the user's ChatGPT Library copy. The APK itself is not copied into this repository.

## Confirmed archive and resource structure

- 19,922 ZIP entries and 21 DEX files.
- `AndroidManifest.xml` and `resources.arsc` are present.
- Dedicated left-menu resource: `res/menu/vk_left_menu.xml`.
- Resolved runtime resource ID from `resources.arsc`: `R.menu.vk_left_menu = 0x7f10003a`.
- The left-menu resource contains 30 `item` entries. The table records each item's ID and the resolver evidence.

| XML menu item | Resource ID | Native model / route evidence |
|---|---:|---|
| `menu_newsfeed` | `0x7f0b1d74` | `HomeFragment2` (route key `news`) |
| `menu_feedback` | `0x7f0b1d66` | `feedback` route helper |
| `menu_messages` | `0x7f0b1d72` | `messages` route helper |
| `menu_search` | `0x7f0b1d7e` | `DiscoverSearchFragment` route |
| `menu_friends` | `0x7f0b1d67` | `MenuItemUiData.FRIENDS` → `FriendsCatalogFragment` |
| `menu_groups` | `0x7f0b1d69` | `MenuItemUiData.GROUPS`; destination resolved through lazy host route |
| `menu_photos` | `0x7f0b1d79` | `MenuItemUiData.PHOTOS` → `ProfileMainPhotosFragment` |
| `menu_audios` | `0x7f0b1d53` | `MenuItemUiData.AUDIOS` → `MusicCatalogFragment` / offline variant |
| `menu_superapp` | `0x7f0b1d84` | `SuperAppFragment` route |
| `menu_videos` | `0x7f0b1d88` | `MenuItemUiData.VIDEOS` → `VideoCatalogFragment` |
| `menu_clips` | `0x7f0b1d5b` | `MenuItemUiData.CLIPS` → `ClipsOwnerSwipeFragment` (existing VK route) |
| `menu_stickers` | `0x7f0b1d83` | `MenuItemUiData.STICKERS` → `StickersCatalogFragment` |
| `menu_lives` | `0x7f0b1d6e` | `MenuItemUiData.LIVES`; route carries VK Video lives URL |
| `menu_podcasts` | `0x7f0b1d7a` | `MenuItemUiData.PODCASTS`; route carries podcasts section |
| `menu_events` | `0x7f0b1d61` | `MenuItemUiData.EVENTS` → `EventsAppFragment` |
| `menu_games` | `0x7f0b1d68` | `MenuItemUiData.GAMES`; destination resolved through lazy host route |
| `menu_fave` | `0x7f0b1d64` | `MenuItemUiData.FAVES` → `FavesFragment` |
| `menu_feed_likes` | `0x7f0b1d65` | `MenuItemUiData.FEED_LIKES` → `NewsfeedRouter` |
| `menu_archive` | `0x7f0b1d52` | `StoryArchiveFragment` route |
| `menu_documents` | `0x7f0b1d60` | `MenuItemUiData.DOCUMENTS` → `DocumentsViewFragment` |
| `menu_payments` | `0x7f0b1d78` | `MenuItemUiData.PAYMENTS` → `MoneyTransfersFragment` |
| `menu_market_orders` | `0x7f0b1d70` | `MenuItemUiData.ORDERS` |
| `menu_wishlist` | `0x7f0b1d8b` | `wishlist` route key |
| `menu_market` | `0x7f0b1d6f` | destination resolved through lazy host route |
| `menu_expert_card` | `0x7f0b1d62` | `MenuItemUiData.EXPERT_CARD`; internal mini-app route |
| `menu_ads_easy_promote` | `0x7f0b1d50` | `MenuItemUiData.ADS_EASY_PROMOTE`; web route `/ads_easy_promote` |
| `menu_support` | `0x7f0b1d85` | `MenuItemUiData.SUPPORT` → `HelpFragment` |
| `menu_bugs` | `0x7f0b1d57` | `MenuItemUiData.BUGS` → `BugtrackerFragment` |
| `menu_vk_pay` | `0x7f0b1d8a` | `MenuItemUiData.VK_PAY` → `VkPayFragment` |
| `menu_settings` | `0x7f0b1d7f` | `MenuItemUiData.SETTINGS` → `SettingsListFragment` |

The resolver also handles additional non-XML or conditional entries, including profile, calls, birthdays, notifications settings, statistics, memories, add/switch account and QR scanner. These are not rows in the 30-item XML resource.

Related layouts: `res/layout/left_menu_item.xml`, `left_menu_item2.xml`, `left_menu_item_me.xml`, plus responsive variants. Related colors: `color_list_left_menu_icons.xml` and `color_list_left_menu_text.xml`.

## Confirmed host classes and call sites

- `com.vkontakte.android.MainActivity`
- `com.vk.navigation.NavigationDelegateActivity`
- `com.vkontakte.android.ui.widget.MenuListView`
- `com.vkontakte.android.ui.bottomnavigation.BottomNavigationView`

`MenuListView` is defined in `classes10.dex`:

- Constructor signature: `MenuListView.<init>(NavigationDelegateActivity, pig0)`. It creates a RecyclerView, installs its adapter and invokes `e(boolean)`.
- `MenuListView.e(boolean)` obtains `VKActivity.getMenuInflater()`, inflates `R.menu.vk_left_menu`, filters some items, creates visible `MenuItem` rows, then notifies the adapter.
- `MenuListView.c()` constructs a heterogeneous `ArrayList`: native menu rows, section/auxiliary rows, account/app-derived rows and optional content. It does not merely return the XML items unchanged.
- Adapter: `MenuListView$j`. Its item count and view type depend on the list returned by `c()`.
- Generic row model: `xsna.zvb0` is a data object with two integer fields and one `Object` payload. `MenuListView$j.getItemViewType()` reads its integer view-type field; `onBindViewHolder()` passes its payload to the selected native holder.
- `onCreateViewHolder()` contains an explicit set of supported view types and creates VK's native holder classes (`MenuListView$m`, `$l`, `$e`, `$h`, `$i`, `$g`, and others). An arbitrary new row type has no holder in this switch.
- Inner class `MenuListView$i.onClick()` reads the native `MenuItem` ID and calls `xsna.svb0.c(jhg0, int, boolean)`. The other click-family holders also use the VK route resolver.
- `MenuListView.d(int)` returns a `MenuItem` matching an ID; it is a lookup helper, not the click handler.
- `setCurrentItemId(int)` updates the RecyclerView adapter; it is not itself a navigation callback.
- `setExpansion(float)` controls menu presentation/expansion behavior.

This confirms the internal composition seam is tightly coupled to VK's row model, view-type switch and route resolver. It is not a documented extension API. A custom row would need a supported holder and action path; merely adding an XML item or appending a generic object is insufficient.

## Resolved route and navigation chain

The route resolver is defined in `classes12.dex` as `xsna.svb0`.

1. `xsna.svb0.c(jhg0, int, boolean): Class` forwards to `xsna.svb0.d(jhg0, int, boolean, Bundle, int)`, supplying a null Bundle and default integer argument.
2. `xsna.svb0.d(...): Class` compares clicked resource IDs against native IDs, associates them with `MenuItemUiData` constants and route parameters, then resolves destinations. Confirmed destinations include:
   - `UserProfileFragment`
   - `FriendsCatalogFragment`
   - `VoipCallServiceFragment`
   - `ProfileMainPhotosFragment`
   - `VideoCatalogFragment`
   - `MusicCatalogFragment` and `MusicOfflineCatalogFragment`
   - `AppsCatalogFragment`
   - `FavesFragment`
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
   - `BugtrackerFragment`
   - `VkPayFragment`
   - It also contains a `ClipsOwnerSwipeFragment` destination. This is an existing VK route; YAGODKA must not add or replace a Clips entry.
3. For the standard fragment route, `d(...)` calls `xsna.svb0.e(jhg0, Class, Bundle, boolean)`.
4. `e(...)` creates a `xsna.lkg0` navigation entry, invokes its context preparation method, and calls the abstract host method `jhg0.D(Class, Bundle, boolean)`.
5. The host base `jhg0` is extended through `ei71` and `ox7`. Concrete host implementations include `pig0` and `aig0`. Their matching `D(Class, Bundle, boolean)` methods continue into their respective fragment-navigation paths:
   - `pig0.D` prepares a `pig0$d` navigation operation, updates fragment/back-stack state under its lock, coordinates the sliding pane, and calls the host's follow-up navigation method.
   - `aig0.D` creates a `FragmentEntry` and forwards it to `aig0.J0(...)`.

The menu click therefore resolves a fragment class and hands the destination to the original VK navigation host. It does not directly start an arbitrary Activity.

## Integration decision

The original VK menu and navigation must remain authoritative. YAGODKA adds only:
- YAGODKA Settings
- Voice Studio

Do not replace the menu wholesale. Do not remove or alter original VK rows, routes, authentication, networking, account/session handling, music or video. The requested scope is to remove the left-drawer Clips entry only. A resource-only patcher now removes exactly `menu_clips` from the decoded `vk_left_menu.xml` after the original APK has passed the pinned intake verifier. It does not remove Clips DEX classes, route resolver cases, deep links, other entry points, or the internal Clips surface; those remain untouched until separately audited. This resource patch has not yet been applied to or rebuilt into an APK. Voice Studio receives only the host-provided conversation list and returns a selected result through the existing host adapter contract.

The current YAGODKA host adapter is a contract and Activity Result bridge; it is not wired into VK's proprietary `MenuListView`. No APK injection or patch has been performed.

## Remaining verification before any APK patch

- Identify a safe, supported way to add YAGODKA rows while preserving original native rows, view types and click handlers. The inspected APK does not expose a documented public extension API for this.
- Verify lifecycle ownership and exact registration timing for the host bridge.
- Validate packaging/build and signing compatibility.

If no stable supported extension seam exists, do not modify arbitrary DEX offsets or replace the original navigation path.

## Signing and distribution constraint

Any modified APK signed with a project-controlled key has a different signing certificate from the official VK APK and cannot be installed as an in-place update over the official-signed package. Do not attempt signature spoofing, integrity-check bypasses, authentication bypasses, or private/undocumented API use.

## Methodology and limits

The APK was inspected with a structural DEX parser and binary resource inspection. This is not a full source decompilation. Obfuscated control flow has not been reconstructed statement-by-statement; lazy destination classes are marked as such rather than guessed. The route and resource findings above are evidence from the APK's own structures, not a guarantee of compatibility with later VK versions.
