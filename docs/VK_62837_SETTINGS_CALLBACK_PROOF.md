# VK 10.2 (62837) drawer Settings callback proof

## Input and audit

- Host package: `com.vkontakte.android`
- Host version: `10.2`, versionCode `62837`
- Verified source SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Decode/audit workflow: run `51943259341`, success
- Report artifact: `17909549948`, `vk-host-decode-report`

## Proven ordinary tap path

1. `smali_classes13/me/grishka/appkit/views/UsableRecyclerView$s.smali` declares interface `UsableRecyclerView$s` as extending `UsableRecyclerView$e`. Therefore every `$s` implementer inherits the `onClick()V` contract.
2. `smali_classes13/me/grishka/appkit/views/UsableRecyclerView.smali`, method `onTouchEvent(Landroid/view/MotionEvent;)Z` (method begins at Smali line 1711), handles ACTION_UP. It obtains the active holder, casts it to `UsableRecyclerView$e`, and invokes `UsableRecyclerView$e.onClick()V`.
3. `smali_classes10/com/vkontakte/android/ui/widget/MenuListView$i.smali` implements `UsableRecyclerView$s` and `UsableRecyclerView$r`. Its concrete `onClick()V` (begins at line 878) reads `MenuItem.getItemId()` and routes through `xsna/svb0.c(Lxsna/jhg0;IZ)`.
4. `svb0.c(...)` is a wrapper that calls the normal `svb0.d(...)` navigation dispatcher. The Settings menu ID `0x7f0b1d7f` maps to the native `SettingsListFragment` route in that dispatcher.

**Conclusion:** the ordinary tap callback is `MenuListView$i.onClick()V`, reached through `UsableRecyclerView.onTouchEvent()` → inherited `UsableRecyclerView$e.onClick()V`. This is not a `View.OnClickListener` registration.

## Separate long-press path

- `UsableRecyclerView.onTouchEvent()` schedules `UsableRecyclerView$q` for holders implementing `$r`.
- `UsableRecyclerView$q.run()V` (method begins at line 43) invokes `UsableRecyclerView$r.S5()Z`.
- `MenuListView$i.S5()Z` (lines 679–725) is therefore the long-press callback and calls `svb0.d(...)`.
- The ordinary tap and long-press paths are distinct.

## Minimal Settings-only interception

The host patcher `.github/scripts/patch-vk-62837-settings.py` changes only `MenuListView$i.onClick()V` for the verified Settings ID `0x7f0b1d7f`:

- For that one ID, launch `dev.yagodka.host.VkYagodkaSettingsActivity`.
- For every other ID, preserve the original `svb0.c(...)` call unchanged.
- `S5()Z`, `svb0.d(...)`, all other menu entries, VK login/session, and VK API calls remain unchanged.
- The Activity is declared non-exported in the decoded host manifest and uses only local native UI/preferences.

This document records the audited integration contract. It does not claim that a host APK has been built, signed, installed, or runtime-tested.
