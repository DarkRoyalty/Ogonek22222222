# YAGODKA MOD — original VK host architecture

Status: architecture decision updated; the standalone YAGODKA client is no longer the target product. The exact original VK 10.2 APK has now been attached in the active work session; no modified VK APK has been produced yet.

## Product decision

The supplied official VK APK is the application base. YAGODKA is a narrowly scoped modification layer.

**Keep the original VK implementation unchanged wherever possible:**
- sign-in, account management and session lifecycle;
- VK networking and API integration;
- feed, profile, friends and communities;
- conversations, messages, attachments and notifications;
- calls, music, VK Video and the normal media player;
- original application startup and background services.

**Bring over only YAGODKA-owned additions:**
1. YAGODKA Neon Glass interface/theme and its screen components.
2. YAGODKA Voice Studio, including its local recording/editing UI and audio-processing pipeline.
3. The minimal settings/navigation entry points required to open those additions.

The only requested removal from the original VK UI is the VK Clips left-drawer entry. Ordinary VK Video and music remain from the original host; do not replace them with YAGODKA's standalone media implementations. The current patcher removes only the `menu_clips` XML item and does not remove internal Clips code or other entry points.

## Authentication decision

Do not add VK ID SDK, a new OAuth flow, a new token provider or a replacement login screen for this mod.

The host's existing VK authentication code remains in place. YAGODKA UI and Voice Studio must use the authenticated host context through the narrowest integration interface available in the selected build. Never read or export host cookies/tokens, translate one credential format into another, or introduce a parallel sign-in path.

Changing APK resources/DEX and signing a derivative can affect signature-bound authentication, deep links, push and app-to-app integrations. These must be tested on-device; the architecture does not promise that every official integration survives repackaging.

## Packaging model

This is an APK modification/rebuild, not an ordinary Android overlay application:

1. Keep the original VK APK as a local build input; never commit it, extracted DEX, proprietary resources, native libraries or signing material to the public repository.
2. Verify its SHA-256, package, version, SDK levels, ABI inventory and signer before applying any patch.
3. Decode only the resources/manifest needed for YAGODKA-owned UI and Voice Studio integration.
4. Build YAGODKA-owned code as a separately maintained extension payload, then integrate only the required classes/resources and narrowly scoped startup/navigation hooks.
5. Preserve original VK classes, resources, network stack and authentication implementation. Do not copy Akane code or use Akane's signing material.
6. Rebuild and align the APK, sign with a YAGODKA-controlled key, and verify package/signature/install behavior.
7. Test login, account switching, session restoration, push, deep links, process recreation, music, VK Video, Voice Studio recording and voice-message handoff.
8. Keep an exact host-build compatibility record. Any host update invalidates the patch until its compatibility checks pass again.

A changed APK cannot be signed with VK's private signing key. A derivative signed with a YAGODKA key cannot update the official VK installation in place; install/update behavior and any signature-bound host integrations require explicit device validation. Do not spoof VK's signing identity.

## Current repository inventory and migration boundary

The current repository is still a standalone Android application derived from Fast Messenger. It contains many independent client implementations and generated screens. Those screens are not automatically compatible with the original VK process.

Keep the existing source as the source pool during migration, but do not package the whole standalone client as the final mod. Selectively extract and adapt:
- the shared YAGODKA design tokens/components and visual resources;
- the screen fragments/components needed for the YAGODKA appearance;
- Voice Studio recording, editing and processing code;
- only the settings/navigation glue required to expose them inside the host.

Do not port the standalone YAGODKA implementations of login, profile, feed, messaging, music, video, account management or API clients into the host. The original VK versions own those functions.

## YAGODKA UI extension module

The first host-independent visual layer now lives in `mod/yagodka-ui`:
- centralized YAGODKA palette tokens for the deep plum background, glass surfaces, pink-violet accent gradient, borders and text;
- a dark Material 3 color scheme with explicit readable foreground colors;
- reusable `YagodkaTheme`, `YagodkaBackdrop` and `YagodkaGlassSurface` composables;
- reusable section headings, settings rows/groups, status pills and gradient actions;
- a typed settings ownership catalog and a scrollable YAGODKA settings overview with host-supplied navigation callbacks;
- a dedicated `YagodkaLocalSettingsStore` and Compose state bridge for local presentation preferences (compact dialogs, backdrop glow, reduced motion, message-preview visibility and bounded cache-limit preference); `YagodkaSettingsHostScreen` wires persistence into the settings overview, which exposes the local toggles and applies the backdrop-glow preference;
- no VK account, navigation, networking or data dependencies.

This is the canonical visual foundation for subsequent YAGODKA-owned screens. It is not yet applied to the original VK resources or screens. CI builds Debug and Release variants of this module together with Voice Studio; a successful AAR build validates the extension source only, not a rebuilt VK APK.

## Voice Studio integration contract

Voice Studio must remain YAGODKA-owned and isolated from the host's internal message implementation:
- recording/editing/preview remains in the YAGODKA extension;
- retain the existing audio-processing profiles and user-facing controls;
- expose a small output contract that returns a completed audio file/URI plus safe metadata;
- hand off through an explicit host-supported attachment/composer integration point;
- do not call private or guessed host methods and do not silently substitute a second login/session;
- if the exact host build has no supported handoff point, keep export/share as a fallback and report that direct composer insertion is not yet available.

## Compatibility and security rules

- The target APK must match the pinned package/version/hash before patching.
- Missing or changed host components must fail closed; never guess method offsets or patch an unknown build.
- Do not bypass authentication, access controls, certificate checks or server-side permissions.
- Do not extract tokens/cookies or bridge web credentials into native API credentials.
- No copied VK/Akane implementation code, assets, DEX, native libraries or signing keys.
- Do not upload proprietary APK inputs or generated derivative APKs to this public repository.
- Review licensing before redistributing any derivative. The existing repository contains GPL-3.0 Fast Messenger source; do not bundle it into a proprietary VK derivative without resolving the applicable license obligations.

## Known original VK reference

The prior audit recorded this user-supplied reference:
- File: `com.vkontakte.android_62837_rs.apk`
- Package: `com.vkontakte.android`
- Version: `10.2`, versionCode `62837`
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Signer SHA-256: `057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32`

These values are a historical baseline, not proof that the original APK bytes are currently available to the build process. Re-verify the actual input file before every patch run.

## Implementation stages

### Stage 1 — source and host intake
- Recover the exact original VK APK into a local, ignored input directory.
- Verify its hash and manifest against the baseline.
- Generate a host inventory and compare it with the Akane structural audit without copying Akane implementation.
- Select the minimal host integration points for startup, navigation entry and Voice Studio handoff.

### Stage 2 — extract YAGODKA payload
- Separate YAGODKA theme/components from standalone navigation and data sources.
- Extract Voice Studio into an Android library/extension payload with no dependency on Fast Messenger account/auth/network layers.
- Add an explicit interface for opening Voice Studio and returning a finished audio file.

### Stage 3 — integrate and rebuild
- Add YAGODKA initialization and menu entry to the exact host build.
- Apply YAGODKA visual resources only to approved host surfaces.
- Integrate Voice Studio and validate permission/lifecycle handling.
- Preserve original login and VK functionality; do not reimplement it.

### Stage 4 — verification
- Compare host DEX/resources before and after to confirm the patch scope is limited.
- Verify APK structure, package identity, signer and install/upgrade behavior.
- Run device tests for authentication, accounts, messaging, push, deep links, media and Voice Studio.
- Produce a local derivative APK only after legal and technical checks pass.

## APK intake and current validation status

The original APK is a local-only input. Put it in an ignored directory such as `local-input/` and run:

```powershell
python .github/scripts/verify-vk-host-apk.py --apk .\\local-input\\com.vkontakte.android_62837_rs.apk --report .\\local-input\\vk-host-report.json
```

The intake verifier checks ZIP integrity, package, version, version code, SHA-256, multidex inventory, native ABIs and the APK signer using Android SDK tools. Its defaults pin the audited baseline (`com.vkontakte.android`, `10.2`, `62837` and the previously recorded APK/signer hashes). Do not override a mismatch merely to make a different APK pass; audit a new host build first.

- Static audits of the original VK and Akane APKs exist in the documentation.
- The exact original VK APK has been supplied in the current work session. Its SHA-256 matches the pinned baseline and its ZIP integrity check passes. Android SDK manifest/signature verification and host inventory are still pending.
- The old standalone-client workflow has been archived and is no longer the active build. CI now validates the host-mod architecture boundary and the Voice Studio source pool instead of packaging a second VK client.
- Voice Studio now has a dedicated Android library module at `mod/voice-studio`; its UI receives conversation data through a host-neutral callback rather than importing Fast Messenger's `ConvoUseCase` or VK conversation model.
- Voice capture settings now use a dedicated YAGODKA SharedPreferences namespace rather than Fast Messenger `AppSettings`.
- YAGODKA UI preferences now have a separate `yagodka_local_settings` namespace. They are deliberately limited to local presentation preferences; VK account/privacy/server settings are not mirrored.
- CI compiles Debug and Release AAR variants for the isolated Voice Studio module. This validates the extension module, not a modified VK APK.
- No host patcher, host DEX/resource patch, or derivative VK APK has been produced yet.
- The next implementation step is to finish SDK-level manifest/signature verification, produce a local host inventory, and select only supported integration points for YAGODKA UI/Voice Studio. The current Voice Studio CI failure is a dependency-catalog issue (`androidx.activity:activity-compose` has no version); it is being corrected before any host packaging work.


## Supplied APK manifest and DEX inventory

A local, read-only inspection of the newly attached APK's binary manifest and DEX headers established:
- Package/version: `com.vkontakte.android`, `10.2` (`62837`).
- Manifest SDK levels: minSdk `28`, targetSdk `36`, compileSdk `36`.
- Application class: `com.vkontakte.android.VKApplication`.
- Main activity referenced by the manifest: `com.vkontakte.android.MainActivity`.
- Component inventory: 175 activities, 38 activity aliases, 77 services, 58 receivers and 18 providers.
- DEX inventory: 21 files, 235,072 class definitions in total.
- Native ABIs: `arm64-v8a` and `armeabi-v7a`.
- SHA-256 matches the pinned baseline and ZIP integrity passes.

This is structural metadata only. It does not identify a documented extension API or justify patching private VK lifecycle/navigation methods. The host's `VKApplication` and `MainActivity` remain untouched until a supported, narrowly scoped integration point is established. APK signer verification still runs through the separate Android SDK intake verifier; the previously audited signer fingerprint remains the expected baseline.


## Voice Studio host Activity and handoff contract

The isolated Voice Studio AAR now contributes a non-exported `VoiceStudioActivity` and a narrowly scoped `VoiceStudioHostBridge`:
- A verified host adapter may launch the Activity explicitly from within the same package using `VoiceStudioActivity.createIntent(context)`.
- `VoiceStudioContract` provides a typed Android Activity Result contract and returns a read-only `content://` URI plus conversation ID.
- The bridge can supply conversation IDs and display titles only; it has no authentication/session API.
- A FileProvider exposes only the app-private `voice-studio/` directory.
- If the host bridge is not installed, the conversation handoff action is unavailable; local recording, preview and export remain usable.

This is a prepared integration seam, not proof that the original VK UI already launches the Activity. The original host navigation still requires a verified, permitted entry point; no private VK methods are called by this module.

## VK host adapter module

The core/vk-host-compat module now contains the first concrete host-facing adapter layer:

- YagodkaVkHostPort is the narrow interface implemented by a verified VK host integration. It exposes only visible conversation summaries and a callback for the completed recording result.
- YagodkaVkHostAdapter.register(activity, host) registers the typed Activity Result contract during the host Activity lifecycle and installs the Voice Studio conversation bridge.
- openVoiceStudio() launches the non-exported Voice Studio Activity in the same application package.
- The result callback receives only a content:// audio URI and conversation ID. The VK host remains responsible for attaching that URI to its own composer using its normal, supported UI path.
- YagodkaHostMenu.items declares two YAGODKA-owned menu entries: Settings and Voice Studio. The host chooses the actual menu location and invokes the corresponding adapter/screen.
- YagodkaHostSettings embeds the YAGODKA settings surface and delegates original VK category navigation back to the host.

### Host-side wiring contract

The adapter must be registered from the host Activity's onCreate, before the Activity reaches STARTED. The host implementation supplies the conversation list from data already visible to the signed-in user and handles the returned URI through the existing composer flow. It must not read cookies/tokens or call guessed/private VK methods.

This module is now a compilable integration seam, not a patch to the official VK APK. No VK menu item is visible until a verified host source/extension point invokes these APIs. The original VK APK manifest, DEX and resources remain unchanged at this stage. The next step is to build the adapter and validate the Activity Result/FileProvider behavior, then connect it only at a host entry point established by the exact APK inspection.

## GitHub Actions build artifact

The active workflow `.github/workflows/build.yml` now builds and tests the three isolated extension modules and publishes their six Debug/Release AAR outputs as a downloadable GitHub Actions artifact named `YAGODKA-host-extension-<run number>`. It also includes a build manifest with the source commit and SHA-256 hashes. Unit-test reports are uploaded separately, including when a test step fails.

**This artifact is an extension payload, not an installable VK APK.** The current repository does not yet contain a verified patch that wires the extension into the original VK `MainActivity`/drawer. The workflow explicitly records that the VK host APK was not built; it must not package the standalone `:app` as a substitute.

The original VK APK and signing material remain excluded from the public repository. A later host-packaging job can be added only after the exact host menu integration has been verified and a secure private input/signing arrangement is configured. The derivative must use its own signing identity; it must not impersonate VK's signer.


## VK 10.2 native Settings integration — implementation status (2026-12-26)

This section supersedes earlier statements in this document that no VK host patcher or derivative APK exists.

- Target: the pinned com.vkontakte.android 10.2 (62837) APK with SHA-256 8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495.
- Work is isolated on branch mod/vk-62837-yagodka-prototype and draft PR #60. The main branch has not received the VK host patch.
- The patcher appends three native rows to SettingsListFragment.mr(II)V immediately before the existing BaseRecyclerFragment.sr(List, boolean) submission: Настройки YAGODKA, Voice Studio, and Тема оформления. The original VK settings rows and Settings route are retained; this is not an overlay.
- The first complete packaging attempt passed D8, host rebuild, DEX merge, zipalign and YAGODKA-key signing. Its emulator step was cancelled while the emulator runner failed to expose emulator-5554; that attempt did not produce an artifact and is not a runtime pass.
- The replacement emulator step creates an explicit API 35 ARM64 AVD, records adb devices -l before/during/after startup, discovers the actual online serial instead of assuming emulator-5554, waits for sys.boot_completed=1, and saves emulator/ADB/process/port diagnostics. If startup or installation fails, the bundle records runtime_status=NOT_VERIFIED with the reason; it does not mark the screen tests successful.
- Current validation run: GitHub Actions run #25, ID 51952045179, on commit 7db7f2788b98900fa82bf90b7355ef93e81b4c44. At the time this note was added, the job was still in progress; no encrypted APK artifact had yet been confirmed.
- Voice Studio is currently launchable as an Activity in the packaged host, but the verified VK composer/attachment handoff is not wired. Local recording/preview/export only; direct composer insertion remains incomplete.
- The Theme screen Activity is packaged, but the YAGODKA Theme Engine has not yet been applied across native VK screens. Do not describe global theme integration as complete.
- The derivative is signed with a YAGODKA-controlled key, not VK's key. It cannot update the official VK installation in place under the same package name.
- No new VK API methods were added. Authentication/session bypasses, cookie/token extraction, overlays, Akane code and media/API replacements remain out of scope.

## Final status — VK 10.2 native Settings build #26 (2026-12-26)

This final status supersedes the earlier in-progress run #25 note above.

- Primary workflow run #26: [51953342784](https://github.com/DarkRoyalty/Ogonek22222222/actions/runs/51953342784), commit `a450940046bfe93e10176252c99e2b861d7c8742`, conclusion: success.
- Uploaded artifact: `encrypted-vk-yagodka-native-settings-26`, artifact ID `17914138862`, 219,371,469 bytes. GitHub reports it is not expired. The artifact was downloaded and its ZIP contents checked: `private-bundle.enc`, `private-bundle.key.enc`, and `private-bundle.hmac`.
- The archive is encrypted. The AES-256-CBC key and IV are wrapped using the repository RSA public key with OAEP-SHA256. Decryption requires the matching private RSA key. The private RSA key is not included in the artifact or public repository and must not be published.
- The encrypted private payload contains the rebuilt APK, signature/package verification, native-list audit, runtime report and emulator diagnostics, plus the YAGODKA APK signing keystore and its private signing information. Keep the decrypted payload and signing material private.
- Static build checks passed: exact host hash/DEX inventory, native patch, D8, APK rebuild, DEX merge, zipalign, APK signature verification and package/version verification.
- Runtime result is **NOT_VERIFIED**. The x86_64 API 35 AVD was created, but the emulator did not become an online boot-complete ADB device within the 15-minute wait; `sys.boot_completed=1` was not observed. The archive includes ADB device snapshots, emulator output, process/port diagnostics and the runtime report. No claim is made that the three rows rendered or their Activity transitions worked on a device.
- The native row patch statically appends the three entries to `SettingsListFragment.mr(II)V` immediately before the original list submission. Physical-device or successful emulator testing is still required to confirm display and click navigation.
- Voice Studio → VK native composer/attachment handoff is **NOT_IMPLEMENTED**. Local recording, preview and export are not equivalent to composer integration.
- The YAGODKA Theme Engine applied across native VK screens is **NOT_IMPLEMENTED**. Packaging the theme Activity does not prove global theming.
- The APK is signed with a YAGODKA-controlled key, not VK's signer. It cannot update the official VK installation in place. Uninstalling the official app may be required; back up important local data before doing so.
- No new VK API methods were added. The VK host patch remains on `mod/vk-62837-yagodka-prototype`; `main` was not changed by this APK-specific work.
- This build is a prototype artifact, **not ready for general distribution** until runtime display/navigation is verified. Composer handoff and global Theme Engine remain separate unfinished stages.

## APK privacy and size reduction — audit-first status (2026-12-26)

- Added `.github/scripts/inventory-vk-apk-size-and-sdk.py`, a read-only inventory of APK compressed/uncompressed size by DEX, resources, assets, native libraries and other ZIP entries; native library size by ABI; largest entries; manifest permissions/components; and candidate MyTracker, AppMetrica, Firebase Analytics/Crashlytics, StatsHouse and ad-SDK indicators.
- The inventory is included in the private encrypted host-build bundle together with an original-versus-final APK byte comparison. The encrypted artifact size is not used as the APK size.
- No SDK classes, ad methods, services, receivers, permissions or network responses have been removed or stubbed at this stage. DEX string hits and package names alone do not prove that a component is active or safe to remove. A follow-up change requires traced initialization/call sites and targeted regression checks.
- No x86 ABI is present in the pinned baseline according to the prior intake inventory; both shipped ARM ABIs (arm64-v8a and armeabi-v7a) are retained to preserve device coverage. No locale/resource shrinking is applied before the actual resource-configuration inventory and tests.
- No runtime switch is exposed yet: a toggle that does not control a verified host hook would be misleading. A future switch may control YAGODKA-owned optional diagnostics; VK ad/analytics suppression can only be described as static after each verified component is actually disabled.
- Authentication, messages, feed, profile, push delivery and host networking are protected boundaries. No blanket network blocking, empty-response substitution, or generic SDK no-op patch is permitted.
- Runtime verification remains required. If the emulator does not boot, record `NOT_VERIFIED`; do not claim login or core VK flows have passed.
- Voice Studio composer handoff and global Theme Engine remain unfinished. `main` remains free of VK host patches; no new VK API methods are added.
