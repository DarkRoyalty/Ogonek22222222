# Original VK ↔ Akane APK comparative audit

Date: 2026-12-25  
Repository: `DarkRoyalty/Ogonek22222222`  
Target branch: `main`

## Executive conclusion

The supplied Akane APK is not a standalone rewrite of VK. Its manifest declares the VK application class `com.vkontakte.android.VKApplication`, while its installed package identity is `ru.askja.akanevk`. It contains a large Akane-owned extension namespace alongside the VK application classes.

**Current YAGODKA decision:** use the original VK APK as the host and transfer only YAGODKA's own interface/theme and Voice Studio. Preserve original VK authentication, accounts, API, feed, profile, messaging, music, video, calls and other existing functions. VK Clips alone remains excluded as previously requested. Do not build another full VK client or replace original screens and services with Fast Messenger implementations.

Akane is a structural reference for how a host extension can be organized, not source code to copy. Do not copy Akane/VK DEX, native libraries, resources, app-specific assets or signing material. The exact original VK input must be re-verified before any version-specific integration. See `docs/YAGODKA_HOST_EXTENSION_ARCHITECTURE.md` for the binding product decision.

## Input APK identities

### Original VK supplied in this conversation

- File: `com.vkontakte.android_62837_rs.apk`
- Size: 210,591,690 bytes
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- ZIP entries: 19,922
- DEX files: 21
- DEX class definitions counted from each DEX `class_defs` table: 235,072
- Manifest package: `com.vkontakte.android`
- Manifest versionName/versionCode: `10.2` / `62837`
- Manifest minSdk/targetSdk/compileSdk: 28 / 36 / 36
- Manifest component counts: 175 activities, 38 activity-aliases, 77 services, 58 receivers, 18 providers, 100 uses-permission and 4 uses-permission-sdk-23 declarations
- Application class: `com.vkontakte.android.VKApplication`
- APK Signing Scheme v2/v3 certificate SHA-256: `057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32`
- Native libraries: 93 (47 arm64-v8a, 46 armeabi-v7a)
- Asset entries: 1,384

The original APK's binary manifest has now been decoded. Its package, version, SDK levels, application class and component counts are recorded above. The original VK and Akane signing certificates are different. Akane's certificate fingerprint is recorded below. A package/signature change means the Akane APK is not an update to the original VK installation; validate installation, login redirects, push, backup and deep links independently.

### Akane supplied from the user's Library

- File: `akane.56800046.apk`
- Package: `ru.askja.akanevk`
- Application class: `com.vkontakte.android.VKApplication`
- Version name: `akane.133`
- Version code: `56800046`
- Size: 210,039,839 bytes
- SHA-256: `a1f92837238c96f7bd2b5629ae4732020619253b0f7430b50caa2fa7fa0fc29d`
- ZIP entries: 17,129
- DEX files: 22
- DEX class definitions: 214,972
- Akane namespace descriptors: 9,667 (9,604 runtime + 60 patch + 3 additional Akane-named integration descriptors)
- Native libraries: 90 (45 arm64-v8a, 45 armeabi-v7a)
- Resource entries: 15,573
- Asset entries: 1,377
- Manifest minSdk/targetSdk/compileSdk: 24 / 37 / 36
- Manifest inventory from the prior decoded audit: 243 activities, 418 activity-aliases, 74 services, 60 receivers, 22 providers, 81 uses-permission and 4 uses-permission-sdk-23 declarations.
- APK Signing Scheme v2/v3 certificate SHA-256: `4f40730c96091960343fd0f90b0b9815b8a2c7fb6d426d186c7e8bd2a7008ef2`.

The Akane APK's manifest identifies the VK Application class as its application class. This is strong structural evidence that Akane is integrated into the VK app lifecycle rather than being a fully separate social client.

## DEX comparison

Counts below were read from DEX class definition tables in both supplied APKs. They are structural counts, not source-level decompilation.

| Metric | Original VK | Akane |
|---|---:|---:|
| DEX files | 21 | 22 |
| Class definitions | 235,072 | 214,972 |
| Unique class descriptors | 235,072 | 214,972 |
| Akane namespace descriptors | 0 | 9,667 |

Descriptor-set comparison:

- Shared exact class descriptors: 167,443
- Descriptors found only in original VK: 67,629
- Descriptors found only in Akane: 47,529
- Shared descriptors as a fraction of original VK descriptors: 71.23%

All 21 same-named DEX paths differ byte-for-byte between the two APKs. The Akane APK adds `classes22.dex`. This is consistent with a modified/rebuilt application, but does not by itself reveal which methods were changed or prove that the two APKs use the same exact VK host revision.

The large descriptor differences are a compatibility warning: before selecting any host integration point, verify it against the exact VK build that will be the YAGODKA base. Do not assume a bridge targeting a class from another VK revision will work.

## Akane-owned architecture visible in the APK

The static feature inventory reports these top-level Akane class counts:

| Area | Class descriptors |
|---|---:|
| UI and feature screens | 3,974 |
| Media | 2,100 |
| Messages | 988 |
| Navigation | 539 |
| Host integration adapters | 414 |
| Feed | 310 |
| Theme | 173 |
| Settings | 140 |
| Backup and recovery | 114 |
| Network resilience | 95 |
| Push and notifications | 91 |
| Profiles | 64 |
| Diagnostics | 63 |
| OTA/update infrastructure | 51 |
| Search | 43 |
| Privacy | 39 |
| Stability | 38 |
| Stories | 26 |
| Other modules | Remaining descriptors |

The Akane-specific package layout separates concerns:

- `dev.akane.runtime`: user-facing features, state, settings, persistence, services and policies.
- `dev.akane.patch`: narrow adapters for VK-host surfaces.
- `dev.akane.runtime.host.vk8191`: version-labelled host compatibility adapters.
- `dev.akane.runtime.AkaneInitProvider` and `AkaneDeferredInitializer`: manifest-visible/startup initialization indicators.
- `dev.akane.runtime.settings.AkaneFeatureRegistry`: feature registration indicator.
- `dev.akane.runtime.navigation.AkaneNavigationRegistry`: navigation registration indicator.
- `dev.akane.runtime.theme.AkaneInteractiveThemeRegistry`: theme target registry indicator.

These names establish the existence and organization of components, not their complete method behavior. A method-level audit is still required before describing a particular adapter's exact operation.

### Host adapter examples

The APK's class descriptor inventory includes adapters for:
- profile menu and profile ID copy;
- feed swipe, post presentation, text expansion and share fallback;
- dialog grouping, dialog time and read-until;
- profile tabs and community tabs;
- presence and sharing order;
- account and message-author presentation;
- VK chat layout and attachment/composer surfaces.

These are useful as a *catalog of integration surfaces* to investigate. They are not code to transplant.

## Current YAGODKA mod scope

Keep the original VK host implementation:
- authentication, account management and session lifecycle;
- networking, API integration, feed, profile, friends and communities;
- conversations, messages, attachments, notifications and calls;
- music, VK Video and the ordinary video player.

Transfer only YAGODKA-owned functionality:
- Neon Glass interface/theme and the selected YAGODKA visual components;
- Voice Studio, including its recording, editing and processing pipeline;
- the minimum navigation/settings entry points required to open those additions.

Exclude only the VK Clips surface. Do not remove ordinary VK Video or music. Do not port YAGODKA's standalone login, network client, profile, feed, messaging, music or video implementations into the host.

## Architecture decision

Use a focused APK modification/rebuild workflow:

1. Verify the exact original VK APK by hash, manifest, version, ABI and signer.
2. Keep the APK and extracted proprietary payload out of the public repository.
3. Extract the YAGODKA theme/components into an independently maintained extension payload.
4. Extract Voice Studio into a standalone Android library/payload with no dependency on Fast Messenger authentication or networking.
5. Add only the minimal host startup/navigation integration needed for the YAGODKA UI and Voice Studio.
6. Keep the original VK authentication and data/network implementations in place; do not add VK ID SDK or an alternate login flow.
7. Rebuild and sign with a YAGODKA-controlled key. Never spoof VK's signing identity.
8. Verify login, accounts, deep links, push, messaging, music, VK Video and Voice Studio on the exact modified APK.

This is not a normal Android overlay app: an APK derivative requires controlled manifest/resource/code integration and device validation. The original VK private signing key is not available, so the derivative cannot update the official installation in place under VK's signature.

