# VK 10.2 (62837) native SettingsListFragment audit

## Source and CI

- APK: com.vkontakte.android 10.2, versionCode 62837
- SHA-256: 8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495
- Decode/audit workflow: run 51948416296, success
- Report artifact: 17912550439, vk-native-settings-audit-15

## Confirmed native list construction

1. The class com/vkontakte/android/fragments/SettingsListFragment.smali contains mr(II)V (method begins at Smali line 1172).
2. The method constructs a fresh ArrayList of settings rows. Its final native submission is BaseRecyclerFragment.sr(List, boolean), at decoded Smali line 2944.
3. The list is the inherited BaseRecyclerFragment.w0 collection. The settings adapter reads this same collection through xsna.ars0.X0().
4. The concrete adapter is SettingsListFragment$e. It extends xsna.ars0; getItemCount() reads the list size and getItemViewType() reads the row model's view-type field.
5. The native row model is xsna.ars0$a: field a is the view type, field b is the payload, and field c is the adapter flag. Factory ars0$a.a(type, payload) creates the flag-1 row used by ordinary clickable settings entries.
6. The payload is SettingsListFragment$a, which extends xsna.tep0$a. Its constructor (iconId, title, klzCallback) is present in the native fragment.
7. For view type 1, SettingsListFragment$e.onCreateViewHolder() creates the native xsna.tep0 holder and binds the fragment's onItemClick FunctionReference. tep0.M7() binds the icon/title to VK's VkCell; tep0.onClick() passes the bound row model to that existing callback.
8. The fragment's obfuscated Br(SettingsListFragment, SettingsListFragment$a) callback routes class destinations, host navigation objects, or the row's klz.invoke() callback. This is the confirmed click route for the native settings row.

## Confirmed insertion point

Append the three YAGODKA row models to the fresh list in SettingsListFragment.mr(II)V, immediately before the existing BaseRecyclerFragment.sr(List, boolean) call at line 2944.

This is after VK's own settings rows have been assembled and before the existing adapter receives the list. It preserves:
- the original SettingsListFragment screen and route;
- the original SettingsListFragment$e adapter;
- the native row type 1 / tep0 / VkCell rendering;
- the native onItemClick callback dispatch;
- all existing VK settings rows and their order.

The row model can use a dz31$h(CharSequence) title and a klz.invoke() callback. A YAGODKA-owned callback implementation opens only explicit, same-package YAGODKA Activities.

## Intended appended rows

1. **Настройки YAGODKA** → dev.yagodka.ui.YagodkaSettingsActivity
2. **Voice Studio** → com.vknofeelings.yagodka.voice.VoiceStudioActivity
3. **Тема оформления** → dev.yagodka.ui.YagodkaThemeActivity

They are appended after the native VK rows; they do not replace the native Settings route.

## Scope and limitations

- Drawer tap tracing is separate: MenuListView$i.onClick() remains the ordinary drawer tap callback; it is not the native settings-list insertion point.
- The patch does not add VK API methods.
- No cookies, tokens, password grant, Akane identity/secrets, or authentication bypasses are used.
- No overlay Activity, floating panel, or SYSTEM_ALERT_WINDOW permission is added by the patch.
- Voice Studio's local recording/library/processing UI is supplied by the YAGODKA module. Direct composer handoff still requires a host bridge that uses an already-supported host path; the current bridge defaults to no conversation list until such a path is wired.
- A decoded Smali audit proves the insertion contract, not successful runtime rendering. Final acceptance requires the signed APK and runtime test results.


## Expanded YAGODKA category rows — 2026-12-26

This addendum supersedes the earlier "three rows" description for the current branch implementation. The patcher now appends thirteen YAGODKA entries to the native list:

- Настройки YAGODKA
- Voice Studio
- Тема оформления
- Внешний вид
- Сообщения
- Навигация
- Лента
- Приватность
- Сеть
- Резервные копии
- Обновления
- Хранилище
- Специальные возможности

All entries continue to use VK's existing clickable row factory and callback dispatch. Category rows pass a stable category ID into YagodkaSettingsActivity; the root, direct theme and Voice Studio entries keep their explicit destinations. The patch remains pinned to the audited mr(II)V method shape and fails closed if the method/register/callback contract changes.

The YAGODKA settings catalog now documents each reference area, intended behavior, adapter and availability. Unsupported or unconnected rows are informational and disabled; they are not fake switches. Voice Studio has a persistent Parameters tab for Original/Clean/Studio profiles, 48–128 kbit/s bitrate, NoiseSuppressor, AcousticEchoCanceler and AutomaticGainControl. System effects are conditional on Android device support.

The original VK settings rows and routes remain unchanged. No new VK API methods, Akane code/assets, password grant, secrets, AkaneClientIdentity, cookie extraction or VK 15 bypass are introduced. See docs/YAGODKA_AKANE_SETTINGS_ADAPTER_MATRIX.md for the full feature-to-adapter matrix.

CI and runtime verification for this expanded patch are pending.
