# VK ID return callback audit

Status: **the exact YAGODKA-NEXT-2.0-test.apk has now been obtained and inspected. The callback implementation exists, but its manifest configuration is deliberately left unconfigured and disabled. A narrow manifest-only fix is technically identifiable; no patch has been applied yet because the APK is produced from a different repository than this PR's source branch.**

## Exact target artifact

Source workflow: [Ogonek3333333 Actions run 52019954586](https://github.com/DarkRoyalty/Ogonek3333333/actions/runs/52019954586)

- Artifact: `YAGODKA-NEXT-2.0-installable-test` (artifact ID `17939649901`)
- APK inside: `YAGODKA-NEXT-2.0-test.apk`
- APK SHA-256: `62d60f6f4092b7801d5631c859351879cb37725f9c4f991a1cba7f4941ca2bad`
- Package: `app.vkcat.next`
- Version: `VK CAT 2.2.4-test`, versionCode `10`
- Label: `YAGODKA NEXT 2.0`
- Signing: APK Signature Scheme v3 verified; signer certificate DN `CN=YAGODKA NEXT Test, O=YAGODKA, C=US`.
- Workflow head branch: `ui/yagodka-next-eight-screens`
- Workflow head SHA: `5fe227d79282d4b4aa705f09ba0c770376e35a08`
- Build job `build-branding-apk`: completed successfully; align/sign and artifact upload steps succeeded.

This is the target APK for this callback investigation. The three Library `yagodka-preview-debug*.apk` files are unrelated preview artifacts and are excluded from the target analysis below.

## Confirmed callback contract in the target APK

The target APK contains:
- `app.vkcat.next.auth.HostedVkIdReturnActivity`
- `app.vkcat.next.auth.HostedVkIdBrowserActivity`
- `HostedVkIdFlow` and `HostedVkIdRequest`

The decompiled implementation establishes this contract:

1. `HostedVkIdRequest` derives the redirect URI as `vk` + VK ID client ID + `://vk.ru/blank.html`. For the previously confirmed client ID `2274003`, that resolves to `vk2274003://vk.ru/blank.html`.
2. `HostedVkIdReturnActivity` receives only `ACTION_VIEW`, passes the URI to the existing `HostedVkIdFlow.receive(...)`, then launches the existing `HostedVkIdBrowserActivity` when the flow accepts the return.
3. `HostedVkIdRequest.callback(...)` checks the exact redirect URI and the per-attempt `state`; the existing flow rejects malformed/provider-error responses and completes the existing authentication attempt. The browser activity retrieves the already-pending browser URL from the flow.
4. `HostedVkIdActivitiesKt.hostedVkIdClientId(...)` reads the activity metadata key `app.vkcat.next.VK_ID_SCHEME`; it accepts only a value matching `vk([1-9][0-9]{0,9})` and only when `HostedVkIdReturnActivity` is enabled.

## Root cause confirmed in the target APK manifest

The target APK's `AndroidManifest.xml` currently declares:

- `HostedVkIdReturnActivity` with `android:enabled="false"` and `android:exported="true"`.
- Metadata `app.vkcat.next.VK_ID_SCHEME="vkcat-unconfigured"`.
- An existing `VIEW/DEFAULT/BROWSABLE` filter with `scheme="vkcat-unconfigured"`, `host="vk.ru"`, and `path="/blank.html"`.
- `HostedVkIdBrowserActivity` is present and non-exported, as expected for the internal browser handoff.

Therefore the callback is **not registered for the actual client ID** and the return activity is disabled. The helper necessarily returns no configured client ID, which explains the “return not configured” state. This is not a missing callback Activity or missing `onNewIntent()` implementation.

## Minimal manifest-only configuration identified

For the confirmed client ID `2274003`, the existing receiver/filter can be activated by changing only the manifest configuration:

- Set `HostedVkIdReturnActivity android:enabled="true"`.
- Change `app.vkcat.next.VK_ID_SCHEME` metadata value from `vkcat-unconfigured` to `vk2274003`.
- Change the existing filter's `android:scheme` from `vkcat-unconfigured` to `vk2274003`.
- Keep `host="vk.ru"`, `path="/blank.html"`, `VIEW`, `DEFAULT`, `BROWSABLE`, and the existing Activity classes unchanged.

No new receiver, custom callback scheme guess, MainActivity callback dispatch, SDK dependency, or replacement OAuth flow is needed. The existing flow remains responsible for validating the callback and its state.

## Repository boundary / why this PR has no runtime patch

The APK above was built from `DarkRoyalty/Ogonek3333333`, branch `ui/yagodka-next-eight-screens`, whose reconstruction tree contains `reconstruction/yagodka-next/apktool/AndroidManifest.xml`.

This PR is in `DarkRoyalty/Ogonek22222222`, branch `fix/vk-id-return-callback`. Its current standalone source uses a different application/package layout and does not contain these `app.vkcat.next.auth.HostedVkId*` classes. Applying the manifest-only configuration to this PR's unrelated manifest would not activate the receiver in the target APK.

The correct runtime patch location is the target APK's producing source/reconstruction repository and branch, unless the user explicitly chooses to port the receiver implementation into the other codebase. This audit PR does not silently switch repositories or modify a different project.

## Preserved scope

No authentication/runtime code has been changed. The intended narrow configuration does not modify:
- VK authentication implementation, VK ID flow, OAuth logic, state validation, code exchange, session/token/cookie handling;
- QR scanner or QR authentication;
- password, recovery, “Forgot password?”, or Cancel UI;
- VK verification/checkpoint behavior;
- VK API methods.

No verification or checkpoint is disabled or bypassed.

## Verification status

- Exact target artifact downloaded from run `52019954586`: completed.
- APK SHA-256, package/version, signer, and workflow job status: inspected.
- Target manifest and callback Activity declarations: inspected.
- Existing Hosted VK ID receiver/browser/flow/request implementation: decompiled and inspected.
- Actual redirect derivation and state validation: confirmed statically.
- Root cause (disabled receiver + placeholder scheme): confirmed statically.
- Manifest-only fix: identified, **not yet applied**.
- New APK build/sign after fix: not run.
- Device/runtime return test: not run.
- QR/password/recovery/cancel regression test: not run.
