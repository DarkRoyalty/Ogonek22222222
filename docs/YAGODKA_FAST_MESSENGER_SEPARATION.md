# YAGODKA / Fast Messenger separation

Status: staged extraction. This document records the intended ownership boundary and the first build-system decoupling step. It does not claim that the legacy standalone app has already been removed.

## Target

YAGODKA is a first-party modular extension layer intended to be hosted by the supplied original VK application. Fast Messenger is not the target runtime, authentication provider, session store, navigation owner, or application shell.

The final VK-hosted YAGODKA build must not depend on:
- the Fast Messenger application class or launcher activity;
- Fast Messenger account/session restoration or credential storage;
- Fast Messenger Long Poll service or its dependency graph;
- Fast Messenger feature modules, UI components, DI graph, or navigation;
- Fast Messenger-specific Gradle convention plugins at YAGODKA module boundaries.

The original VK application remains the host. Existing VK sign-in, session, network, messaging, audio, and video behavior remains owned by VK.

## Repository ownership map

### YAGODKA-owned modules

- `core/yagodka-runtime`: feature metadata and lifecycle-independent registry.
- `core/vk-host-compat`: narrow host contracts and adapter boundary. It must not read credentials or call guessed private APIs.
- `mod/yagodka-ui`: YAGODKA theme, components, settings catalog, local settings, and settings activity.
- `mod/voice-studio`: standalone YAGODKA voice recording/editing feature with a host-neutral result contract.

These modules may use AndroidX, Kotlin, Compose, coroutines, and other ordinary public libraries. They must not import `dev.meloda.fast.*`, `dev.meloda.fast.common.AppGlobal`, or Fast Messenger feature packages.

### Legacy extraction source

- `app/`, `core/common`, `core/data`, `core/domain`, `core/network`, `core/database`, `core/datastore`, `core/presentation`, `core/ui`, and `feature/*` currently contain or depend on Fast Messenger implementation.
- `third_party/fast-messenger` is retained temporarily as a provenance/licensing and comparison source while independently useful YAGODKA-owned functionality is extracted.
- These legacy paths are excluded from the root YAGODKA Gradle build and are not part of the VK-hosted YAGODKA extension. They remain in the repository temporarily as an extraction reference. Do not copy their application shell, authentication/session code, or service graph into YAGODKA modules.

Do not delete the legacy source pool until all required YAGODKA-owned functionality has an independent implementation, tests, and an explicit license/provenance review. Do not redistribute third-party code without satisfying its license obligations.

## First decoupling step

YAGODKA-owned modules now use a separate included build at `yagodka-build-logic/`. It is not part of Fast Messenger's `build-logic/` project. The root plugin management includes both builds independently. YAGODKA-owned modules use these YAGODKA build conventions:
- `yagodka.android.library`
- `yagodka.android.library.compose`

The conventions configure Android/Kotlin/Compose directly and do not call the Fast Messenger `dev.meloda.fast` Gradle helpers. The legacy `build-logic/` project registers only `fast.*` plugin IDs. Existing Fast Messenger modules retain their old `fast.android.*` conventions until they are retired or replaced.

## Extraction rules

1. Copy only functionality that is independently useful and has clear YAGODKA ownership.
2. Replace Fast Messenger models with small YAGODKA-owned data contracts.
3. Replace Fast Messenger DI lookups with constructor injection or explicit host ports.
4. Replace Fast Messenger navigation with stable YAGODKA feature IDs and host callbacks.
5. Keep authentication, session, network and messaging transport owned by the original VK host.
6. Keep music and video playback/catalog mechanisms untouched in VK.
7. For every extracted feature, add unit tests and a boundary check before removing its source dependency.
8. Remove Fast Messenger Gradle conventions and source references from YAGODKA modules before removing the legacy source pool.
9. Do not claim the final separation until a clean build of the YAGODKA extension succeeds without Fast Messenger modules or source.

## VK Clips visibility policy

`core/vk-host-compat/VkClipsMenuPolicy` contains a deliberately narrow, host-neutral visibility decision:
- it recognizes only the exact audited VK 10.2 source fingerprint;
- it targets only the audited Clips drawer item ID (`0x7f0b1d5b`);
- all other VK menu items and unknown host builds remain visible.

This is a tested policy contract, not an installed hook or a patched APK. The current repository still has no supported public VK extension point that calls this policy from the real drawer renderer. Do not describe Clips as removed until that host integration exists and the resulting APK is tested.

## Current known blockers

- The repository's launcher `app` still declares `dev.meloda.fast.common.AppGlobal`.
- `app/MainActivity` still restores a Fast Messenger session and starts its Long Poll service.
- The old Fast Messenger application, feature modules, and core modules remain as source files but are no longer included in the root Gradle build. Their source extraction and final archival/removal remain outstanding.
- The existing host adapter contract is present, but its integration into the original VK host is not yet wired.

These are explicit extraction tasks, not hidden assumptions.
