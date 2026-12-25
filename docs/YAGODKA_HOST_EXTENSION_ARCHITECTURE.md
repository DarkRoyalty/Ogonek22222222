# YAGODKA host-extension architecture

Status: skeleton implemented; no APK patching or host integration is claimed.

## Decision

YAGODKA uses a first-party runtime plus a narrow, version-scoped host compatibility boundary. This follows the *architectural separation* observed in Akane (feature/runtime namespace separated from host adapters), without copying Akane or VK code, assets, DEX, native libraries, resources, undocumented protocols or signing material.

The supplied original VK APK is a local reference input, not a repository dependency:

- Source package: `com.vkontakte.android`
- Source version: `10.2`
- Source versionCode: `62837`
- Source APK SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Intended derived application ID: `com.vknofeelings.app`

The Akane APK is used as a high-level architecture and behavior reference only. Its package/version/signature are not interchangeable with the supplied original VK build.

## Modules added

### `:core:yagodka-runtime`

First-party feature metadata and registration:

- `FeatureDescriptor`: stable feature ID, title, category, availability and optionality.
- `FeatureRegistry`: synchronized registration, duplicate rejection, lookup, category filtering and immutable snapshots.
- No reflection-based host modification, bytecode patching or hidden API calls.

### `:core:vk-host-compat`

Strict source-build compatibility boundary:

- `HostBuildIdentity`: source package/version/versionCode/source APK SHA-256 and derived YAGODKA application ID.
- `HostBuildConstraint`: exact-match validation; mismatches fail closed.
- `HostFeatureAdapter`: narrow contract for independently implemented integrations using documented and explicitly supported interfaces.
- No package/signature spoofing, authentication bypass, private VK internals or copied proprietary implementation.

The source APK identity and derived YAGODKA identity are deliberately separate. A modified app must use its own application ID and signing key; the original VK signing identity is not reused.

## Initial feature ownership

| Feature area | Owner | Current status |
|---|---|---|
| Navigation extensions | YAGODKA runtime | Planned integration |
| Neon Glass theme | YAGODKA runtime | Existing design work; registry integration pending |
| Settings extensions | YAGODKA runtime | Planned integration |
| Profile enhancements | YAGODKA runtime | Planned integration |
| Feed enhancements | YAGODKA runtime | Planned integration |
| Messaging enhancements | YAGODKA runtime | Planned integration |
| Voice Studio | YAGODKA runtime | Existing YAGODKA feature; integration pending |
| Privacy and backup | YAGODKA runtime | Existing/planned components; audit required |
| Diagnostics and stability | YAGODKA runtime | Existing/planned components; audit required |
| VK Music and VK Video | Included | Keep and implement as separate YAGODKA host features |

## Fail-closed integration rules

1. An adapter is enabled only for the exact source artifact/build it declares.
2. Missing or changed source identity means the adapter is skipped, not guessed.
3. Every optional feature must have a safe fallback and must not prevent the base application from starting.
4. Authentication, account data and server actions use supported, authorized interfaces only.
5. No private API, hidden API, certificate spoofing, token extraction, access-control bypass or undocumented protocol is introduced.
6. No host adapter is considered complete from class names or UI visibility alone; it needs behavior tests on the exact build.

## Packaging and licensing gate

The original VK APK is proprietary user-supplied input and is not committed to this public repository. Before distributing any derivative APK, confirm the applicable rights and distribution terms for the original app and all included dependencies. The repository also contains GPL-3.0 Fast Messenger source; do not combine it with proprietary VK host code or distribute a combined binary until GPL compatibility and corresponding-source obligations have been reviewed.

## Implementation completed in this commit series

- Added `:core:yagodka-runtime` and `:core:vk-host-compat`.
- Included both modules in Gradle settings and the app dependency graph.
- Added feature registry and exact source-build identity contracts.
- Added JUnit coverage for duplicate feature registration, category filtering, exact source matching and fail-closed mismatch behavior.

## Next implementation sequence

1. Run Gradle unit tests and assemble a debug APK in the project CI/local Android environment.
2. Audit the current YAGODKA runtime and feature modules for ownership, duplicated responsibilities and initialization order.
3. Register existing YAGODKA features centrally without changing their callbacks or data behavior.
4. Implement one supported integration surface at a time, starting with navigation and theme.
5. Validate package identity, own signing, official login/deep links, push and process recreation.
6. Only after legal/technical gates are resolved, decide whether any APK-level derivative workflow is appropriate. Otherwise retain YAGODKA as a standalone client with the same feature architecture.

## Validation status

Static repository wiring is committed. Gradle compilation, unit-test execution, device tests and APK generation have **not** been run in this work session. Do not treat the architecture skeleton as a working VK-derived APK.
