# VK 10.2 (62837) + YAGODKA mod integration plan

Status: intake identity verified / Smali prototype blocked on local decode toolchain  
Target branch: `mod/vk-62837-yagodka-prototype`  
Base commit: `50c043a35d7743d7c824e2e33678de78a4a7d167`

## 1. Product target

Build a clearly branded, unofficial YAGODKA mod APK using the original VK Android APK as its host base. This is not a standalone YAGODKA client and must not be presented as an official VK release. The original VK APK remains unchanged.

Target host baseline:

- Package: `com.vkontakte.android`
- Version name: `10.2`
- Version code: `62837`
- Original APK SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- Original signer SHA-256: `057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32`
- DEX count in the inspected APK: 21

The hash and signer above are the approved baseline identity. Reject any other APK until it is separately audited and approved.

## 2. Hard boundaries

- Preserve VK's normal sign-in, session lifecycle, feed, messages, and native navigation.
- Do not extract, export, transform, or persist VK cookies, passwords, access tokens, or other credentials in YAGODKA code.
- Do not add password-grant flows, embedded application secrets, client-identity spoofing, certificate spoofing, signature checks bypasses, or access-control workarounds.
- Do not copy Akane source, binaries, assets, or proprietary implementation. Use only independently written YAGODKA code and public/documented interfaces where available.
- Do not integrate Akane music/video features or VK music/video functionality. Voice Studio remains in scope.
- Do not alter VK Clips in this prototype.
- Preserve all original VK menu items and route unknown identifiers through the original dispatcher.
- Give the mod its own product identity and signing key. Never claim it is an official VK build.
- Do not upload the proprietary base APK or full decoded VK source to the public repository or public Actions artifacts.

## 3. Audit baseline and known integration seams

A prior successful local intake/decode of the exact 62837 APK established:

- `MenuListView.smali` is under `smali_classes10/com/vkontakte/android/ui/widget/`.
- Relevant menu methods identified: `c()Ljava/util/ArrayList;`, `d(I)Landroid/view/MenuItem;`, `e(Z)V`, `g()V`, and `setCurrentItemId(I)V`.
- The navigation dispatcher `svb0.smali` is under `smali_classes12/xsna/`.
- Relevant dispatcher methods identified:
  - `d(Lxsna/jhg0;IZLandroid/os/Bundle;I)Ljava/lang/Class;`
  - `e(Lxsna/jhg0;Ljava/lang/Class;Landroid/os/Bundle;Z)V`

The prior audit indicates that `MenuListView.e(Z)` rebuilds the AppCompat menu and backing item list; `MenuListView.g()` handles selected-item navigation; `svb0.d/e` participate in class-based navigation. These are candidate seams, not permission to patch without re-auditing the exact decoded input. Do not copy method bodies into reports or use offsets/line numbers from another build.

The current repository already contains first-party modules:

- `:core:yagodka-runtime`
- `:core:vk-host-compat`
- `:mod:yagodka-ui`
- `:mod:voice-studio`

It also contains a host bridge contract and isolated module builds. Those modules are not yet injected into the VK host APK. Existing host compatibility code currently assumes a documented/supported host boundary; it must be explicitly redesigned for a version-pinned, opt-in mod integration adapter without introducing credential access or generic private-API scraping.

## 4. Integration architecture

Use a version-pinned host adapter and a separate YAGODKA namespace. The intended implementation layers are:

1. **Host intake and identity gate**
   - Verify ZIP integrity, package, version name/code, SHA-256, signer, DEX count and native ABIs.
   - Decode only the verified 62837 input in a private CI workspace.
   - Keep original APK and decoded tree out of public artifacts.

2. **YAGODKA runtime**
   - Keep feature registration and settings state in first-party YAGODKA modules.
   - Move mod-owned classes to a consistent namespace rooted at `dev.yagodka` (including Voice Studio; remove mixed/legacy namespaces where safe).
   - Do not depend on VK credentials or private auth storage.

3. **First host entry**
   - Add two YAGODKA-owned menu destinations: Settings and Voice Studio.
   - Add menu entries without deleting or renumbering native VK items.
   - Route only YAGODKA-owned stable IDs to YAGODKA; all other IDs pass through to the original VK dispatcher.
   - Keep a compatibility guard for exactly VK 10.2 / 62837 and fail closed on unknown host builds.

4. **Settings and theme prototype**
   - First prototype should open YAGODKA Settings from a YAGODKA-owned drawer/menu entry.
   - Apply YAGODKA theme tokens only to YAGODKA-owned screens in the prototype; do not globally replace VK resources or recolor all VK screens yet.
   - Preserve a route back to original VK settings.

5. **Voice Studio follow-up**
   - Integrate as a second YAGODKA-owned destination after the settings prototype is verified.
   - Preserve the existing recording pipeline and composer callback contract.
   - Do not introduce a new VK login or credentials bridge.
   - Any interaction with the VK composer must use a narrow host callback with validated recording output.

6. **APK assembly and signing**
   - Merge first-party DEX and resources deterministically; resolve resource IDs and manifest declarations rather than copying raw AAR files into the APK.
   - Keep host APK package identity changes explicit. Use a distinct mod application ID if required for side-by-side installation; document effects on deep links and notifications.
   - Sign with a dedicated YAGODKA mod key stored only in Actions secrets/local secure storage.
   - Never use VK's original signing key or claim the modified APK is signed by VK.

## 5. Staged implementation

### Stage A — audit and reproducible intake

- Reacquire the exact approved APK into a private workspace.
- Verify all baseline identity fields.
- Decode and generate a structural-only audit report.
- Recheck menu/dispatcher method signatures and required resources for this exact input.
- Record tool versions and hashes. Do not publish APK or full Smali.

### Stage B — settings/theme vertical slice

- Build the YAGODKA settings module as host-loadable code.
- Register one YAGODKA-owned Settings entry in the VK menu.
- Wire a stable route into the settings Activity/screen.
- Add a return path to VK and verify all native menu routes remain unchanged.
- Produce a signed prototype APK and run static APK checks.

### Stage C — Voice Studio vertical slice

- Add a Voice Studio menu route.
- Verify record, cancel, save/return, and callback behavior.
- Keep output local until the user explicitly sends it through the native composer.
- Validate audio file MIME/type/size and lifecycle cleanup.

### Stage D — subsequent modules (separate PRs)

- Account Core / multi-account only through supported VK account flows; no token/cookie harvesting.
- Local Messages Core: folders, drafts, history, hidden chats, archive and scheduling as local metadata/features; do not imply server-side message deletion or hidden server state.
- Navigation, themes and settings expansion.
- Feed/local caching improvements.
- Network and backup/update tooling with explicit user consent and no credential export.
- Music/video features remain excluded.

## 6. Verification and release gates

A prototype is not complete until all checks pass:

- Exact host baseline verified before decode.
- Decode succeeds and expected menu/dispatcher seams are present.
- DEX/resource/manifest merge succeeds.
- APK package/version/label/icon are correct for the unofficial mod.
- APK signature verifies against the YAGODKA mod certificate.
- No credentials or secrets are present in added classes, resources, logs, or artifacts.
- Native VK menu items and navigation pass-through are preserved.
- YAGODKA Settings opens and returns without crashing.
- Voice Studio is tested separately before it is enabled in the prototype.
- CI report records host version/hash, included modules, excluded modules, run IDs and pass/fail results.

## 7. Intake verification and current blockers / truthful status

### Verified private input (2026-12-26)

The exact local APK from the user's ChatGPT Library was materialized into a private working directory and checked without uploading its bytes to GitHub. Results:

- File: `com.vkontakte.android_62837_rs.apk`; size: `210591690` bytes.
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`.
- Binary manifest: package `com.vkontakte.android`, version name `10.2`, version code `62837`, application `com.vkontakte.android.VKApplication`, compile/target SDK 36, min SDK 28.
- ZIP integrity: PASS; DEX files: 21; all DEX headers valid.
- APK Signature Scheme v2: signer certificate SHA-256 `057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32`; cryptographic signature and APK content digest both verified.
- No APK bytes, signing key, credentials, or decoded source were committed or uploaded as workflow artifacts.

### Repeatable local intake

`.github/scripts/verify-vk-host-apk.py` is the canonical gate. It checks expected size and SHA-256, ZIP integrity, manifest package/version, DEX headers/count/class definitions, native ABIs, and the signer certificate using Android SDK `apkanalyzer`/`aapt` and `apksigner`. Run it on a trusted local workstation where the APK and Android SDK are available:

```powershell
$env:YAGODKA_VK_HOST_APK = 'D:\\private\\com.vkontakte.android_62837_rs.apk'
python .github/scripts/verify-vk-host-apk.py --report .\\private-output\\vk-62837-intake.json
```

Keep the input APK and generated report in a private local directory; do not commit them. For the full repeatable local intake plus Apktool decode and structural seam report, run from the repository root:

```powershell
.\\.github\\scripts\\prepare-vk-62837-private-intake.ps1 -ApkPath 'D:\\private\\com.vkontakte.android_62837_rs.apk' -KeepDecoded
```

This downloads only pinned Apktool 3.0.3 (SHA-256 checked), verifies the host first, decodes into the user's local AppData private workspace, and emits only a structural seam report. It does not upload the APK or decoded source. The repository workflow only syntax-checks the intake tools and builds isolated YAGODKA libraries; it does not receive or publish the host APK.

### Remaining implementation blockers

- The active execution container has no Android SDK build-tools, `apksigner`, Apktool, or JADX, and network DNS is unavailable, so official `apksigner`/Apktool/JADX binaries cannot be installed in this session. The v2 signature was independently verified locally using the APK Signing Block and cryptographic verification; the committed repeatable intake gate intentionally uses official Android SDK tools on the developer workstation.
- The exact APK has not yet been decoded in this active workspace. The earlier structural map is not sufficient to make a safe bytecode patch; exact method bodies, resource IDs, and route semantics must be re-audited from this input.
- No VK-host Smali patch has been committed. No unified VK + YAGODKA APK has been assembled, signed with a YAGODKA key, or runtime-tested.
- The existing Actions workflow builds isolated AARs and a standalone preview APK only; a green run is not evidence of a host-mod build.

Next step: run the committed intake gate on the private APK using Android SDK tools, then decode that same hash locally with pinned Apktool/JADX, regenerate a structural-only audit, and implement the Settings → Theme vertical slice. Do not mark the prototype as built until a signed, verifiable mod APK exists.
