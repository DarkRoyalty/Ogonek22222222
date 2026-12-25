# YAGODKA × original VK 10.2 — integration readiness

Status: input APK recovered and integrity-checked; YAGODKA Preview and extension modules build successfully. No modified VK APK has been produced.

## Verified host input

The original user-supplied APK was recovered from the Library for local inspection.

- File: `com.vkontakte.android_62837_rs.apk`
- Package/version: `com.vkontakte.android` / `10.2`
- Version code: `62837`
- Size: `210,591,690` bytes
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- ZIP integrity: passed
- DEX inventory: 21 files
- Required APK entries: `AndroidManifest.xml` and `resources.arsc` present

The full APK remains a local-only input and is not committed to this public repository.

## Verified YAGODKA build

GitHub Actions run [#2476](https://github.com/DarkRoyalty/Ogonek22222222/actions/runs/51858118091) completed successfully.

Artifacts:
- `YAGODKA-preview-apk-2476` — standalone installable Preview APK
- `YAGODKA-host-extension-2476` — compiled YAGODKA extension AARs
- `YAGODKA-host-extension-test-reports-2476` — test reports

The Preview APK is a separate application. The AARs are extension libraries. Neither is a modified VK APK.

## Existing integration surface

The repository contains:
- `mod/yagodka-ui` — YAGODKA theme and settings UI;
- `mod/voice-studio` — local Voice Studio recording and processing;
- `core/vk-host-compat` — host-facing contracts, menu IDs, lifecycle-aware Activity launchers and pass-through routing.

The host adapter is currently a contract only. It is not registered from the original VK process and is not connected to VK's actual drawer or composer.

## Integration gate

The APK audit has not established a documented, supported VK extension API for registering third-party drawer entries or attaching a custom composer. The original VK build uses private application internals for these surfaces.

Do not describe the current adapter as a working VK integration. Do not guess private method names, patch obfuscated navigation code, hook private classes, or bypass authentication/signature checks.

Until a supported host extension point is available, the verified work can safely proceed on:
1. the resource-only removal of the single audited `menu_clips` drawer item;
2. standalone validation of YAGODKA Settings and Voice Studio;
3. a documented external Activity/intent handoff where the host or Android explicitly supports it.

An external Activity/intent entry is not the same as a native VK drawer integration. Direct insertion into VK's private drawer/composer remains blocked pending a supported integration surface.

## Preserved host behavior

Do not replace or rewrite original VK authentication, accounts, API, feed, profile, messaging, calls, music, VK Video or the normal video player. Only the single VK Clips drawer item is in the requested removal scope.

## Signing and installation

Any derivative APK rebuilt with a YAGODKA-controlled key has a different signer from official VK. It cannot update the official VK installation in place under VK's signature. Never spoof VK's signing identity. Keep derivative builds local unless licensing and redistribution rights have been reviewed.
