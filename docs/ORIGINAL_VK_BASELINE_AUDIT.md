# Original VK APK baseline audit — YAGODKA NEXT

## Scope

This document records the first static inventory of the user-supplied APK and the current YAGODKA NEXT repository. It is an initial baseline, not a complete manifest/dependency/security audit and not a claim that the APK can be rebuilt from source.

## Supplied APK

- File: `com.vkontakte.android_62837_rs.apk`
- Size: 210,591,690 bytes
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- ZIP entries: 19,922
- DEX files: 21
- Native libraries: 93
  - `arm64-v8a`: 47
  - `armeabi-v7a`: 46
- Assets entries: 1,384
- Resource tree includes a large drawable/layout inventory and compiled `resources.arsc`.
- Embedded Kotlin tooling metadata reports Kotlin Gradle plugin 2.2.10, Gradle 8.14.3, and Java source/target compatibility 17. These are embedded metadata observations, not proof of the complete original build configuration.
- Native library names include media/image processing, WebRTC-related, SQLite/MMKV and other platform components. Their presence does not establish that each is used by every app flow.

The binary Android manifest has now been decoded: package `com.vkontakte.android`, versionName/versionCode `10.2` / `62837`, minSdk 28, targetSdk 36, compileSdk 36, application class `com.vkontakte.android.VKApplication`, 175 activities, 38 activity-aliases, 77 services, 58 receivers, 18 providers, 100 uses-permission and 4 uses-permission-sdk-23 declarations. The APK Signing Scheme v2/v3 certificate SHA-256 is `057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32`. Full signing lineage and any additional signature scheme metadata remain unverified.

## Current YAGODKA NEXT repository baseline

- Repository: `DarkRoyalty/Ogonek22222222`
- Default branch: `main`
- Audited tree commit: `5d6c0761b301ab51990a39cf13b6d000a74a6218`
- Tree entries: 1,284
- License declared by repository metadata and project notices: GPL-3.0; the Fast Messenger upstream source is separately identified in `THIRD_PARTY_NOTICES.md`.
- Application ID and namespace: `com.vknofeelings.app`
- Current Gradle configuration: compileSdk 37, targetSdk 37, minSdk 26, Java 21.
- The app is a multi-module Kotlin/Compose project with core and feature modules. The main manifest currently uses the Fast Messenger application class and main activity.
- CI contains a long ordered sequence of Python source generators/normalizers/verifiers. README currently says APK packaging is temporarily paused during interface integration.
- Existing docs include `AKANE_REFERENCE_FEATURE_AUDIT.md`, which explicitly defines Akane as a high-level feature/interaction reference, not a source-code or asset port.

## Architectural decision

Treat the original VK APK as a compatibility and behavior reference. Do not treat its compiled DEX/native libraries/resources as a source tree that can simply be imported into the GPL-3.0 YAGODKA repository.

The implementation direction is an independently maintained YAGODKA client with an original UI and codebase:
1. Preserve YAGODKA application identity, existing modules and original YAGODKA-owned features.
2. Use the original VK app to inspect expected screen behavior, navigation patterns, states and user-visible workflows.
3. Use the Akane audit as a feature checklist and interaction reference.
4. Implement matching capabilities in YAGODKA using documented Android APIs, documented VK APIs and dependencies whose licenses permit the intended use.
5. Keep local-only enhancements explicitly separate from server-synchronized VK data.
6. Do not copy proprietary VK/Akane implementation code, obfuscated classes, app-specific assets, private endpoints, signing material or undocumented protocols.
7. Do not bypass VK authentication, access controls, privacy settings, paid features or platform restrictions.

A separately signed YAGODKA package cannot assume access to integrations that are restricted to VK's original package/signature. Authentication and any SDK/deep-link integrations must be validated with the actual YAGODKA application ID and its authorized configuration.

## Next audit tasks

### APK forensics
- Decode the binary manifest and record package, version, SDK levels, permissions, exported components, providers, services and activities.
- Inspect signing certificate metadata and APK split/ABI assumptions.
- Produce a dependency/native-library inventory without assuming redistribution rights.
- Identify screen/resource groupings and map them to user-visible workflows; avoid copying protected resources.
- Compare runtime behavior using user-provided screenshots or controlled device observations.

### YAGODKA compatibility map
- Map each VK workflow to an existing YAGODKA route, repository, use case, model and API method.
- Mark each item as: already implemented, incomplete, not implemented, local-only, API-restricted, or requires device validation.
- Identify duplicate generators and define one authoritative patch/normalization pipeline before expanding features.
- Keep routine work on `main`, consistent with the project's established workflow; do not replace the current architecture until the compatibility map and build strategy are reviewed.

### Required additional reference
The exact Akane APK `akane.56800046.apk` has now been recovered from the user's Library and compared structurally with the original VK APK. See `docs/ORIGINAL_VK_AKANE_COMPARATIVE_AUDIT.md` for hashes, DEX descriptor counts, namespace inventory, architectural findings and remaining limitations. The original VK binary manifest and signing metadata are still pending decoding. Compare package structure and high-level modification surfaces only; do not copy proprietary implementation code or assets.

## Acceptance criteria

- Every claimed APK fact is backed by decoded metadata or a reproducible inventory command.
- Every ported feature has a YAGODKA-owned implementation and a documented API/permission boundary.
- No feature is marked complete based only on a menu item or generator script.
- Existing auth, messaging, Voice Studio and local data features are regression-tested.
- The final package identity, signing, update/install behavior and VK authorization are tested independently.
