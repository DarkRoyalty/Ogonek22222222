# P0 Account Core — Akane behavior port

## Scope

This branch introduces a YAGODKA-owned account foundation. It does not copy Akane code and does not implement a new VK authentication endpoint.

## What is implemented

- Account metadata records with stable local `accountId` values.
- Active-account selection, account listing, upsert, and removal.
- Account-scoped preference namespaces for data migrated in later PRs.
- AES-GCM encryption of official VK OAuth token bundles using an Android Keystore key.
- Authenticated additional data binds each encrypted token to its account ID.
- Token expiry handling with a 60-second safety window.
- Optional refresh through an injected `VkOfficialTokenRefresher`; no refresh URL, grant, client secret, or unsupported OAuth behavior is assumed.
- Koin registration through `accountCoreModule`.

## Session boundaries

1. `VkOfficialTokenStore` stores only tokens delivered by a separately approved official VK OAuth provider.
2. The store is not connected to `UserConfig`, `FastMessengerSessionProvider`, or the legacy Room `accounts` table.
3. The existing Fast Messenger session restore path is preserved unchanged; it does not acquire or refresh credentials.
4. `VkWebSessionManager` remains the sole owner of the official website's WebView cookie lifecycle. This branch does not read cookies, inspect cookie values, or export WebView credentials.
5. The official-token store and WebView session are intentionally separate. The WebView session is not represented as an OAuth token.

## Important current-repository limitation

The current `main` does not contain an active VK ID OAuth implementation: the experimental VK ID integration was removed in the recent security cleanup. The current shell still contains the WebView login path and a separate legacy Fast Messenger session restoration path.

Therefore this PR provides secure storage and account-management primitives, but it does not claim that a VK ID token can access `messages.*`, and it does not claim that new official OAuth credentials can already be acquired. A separately approved, documented VK OAuth flow must be connected before the official token store is populated.

## Explicitly excluded

- Password grant and direct password collection.
- Embedded client secrets.
- App ID/client identity spoofing or imitation of the official VK client.
- AkaneClientIdentity and Akane's internal VK bridges.
- WebView cookie extraction or transfer into API credentials.
- VK ID token substitution for Fast Messenger credentials.
- New VK API methods, Long Poll changes, or changes to the existing native messaging runtime.
- Automatic WebView background message sending.

## Not included in this P0 foundation

- Account-switch UI.
- Migration of existing global local stores to account-scoped namespaces.
- Migration or encryption of the legacy Fast Messenger Room token column.
- Separate Android WebView data directories per account.
- A concrete refresh implementation; the optional interface must be implemented only if the official provider supports it.

These are deliberately separate follow-ups because they affect existing runtime behavior or require a supported official auth provider. No existing cache, WebView, or Fast Messenger session is silently rewritten.

## Validation checklist

- Kotlin compilation.
- Debug APK packaging.
- APK signature verification.
- Verify that the account/token classes are registered in Koin.
- Verify that no password-grant or client-secret flow is installed by this PR.
- Verify that WebView session code and legacy Fast Messenger restore code are unchanged.
