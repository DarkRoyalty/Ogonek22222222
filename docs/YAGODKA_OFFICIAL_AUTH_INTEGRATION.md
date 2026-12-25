# YAGODKA NEXT — official VK authentication integration

## Current state found in the repository

- The app package is `com.vknofeelings.app`; the current app is not a binary overlay of the original VK APK.
- `MainActivity` routes `YagodkaPage.AUTH` to `VkWebLoginScreen`, which opens `https://vk.com/login` in Android WebView.
- `VkWebSessionManager` persists the website cookies only. It explicitly does not expose them as API credentials.
- The Fast Messenger login feature contains a legacy username/password grant flow. Its client secret is intentionally blank in `VkConstants`, so it is not a usable or appropriate sign-in path.
- `FastMessengerSessionRestorer` restores an already stored legacy account; it does not acquire credentials.

## Target

Use VK's supported VK ID Android SDK as the authentication boundary, while keeping YAGODKA's UI and feature modules independent.

The public VK ID Android SDK currently documents:
- Maven artifact: `com.vk.id:vkid`
- SDK release line: `2.7.x` (the current release observed during this audit is `2.7.3`)
- initialization via `VKID.init(application)`
- sign-in via `VKID.instance.authorize(...)`
- token renewal via `VKID.instance.refreshToken(...)`
- callback results via `VKIDAuthCallback`

Official SDK source and setup documentation:
- https://github.com/VKCOM/vkid-android-sdk
- https://id.vk.ru/about/business/go/docs/ru/vkid/latest/vk-id/connection/android/install

## Required app configuration

A VK ID application must exist in the VK ID business cabinet. Its VK ID Client ID and Client Secret are not assumed to be the same thing as a legacy VK Standalone API application ID.

The SDK's documented Android integration uses the following manifest values:
- `VKIDClientID`
- `VKIDClientSecret`
- `VKIDRedirectHost` (normally `vk.ru`)
- `VKIDRedirectScheme` (format `vk{clientId}`)

Do not commit credentials to Git. Supply build-time values through protected CI/release configuration. Since SDK configuration is packaged into the mobile app as manifest metadata, treat these as mobile-client credentials, not as a server-side secret capable of protecting privileged backend operations.

## Session boundaries

- A VK ID access token is an official VK ID credential. Store it with platform-appropriate protection and use it only through supported VK ID/API integrations.
- Do not turn WebView cookies into API tokens.
- Do not convert a VK ID token into Fast Messenger `fastToken`, `trustedHash`, or `exchangeToken`.
- Do not revive the legacy password grant, embed confidential client secrets in Kotlin, imitate the official VK package/signature, or bypass VK authorization/permission checks.
- Native Fast Messenger-only messaging paths remain separate until VK officially authorizes the required integration. A successful VK ID login must not be reported as proof that those separate credentials exist.

## Rollout sequence

1. Confirm the VK ID Client ID and configure protected build values.
2. Add the official SDK repository and dependency, initialize it in the application, and register the VK ID callback.
3. Replace only the YAGODKA sign-in entry screen with the official VK ID authorization UI, retaining YAGODKA's surrounding navigation and visual system.
4. Persist the returned VK ID session using an encrypted, versioned store; implement refresh and explicit logout.
5. Expose a typed VK ID session provider only to YAGODKA features that use supported endpoints.
6. Keep the WebView website session separate; never bridge cookies into native API authentication.
7. Test login, cancellation, denied permissions, expired/refreshable tokens, logout, process restart, and absent VK app/browser fallback.

## Compatibility note

The original VK APK's internal authentication implementation is not source code available to this project. The original APK has a different package identity and signing certificate. Repackaging or copying its private authentication internals is not a supported overlay mechanism. The supported SDK approach preserves the intended user experience without pretending YAGODKA is the official VK binary.
