# VK ID return callback audit

Status: **original VK host APK and three available YAGODKA preview APKs inspected; none confirms the previously reported HostedVkId callback contract. Runtime patch remains blocked because the exact target host/callback contract is not established.**

Audit base: `main` at `fb59d9ce215598d741cfa3a748638d845c2b7252`.
Working branch: `fix/vk-id-return-callback`.

## Original host APK inspected

Library artifact: `com.vkontakte.android_62837_rs.apk`
- Package: `com.vkontakte.android`
- Version: `10.2`, versionCode `62837`
- SHA-256: `8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495`
- APK ZIP integrity: readable; binary AndroidManifest.xml parsed locally.

## What the original host manifest actually declares

- Launcher: `com.vkontakte.android.MainActivity`, exported, `singleTask`.
- Internal auth activities include `com.vk.auth.main.AuthActivity` and `com.vk.auth.main.AuthActivity$OauthActivity`; neither declares the VK ID custom-scheme callback filter in the inspected manifest.
- The exported deep-link receiver is `com.vkontakte.android.LinkRedirActivity` (`singleTask`).
- Its filters include `ACTION_VIEW` + `DEFAULT` + `BROWSABLE` for `vklink://`, `vkontakte://...`, `vk://...`, and verified HTTP/HTTPS links for VK domains including `vk.ru`.
- The manifest does **not** declare a `vk2274003` scheme, `HostedVkIdReturnActivity`, or `HostedVkIdBrowserActivity`.

## YAGODKA APK artifacts available and inspected

Three APKs were present in the Library and were materialized and inspected:

| Artifact | Package / version | SHA-256 |
|---|---|---|
| `yagodka-preview-debug-2477.apk` | `com.vknofeelings.yagodka.preview`, `0.1.0-preview`, versionCode `1` | `94c6ae68113711cd8c54ae1751430a8ff76fa08ecfc398bd6c269116f8d49493` |
| `yagodka-preview-debug-2491.apk` | `com.vknofeelings.yagodka.preview`, `0.1.0-preview`, versionCode `1` | `5c0fd602597a9db61be3cf63177233085f01d9d427289c1ea1e4b798bb445a41` |
| `yagodka-preview-debug.apk` | `com.vknofeelings.yagodka.preview`, `0.1.0-preview`, versionCode `1` | `16c4722568952121babd548ca71623ea0e168254dbcf276e1d9931cbd14bd550` |

For all three:
- The manifest declares `com.vknofeelings.yagodka.preview.MainActivity` as the exported launcher.
- The other app activities declared are `dev.yagodka.ui.YagodkaSettingsActivity` and `com.vknofeelings.yagodka.voice.VoiceStudioActivity`; both are non-exported.
- No `vk2274003` scheme or callback `<data>` entry is declared.
- No `HostedVkIdReturnActivity` or `HostedVkIdBrowserActivity` is declared.
- Exact byte-string searches across the DEX files did not find `HostedVkIdReturnActivity`, `HostedVkIdBrowserActivity`, `vk2274003`, or `vk.ru/blank.html`.

These are preview APKs, not the previously described YAGODKA test/target APK containing `HostedVkId*`. They do not establish the target callback contract and must not be used as evidence to wire a callback.

## Important distinction about the previously observed URI

An earlier decompilation of a separate YAGODKA test APK reportedly showed:
- Client ID `2274003`;
- URI `vk2274003://vk.ru/blank.html`;
- classes named `HostedVkIdReturnActivity` and `HostedVkIdBrowserActivity`.

Those names and that custom scheme are **not present in the original VK 10.2 APK or in the three preview APKs inspected here**. They therefore cannot be treated as the original host's callback contract without confirming which exact target build produced that earlier decompilation. The original host DEX contains the string `://vk.ru/blank.html`, but a DEX string alone does not establish a registered redirect URI or receiving Activity.

## Current YAGODKA repository findings

1. `app/src/main/AndroidManifest.xml` declares only `.MainActivity` with `MAIN` + `LAUNCHER`; no VK ID callback intent filter.
2. `app/src/main/java/com/vknofeelings/app/MainActivity.kt` is `singleTop` and has no `onNewIntent()` callback dispatch.
3. `app/src/main/java/com/vknofeelings/app/VkWebLoginScreen.kt` opens `https://vk.com/login` in an embedded WebView and blocks non-VK/custom-scheme navigation.
4. `app/build.gradle.kts` declares no VK ID SDK dependency.
5. The architecture documentation keeps the existing host authentication and does not add a separate VK ID SDK/OAuth flow.

## Why no runtime patch is applied

The original host's `LinkRedirActivity` is an implementation inside the proprietary VK APK. This standalone YAGODKA source does not contain that Activity. Adding an intent filter to YAGODKA's `.MainActivity` would only deliver a URI; it would not reproduce VK's internal callback processing or validate/consume VK ID state. Creating a placeholder named `HostedVkIdReturnActivity` would be equally unsafe.

The three available YAGODKA preview APKs also do not contain the reported `HostedVkId*` components or `vk2274003` URI. They are not a substitute for the missing target artifact. A callback filter must not be invented or pointed at a component that does not exist.

Do not infer that the QR/checkpoint screen is an application defect. VK verification remains server-controlled and must complete normally.

## Preserved scope

No runtime code has been changed. This branch does not modify:
- VK authentication, VK ID, OAuth, QR/checkpoint handling, password or recovery UI;
- login/session/token/cookie handling;
- VK API methods;
- launcher activity, navigation, or WebView behavior.

## Required next input

Provide the exact YAGODKA target/test APK from which `HostedVkIdReturnActivity` / `HostedVkIdBrowserActivity` were decompiled, or the full manifest and complete implementations for those classes. Also confirm which app is the intended receiving host for the login handoff: the installed original VK app (`com.vkontakte.android`) or a YAGODKA-hosted login build. The three available preview APKs are not that target artifact.

## Verification status

- Original VK host APK intake, SHA-256, and manifest inspection: completed.
- Three available YAGODKA preview APKs intake, SHA-256, manifest, and DEX string inspection: completed.
- Original host callback component matching `vk2274003://vk.ru/blank.html`: **not found**.
- Matching callback component in the three available YAGODKA preview APKs: **not found**.
- Exact YAGODKA target callback URI: reported by earlier separate test-APK decompilation; target artifact re-verification pending.
- Runtime device test: **not run**.
- APK build/sign: **not run** — no runtime patch applied.
- QR/password/“Забыли пароль?”/“Отмена” regression test: **not run** — authentication code remains unchanged.
