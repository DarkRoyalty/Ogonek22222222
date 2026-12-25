# Akane VK settings preservation register

Status: reference register for the YAGODKA host modification. This is a feature/settings inventory, not a port of Akane implementation.

## Preservation rule

Keep every currently catalogued Akane-inspired user-facing setting in the YAGODKA settings plan. Reimplement settings with YAGODKA-owned code, original YAGODKA assets and documented Android/VK interfaces. Do not copy Akane DEX, source, resources, icons, fonts, private endpoints, signing material or proprietary libraries.

Settings are divided by ownership:
- **YAGODKA-local** — stored locally by the modification and must never alter VK account/session data.
- **VK-host-owned** — leave the original VK setting and behavior intact; YAGODKA must not create a competing control.
- **Capability-gated** — show or enable only when a documented Android/VK interface and required permission are available.
- **Deferred** — retain in this register; do not simulate unsupported functionality.

## Settings and capability register

| Area | Preserve in settings | Ownership / handling |
|---|---|---|
| Appearance | Theme/color presets, chat backgrounds, typography, navigation surface, start page, section preferences, reduced/adjustable animation, launcher icon where supported | YAGODKA-local |
| Conversations | Local categories, aliases, local pinned/important markers, archive, message bubble appearance, read-position navigation where available | YAGODKA-local; never imply local markers sync to VK |
| Message details | Edit-history viewing and attachment actions only where the host exposes the data/action | Capability-gated; original VK owns messaging |
| Privacy | Notification preview modes, local app lock using Android BiometricPrompt/device credential, privacy screen preferences | YAGODKA-local; use Android security APIs |
| Storage | Cache inspection and safe cleanup; never delete user documents, drafts or VK authentication data | YAGODKA-local |
| Backup | Allow-listed settings export/import, schema validation, preview and selective restore | YAGODKA-local; exclude tokens, cookies, passwords and account/session secrets |
| Photos | Gallery/album navigation and YAGODKA-owned photo editing/export settings | Capability-gated; do not replace original VK photo flows |
| Stories | Local draft preferences and text-layer options; publishing only through an explicit supported host action | Local drafts first; publishing capability-gated |
| QR and search | QR scan preferences, safe link handling, scoped search/history preferences | Capability-gated; open only user-confirmed safe destinations |
| Accessibility | Text sizing, contrast, motion and adaptive-layout preferences | YAGODKA-local |
| Calls | Audio-device/UI preferences only when a documented call integration exists | Capability-gated; original VK call stack remains untouched |
| Music and VK Video | Preserve the original VK settings, player, queues and playback behavior | VK-host-owned; do not add a competing YAGODKA media stack |
| VK Clips | No YAGODKA entry point or replacement surface | Explicitly excluded |

## Existing YAGODKA settings that must remain

- Voice Studio: profile, bitrate, noise suppression, echo cancellation and automatic gain control.
- Voice Studio recording files and drafts remain local to the app/modification until the user explicitly exports or hands them to a supported host composer action.
- Existing original VK authentication, account, notification, message, music and video settings remain host-owned.

## Implementation order

1. Preserve and expose the existing Voice Studio settings without changing VK settings storage.
2. Build the YAGODKA appearance/settings shell and typed, versioned local settings schema.
3. Add privacy, storage and allow-listed backup settings.
4. Add local conversation organization settings.
5. Add capability-gated photo, story, QR and accessibility settings.
6. Keep call-related options hidden until a documented host interface is verified.

## Evidence and limits

This register is based on the previously recorded high-level static feature audit of the user-supplied Akane reference APK. It does not claim that every option is available to every Akane build/account, nor does it establish undocumented VK API support. The original Akane APK itself is not part of this current upload; any exact control labels/default values must be checked against that exact APK before claiming pixel- or behavior-level parity.
