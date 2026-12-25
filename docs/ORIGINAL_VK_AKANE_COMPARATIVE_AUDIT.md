# Original VK ↔ Akane APK comparative audit

Date: 2026-12-25  
Repository: `DarkRoyalty/Ogonek22222222`  
Target branch: `main`

## Executive conclusion

The supplied Akane APK is not a standalone rewrite of VK. Its manifest declares the VK application class `com.vkontakte.android.VKApplication`, while its installed package identity is `ru.askja.akanevk`. The APK contains a large Akane-owned extension namespace (`dev.akane.runtime` and `dev.akane.patch`) alongside the VK application classes.

This is the useful architectural pattern for YAGODKA: keep the host application's normal behavior where permitted, and maintain YAGODKA-owned functionality as a separately organized extension layer with explicit host adapters. This audit does **not** establish that the exact original VK APK supplied in this session is the same host build against which Akane 56800046 was produced.

Do not copy Akane/VK DEX, native libraries, resources, app-specific assets, signing material, private endpoints or undocumented protocols into this repository. Implement independently owned YAGODKA functionality and use documented Android/VK interfaces. The APKs remain external, user-supplied build inputs, not repository source.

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

## User-requested YAGODKA scope

Retain the user's scope:
- preserve normal VK functionality where it is available and permitted;
- YAGODKA-owned identity and Neon Glass design;
- YAGODKA settings and navigation additions;
- profile and feed enhancements;
- messages and dialogs enhancements;
- Voice Studio and existing YAGODKA audio/voice work;
- diagnostics, stability, backup and privacy features where independently implemented.

Exclude from this port:
- VK Clips entry/surface only (remove this VK destination, while retaining VK Video and ordinary video playback);
- Akane-specific media integrations that are not required for YAGODKA's independently implemented music/video features.

YAGODKA retains its own Voice Studio, music, and video features as separate modules; only the VK Clips surface is excluded.

## Architecture decision

Use a two-layer design inspired by the observed Akane structure, but implemented independently:

1. **Host compatibility layer** — a small, version-scoped set of adapters for permitted VK UI/data integration points. Each adapter must have an explicit compatibility check and a safe no-op/fallback when its host surface is absent.
2. **YAGODKA runtime layer** — first-party modules for navigation, theme, settings, profiles, feed, messaging extensions, Voice Studio, privacy, backup and diagnostics.
3. **Feature registry** — central registration of modules, settings and navigation entries; no duplicate feature entry points.
4. **Persistence boundary** — explicitly distinguish local-only metadata from data synchronized with VK.
5. **Build boundary** — user-supplied APKs are local inputs only. Do not commit proprietary APK binaries or extracted DEX/resources to the public repository.
6. **Compatibility matrix** — record the exact host build/hash, adapter target, status, fallback and test evidence for every integration.

## Implementation sequence

### P0 — verify the host and packaging boundary
- Original VK manifest decoding is complete. Confirm the original package, version, min/target SDK, ABI and component declarations against this baseline.
- APK Signing Scheme v2/v3 certificate fingerprints are extracted for both APKs; validate the full signing lineage and any additional scheme metadata before making installation/update claims.
- Compare the original host build with the host version represented inside Akane; resolve the apparent version/build mismatch before relying on any version-specific adapter.
- Document the YAGODKA package/signature boundary and validate official VK authentication/deep-link requirements. Do not spoof VK's package identity or signing certificate.

### P1 — establish the independent extension skeleton
- Add YAGODKA-owned runtime module boundaries and a feature registry.
- Add a host-compatibility interface with explicit version/build metadata and no-op fallbacks.
- Add initialization diagnostics and crash-safe disablement for optional modules.
- Keep the existing Android/Kotlin project as the source of truth for YAGODKA-owned features.

### P2 — port by user-visible area
1. Navigation and drawer/dock surfaces.
2. Theme and appearance registry.
3. Settings registry and searchable settings.
4. Profiles and profile actions.
5. Feed presentation and post actions.
6. Dialog list and messaging enhancements.
7. Voice Studio integration.
8. Privacy, backup, diagnostics and stability.

### P3 — validate each host adapter
- Test against the exact selected host build.
- Confirm behavior on cold start, warm start, process recreation and host UI changes.
- Ensure optional extensions fail closed without breaking base VK screens.
- Test official authentication and server actions only through supported, authorized interfaces.
- Do not mark a feature complete from class names or a visible menu entry alone.

## Current limitations and confidence

- The Akane APK's structure and DEX class descriptors were inventoried; this is not full method/control-flow decompilation.
- The previous Akane audit archive contains inventories and reports, not the original DEX, native binaries or full resource payload.
- The original VK and Akane v2/v3 certificate fingerprints were extracted and differ; full signing lineage and additional signature metadata remain pending.
- No runtime screenshots or device traces were included in this comparison.
- The current repository includes GPL-3.0 Fast Messenger source. Do not combine that code with the proprietary VK host package or distribute a combined APK until licensing compatibility and distribution obligations have been reviewed.
- Therefore, the report supports an architecture decision and a prioritized investigation plan, not a claim that a working APK patcher or YAGODKA-on-VK build has already been produced.

## Source artifact integrity

The user-provided Akane audit archive is stored in the user's Library as `akane-vk-full-audit-reference.zip`. It is an audit artifact, not source code. Its metadata and class catalog were cross-checked against the supplied Akane APK's SHA-256 and DEX class-definition counts during this comparison.
