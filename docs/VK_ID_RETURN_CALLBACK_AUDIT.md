# VK ID return callback audit

Status: **blocked — no existing callback URI is declared in this repository**.

Audit base: `main` at `fb59d9ce215598d741cfa3a748638d845c2b7252`.
Working branch: `fix/vk-id-return-callback`.

## Findings

1. `app/src/main/AndroidManifest.xml`
   - Declares `.MainActivity` as the exported launcher activity.
   - The only intent filter is `MAIN` + `LAUNCHER`.
   - No custom scheme, verified HTTPS App Link, VK ID callback path, or callback activity is declared.
2. `app/src/main/java/com/vknofeelings/app/MainActivity.kt`
   - `MainActivity` extends `FragmentActivity`.
   - It uses `launchMode="singleTop"` through the manifest.
   - No `onNewIntent()` implementation or callback dispatch is present.
3. `app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt`
   - The current sign-in entry is `https://vk.com/login` in an embedded Android WebView.
   - Web navigation is allowed only for HTTPS hosts under `vk.com` and `vk.ru`.
   - Non-VK/custom-scheme navigation is currently consumed by `shouldOverrideUrlLoading`; there is no verified return target to dispatch.
4. `docs/YAGODKA_OFFICIAL_AUTH_INTEGRATION.md` and `docs/YAGODKA_HOST_EXTENSION_ARCHITECTURE.md`
   - The recorded architecture decision explicitly keeps the host's existing authentication and does not add a separate VK ID SDK/OAuth flow.
5. `app/build.gradle.kts`
   - No VK ID SDK dependency is declared in the application module.

## What this means

The repository does not contain an authoritative redirect URI to wire up. Creating a URI such as an arbitrary `yagodka://...` would be guessing and would not make VK ID redirect to it. Likewise, adding a new SDK/One Tap/OAuth integration would change the authentication surface, contrary to the requested scope.

The current embedded website flow may complete inside WebView, but this repository does not establish that it is the VK ID mobile-app/browser handoff flow. The source alone cannot prove that the observed QR/checkpoint screen is an application defect.

## Preserved scope

This audit-only branch intentionally changes no runtime code. It does not modify:
- VK authentication, VK ID, OAuth, QR/checkpoint handling, password or recovery UI;
- login/session/token/cookie handling;
- VK API methods;
- the launcher activity, navigation, or WebView behavior.

## Required evidence before a safe callback patch

Provide or identify the exact VK ID authorization entry point/configuration used by the target build and its registered redirect URI (or the official VK ID SDK callback contract for that exact integration). The callback must be sourced from that configuration, not invented. Once identified, the smallest safe patch can add only the matching manifest routing and Activity intent delivery while leaving the authentication implementation untouched.

## Verification status

- Static source audit: completed.
- Callback URI discovery: **not found**.
- Runtime device test: **not run** — no authoritative callback exists in source to test.
- APK build/sign: **not run** — this audit branch contains documentation only and does not produce an installable APK.
- QR/password/“Забыли пароль?”/“Отмена” regression test: **not run** — runtime authentication code was intentionally not changed.
