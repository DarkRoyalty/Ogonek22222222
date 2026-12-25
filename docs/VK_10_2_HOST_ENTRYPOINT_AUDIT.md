# VK 10.2 host entry-point audit

## Audited input

- Package: `com.vkontakte.android`
- Version: `10.2` (`versionCode=62837`)
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- The APK is an external local input. It is not stored in this repository.

## Confirmed class-level structure

- `com.vkontakte.android.MainActivity` is the declared main activity.
- `MainActivity.onCreate(Bundle)` calls `com.vk.navigation.NavigationDelegateActivity.onCreate(Bundle)` as part of its startup path. The original host navigation lifecycle is therefore not a safe place to replace or bypass.
- `com.vkontakte.android.ui.widget.MenuListView` is a dedicated native drawer/menu view.
- `MenuListView` owns a `RecyclerView`-based list and an internal adapter.
- Its method `e()` invokes `VKActivity.getMenuInflater()` and `MenuInflater.inflate(...)`, then applies visibility and title adjustments, builds a list of visible menu entries, and notifies the adapter.
- `com.vkontakte.android.ui.bottomnavigation.BottomNavigationView` is a separate native bottom-navigation component.

## Integration decision

The native drawer/menu is the most promising user-visible insertion point for the YAGODKA and Voice Studio entries. The extension adapter now exposes a pure menu dispatcher and host callbacks, but the APK has not been patched.

Before changing the APK, the next inspection must resolve the exact menu resource ID, item IDs, callback/selection route, and lifecycle owner associated with `MenuListView.e()`. These are not inferred from obfuscated method names. A verified patch must preserve all original menu entries and delegate all original selections unchanged.

## Explicitly not done

- No DEX instruction has been modified.
- No manifest component has been injected into the original APK.
- No original VK class or resource has been replaced.
- No authentication/session data is read or changed.
- No new APK has been signed or produced.

## Signing note

Any modified APK would need to be signed with a different signing key because the original VK private signing key is not available. This changes the package signature and can affect update compatibility and integrity-dependent behavior. The original APK signature is not preserved by repackaging.