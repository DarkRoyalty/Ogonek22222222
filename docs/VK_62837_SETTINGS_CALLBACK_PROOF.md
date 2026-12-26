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

## Current integration decision

The drawer callback proof is useful for understanding how VK opens Settings, but it is **not** the insertion point for the requested YAGODKA rows.

- Do not replace the drawer Settings action with a separate Activity.
- Do not patch `MenuListView$i.onClick()V` to bypass `SettingsListFragment`.
- Preserve the native route through `svb0.c(...)` / `svb0.d(...)` / `svb0.e(...)`.
- The complete native list audit is recorded in VK_62837_NATIVE_SETTINGS_LIST_AUDIT.md.
- The confirmed append-only insertion point is SettingsListFragment.mr(II)V, immediately before BaseRecyclerFragment.sr(List, boolean), at decoded Smali line 2944.
- The adapter is SettingsListFragment$e; ordinary rows use native view type 1, model SettingsListFragment$a, and the existing onItemClick callback route.
- The patcher appends the three YAGODKA rows to the freshly built list before the original adapter submission. It does not replace the drawer callback or native Settings route.

The earlier separate-Activity interception approach and overlay preview module have been removed from the working branch. The current VK workflow builds and tests the native-list patch; its APK result is not accepted until build, signature verification and emulator smoke test finish successfully.
