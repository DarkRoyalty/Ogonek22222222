# Fast Messenger session architecture audit

Date: 2026-12-24
Repository: DarkRoyalty/Ogonek22222222
Audited ref: main
Audited HEAD: ef7c4aebd9d7f835cb03482b84fa4f356dfa73cf

## Executive summary

The repository contains two application entry paths:

- The launcher activity declared by `app/src/main/AndroidManifest.xml` is `.MainActivity`, resolved in the app namespace `com.vknofeelings.app`. This is `com.vknofeelings.app.MainActivity`, the YAGODKA Compose shell.
- The legacy Fast Messenger activity is `dev.meloda.fast.presentation.MainActivity`. It hosts `RootScreen` and the old navigation graph, but it is not the launcher activity declared in the manifest.

The current YAGODKA shell uses `VkIdLoginScreen`, `VkAuthManager`, `VkSessionStore`, and its own `VkApiClient` calls. Its native messages screens call VK methods using the VK ID token. The diagnostics supplied for this project show that VK rejects messages methods with error 15.

The old Fast Messenger account restoration path exists in source, but it is not invoked by the current launcher activity. Therefore, restoring or repopulating its Room account row alone will not make the current YAGODKA shell use that session.

## Current launcher path

1. Manifest declares `com.vknofeelings.app.MainActivity` as exported launcher activity.
2. `com.vknofeelings.app.MainActivity` calls `setContent { NoFeelingsTheme { YagodkaRoot(...) } }`.
3. `YagodkaRoot` creates `VkAuthManager` and reads the VK ID session.
4. Login is handled by `VkIdLoginScreen`; the token is stored by `VkSessionStore`.
5. Native profile/messages screens use the VK ID token through `VkApiClient`.

The current launcher path does not instantiate the legacy `dev.meloda.fast.presentation.RootScreen` or call `MainViewModel.onAppResumed()`.

## Legacy Fast Messenger restoration path

The old path remains in source:

- `app/src/main/kotlin/dev/meloda/fast/MainViewModel.kt`
  - `onAppResumed()` calls `loadAccounts()`.
  - `loadAccounts()` calls `GetCurrentAccountUseCase`.
  - If a Room account is found, it copies the legacy account fields into `UserConfig`, applies the Long Poll state, and loads the profile.
- `core/domain/.../GetCurrentAccountUseCase.kt`
  - Reads `AccountsRepository.getAccountById(UserConfig.currentUserId)`.
- `core/data/.../db/AccountsRepositoryImpl.kt` and `core/database/.../dao/AccountDao.kt`
  - Read and persist legacy account rows.
- `core/data/.../UserConfig.kt`
  - Holds legacy runtime values: `accessToken`, `fastToken`, `trustedHash`, and `exchangeToken`.
- `core/data/.../FastMessengerSessionProvider.kt`
  - Wraps only the existing legacy `UserConfig.accessToken`; it does not acquire or refresh credentials.
- `core/data/.../AccessTokenInterceptor.kt`
  - Adds a non-empty legacy token only to `api.vk.ru` and `api.vk.com`.

This path is reachable only through the legacy Fast Messenger activity/root flow, not through the manifest launcher activity.

## Legacy authentication status

- `feature/auth/src/main/.../LoginViewModel.kt` still contains the historical password/silent-token exchange flow and references the messenger app secret.
- `feature/auth/AuthModule.kt` exists, but `applicationModule` does not include `authModule`.
- `core/data/di/DataModule.kt` does not register the legacy Auth/OAuth repositories.
- `app/build.gradle.kts` still includes `implementation(projects.feature.auth)`, so the old auth feature remains a compile/runtime dependency even though its Koin module is not installed.
- The old credential acquisition flow must not be re-enabled or used. Do not restore password grant, embedded secrets, silent token exchange, cookie extraction, or private/undocumented endpoints.

## Session separation

There are two distinct session models:

1. VK ID session: encrypted by `VkSessionStore`, refreshed by `VkAuthManager`, used by the current YAGODKA shell.
2. Legacy Fast Messenger session: Room `accounts` row plus in-memory `UserConfig`, consumed by the legacy data layer and interceptor.

Copying a VK ID token into `UserConfig` or the legacy Room table does not grant VK messages permissions and is not a valid session bridge. The project diagnostics show VK error 15 for messages methods with the current VK ID token.

## Safe next steps

1. Keep VK ID as the only current interactive sign-in path.
2. Keep the legacy repositories and domain models isolated from credential acquisition.
3. Do not wire VK ID tokens into `FastMessengerSessionProvider`.
4. Decide explicitly whether the legacy Fast Messenger activity/navigation is to be removed or re-integrated. Do not leave two competing application roots by accident.
5. Before re-integrating any legacy data path, verify its HTTP client, API host allowlist, token source, and error handling. A provider returning null is preferable to silently substituting an unrelated token.
6. Treat native VK messages as unavailable while the required methods are denied. Do not present a WebView page as native messaging or use WebView cookies as API credentials.

## Scope and limitations

This is a source-level audit of the repository at the stated HEAD. It does not inspect the user's device database, prove whether Android backup restored app data, or validate a locally built APK. No authentication or session code was changed by this audit.

## Follow-up: legacy root detachment (2026-12-24)

Follow-up audited HEAD: `cd5b16dc1e9e4c645e3291e18ab9c85758ee83ef`.

The manifest confirms that the launcher is `com.vknofeelings.app.MainActivity`; the old `dev.meloda.fast.presentation.MainActivity` was not registered as an activity. Its `RootScreen` was the only old root that instantiated the legacy `MainViewModel` and wired `authNavGraph`.

The following unreachable legacy root files were removed from the app source:

- `app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt`
- `app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt`
- `app/src/main/kotlin/dev/meloda/fast/MainViewModel.kt`

The Koin registration for `MainViewModel` had already been removed in the preceding commit. The current YAGODKA launcher and its `MainActivity` were not changed.

The app module no longer has `implementation(projects.feature.auth)`. `AppGlobal` now reads the generated `com.vknofeelings.app.BuildConfig` instead of importing BuildConfig from the auth feature. The `:feature:auth` project remains included in `settings.gradle.kts` for now; it is not a dependency of the app module. This avoids deleting or restructuring the feature project before checking whether other modules or tooling still reference it.

Preserved:

- `core:data` account/session storage and repositories;
- conversations, message-history, chat-materials and Long Poll feature modules;
- current YAGODKA launcher, VK ID session flow and screens;
- crash handling and network observer.

Not changed:

- no VK API methods, OAuth scopes, token values, or VK ID behavior;
- no legacy password-authentication flow was re-enabled;
- no WebView cookies were exposed or copied into API credentials.

Verification status: source references in the inspected app entry files no longer point to `feature.auth`, `MainViewModel`, or the removed legacy root. A GitHub Actions build has not yet been confirmed for this follow-up; treat compilation as unverified until CI reports a result.
