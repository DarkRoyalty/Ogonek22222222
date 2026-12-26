# VK ID return callback audit

Status: **redirect URI recovered from earlier APK decompilation; runtime patch awaits the exact target host APK**.

Audit base: `main` at `fb59d9ce215598d741cfa3a748638d845c2b7252`.
Working branch: `fix/vk-id-return-callback`.

## Callback evidence recovered from earlier APK decompilation

- VK ID Client ID: `2274003` (confirmed by the user).
- Redirect URI observed in the decompiled host: `vk2274003://vk.ru/blank.html`.
- Callback component observed: `HostedVkIdReturnActivity`.
- Intent contract observed: `ACTION_VIEW`, `CATEGORY_DEFAULT`, `CATEGORY_BROWSABLE`, scheme `vk2274003`, host `vk.ru`, path `/blank.html`.
- An intermediate `HostedVkIdBrowserActivity` was also observed; its `onNewIntent()` was identified as part of browser-return handling.

This evidence came from an earlier decompilation, not the current source tree. The original host APK itself is not currently present in this repository branch, so the exact component package, manifest flags, and dispatch implementation must be verified against the APK used for the target build before patching.

## Current repository findings

1. `app/src/main/AndroidManifest.xml`
   - Declares `.MainActivity` as the exported launcher activity.
   - Its only intent filter is `MAIN` + `LAUNCHER`.
   - It does not declare the observed `vk2274003://vk.ru/blank.html` callback or `HostedVkIdReturnActivity`.
2. `app/src/main/java/com/vknofeelings/app/MainActivity.kt`
   - `MainActivity` extends `FragmentActivity`.
   - It uses `launchMode="singleTop"` through the manifest.
   - No `onNewIntent()` implementation or callback dispatch is present.
3. `app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt`
   - The sign-in entry is `https://vk.com/login` in an embedded Android WebView.
   - Web navigation is allowed only for HTTPS hosts under `vk.com` and `vk.ru`.
   - Non-VK/custom-scheme navigation is blocked by `shouldOverrideUrlLoading`; no return dispatch exists.
4. `app/build.gradle.kts`
   - No VK ID SDK dependency is declared in the application module.
5. The architecture documentation keeps the existing host authentication and does not add a separate VK ID SDK/OAuth flow.

## Why the runtime patch is not applied yet

The observed URI targets `HostedVkIdReturnActivity` in the decompiled host. That Activity and its implementation are absent from this repository's current source tree. Replacing it with `.MainActivity` or creating a same-named placeholder would not reproduce the host callback behavior and could drop VK ID's return state.

The exact target host APK is needed to verify the receiving component's fully qualified class name, manifest attributes, dispatch/finish behavior, and how the browser Activity forwards the return intent. Do not infer that a VK checkpoint/QR screen is an application defect; verification remains server-controlled.

## Preserved scope

No runtime code has been changed. This branch does not modify:
- VK authentication, VK ID, OAuth, QR/checkpoint handling, password or recovery UI;
- login/session/token/cookie handling;
- VK API methods;
- launcher activity, navigation, or WebView behavior.

## Required next input

Upload the exact original host APK used for the target build (or its decompiled manifest and complete implementation/smali for `HostedVkIdReturnActivity` and `HostedVkIdBrowserActivity`). The previously observed URI is `vk2274003://vk.ru/blank.html`; the APK is required to verify the receiving component before wiring it into this repository.

## Verification status

- Static repository audit: completed.
- Redirect URI: observed as `vk2274003://vk.ru/blank.html` in earlier APK decompilation; re-verification against target APK pending.
- Expected host callback: `HostedVkIdReturnActivity`; exact package/class and implementation verification pending.
- Runtime device test: **not run**.
- APK build/sign: **not run** — no runtime patch applied.
- QR/password/“Забыли пароль?”/“Отмена” regression test: **not run** — authentication code remains unchanged.
