# YAGODKA settings adapter matrix — VK 10.2 (62837)

This is an independent implementation plan and status record based on the Akane feature audit. It describes user-visible behavior and adapter boundaries only; no Akane source, assets, identifiers, private endpoints or implementation code are reused.

## Reference structure → YAGODKA adapter

| Akane reference area / setting | Intended behavior | YAGODKA adapter and data owner | Current status / remaining work |
|---|---|---|---|
| Appearance: palettes | Select YAGODKA palette | Yagodka Theme Engine; local preferences | Partial: Neon palette exists; palette selection is not yet implemented |
| Appearance: fonts | Text size/typeface | Android system font scale + Yagodka Theme Engine | Pending |
| Appearance: backgrounds/glow | Background and glow presets | Yagodka UI + YagodkaLocalSettingsStore | Partial: glow toggle applies to YAGODKA settings screens only |
| Appearance: dynamic apply | Apply without restart | Compose state / YAGODKA Theme Engine | Partial; no styling of native VK screens |
| Messages: folders/grouping | Local dialog organization | Local Messages Core; local metadata only | Not connected to this VK host build |
| Messages: edit history | Show history when exposed by VK | Original VK UI/data; no new API methods | VK-owned; no YAGODKA override |
| Messages: hidden/archive | Local hide/archive controls | Local Messages Core; never server deletion | Not connected |
| Messages: scheduling/drafts | Scheduled send via VK; local drafts via YAGODKA | Original VK host + Local Messages Core | Not connected; do not simulate scheduled server send |
| Messages: WebView fallback | Optional official vk.com/im page where native route is unavailable | Android WebView; no cookie extraction or credential bridge | Cataloged only; not connected |
| Navigation: bottom bar/menu/routes/gestures | Configure YAGODKA navigation | Yagodka Navigation Adapter | Cataloged; host navigation adapter not connected |
| Feed: filters/cards/pagination | Adjust feed presentation | Original VK feed; narrow host adapter only if verified | VK remains authoritative; no feed replacement |
| Privacy: app lock | Device credential/biometrics | Android BiometricPrompt + Keystore | Not wired into this APK mod |
| Privacy: notification previews | Hide sensitive notification content | Android notification policy / VK host | Not wired; VK notification behavior remains unchanged |
| Network: retry/cache/diagnostics | Connection resilience | Original VK Network Core; YAGODKA diagnostics only | VK network is preserved; no interception or alternate client |
| Backups: export/preview/selective restore | Backup YAGODKA-owned settings and local metadata | Allow-listed Backup Core | Not wired into this host payload; auth material excluded |
| Updates: check/signature | Verify YAGODKA package/update | Android package-signature APIs + signed update channel | Not wired; no updater endpoint is assumed |
| Voice Studio: profiles/bitrate | Original/Clean/Studio, 48–128 kbit/s | VoiceStudioPreferences → VoiceConfigStore → VoiceRecorder / Opus | Active; settings tab added |
| Voice Studio: noise/echo/AGC | Optional capture effects | Android NoiseSuppressor, AcousticEchoCanceler, AutomaticGainControl | Active when device exposes the effect; otherwise capture continues without it |
| Voice Studio: library/editing | Local OGG/Opus and M4A library, preview and trim | Voice Studio private storage + SAF + MediaCodec/MediaMuxer | Existing local feature; device codec support applies |
| Voice Studio: send to chat | Attach recording to composer | Verified YagodkaVkHostPort / original VK composer | Not verified; export remains fallback |
| Storage: cache | Safe cache inspection/cleanup | Original VK storage owner; YAGODKA-owned files separately | No VK cache deletion adapter connected |
| Accessibility: motion/contrast/text | Reduce motion, improve readability | Yagodka UI + Android system settings | Reduced motion preference exists; broader controls pending |
| Calls | Preserve native VK call experience | Original VK host only; no new call API or private signaling | YAGODKA call adapter explicitly excluded |

## Native VK SettingsListFragment

The host patch remains pinned to com.vkontakte.android 10.2 / versionCode 62837 and appends YAGODKA rows before the existing BaseRecyclerFragment.sr(List, boolean) call in SettingsListFragment.mr(II)V.

The intended native rows are:
1. Настройки YAGODKA
2. Voice Studio
3. Тема оформления
4. Внешний вид
5. Сообщения
6. Навигация
7. Лента
8. Приватность
9. Сеть
10. Резервные копии
11. Обновления
12. Хранилище
13. Специальные возможности

All rows use the existing VK row model, view type 1, native holder and click dispatcher. Category rows pass a category ID to the YAGODKA Settings Activity. The original VK rows and native Settings navigation remain intact.

## Security and scope exclusions

- No Akane code, assets, DEX, native libraries, identifiers or signing material.
- No password grant, embedded secrets, AkaneClientIdentity, cookie extraction, token bridging or auth/session bypass.
- No VK 15 bypass and no new VK API methods.
- No Akane music/video implementation or replacement of original VK music/video.
- No VK API calls for calls/telephony; unsupported call extensions remain excluded.
- Original VK account, network, feed, messaging, push and notification behavior remain host-owned.
- The derivative is signed with the YAGODKA key, not VK's key; it cannot update the official VK installation in place.

## Acceptance status

This branch now has the reference-shaped category catalog, category detail pages with explicit adapter/status labels, deep-link routing, expanded native row patcher and a Voice Studio settings tab. This is not yet equivalent in feature completeness: every NOT_CONNECTED entry above remains work to do. Final acceptance requires the current CI run, signed APK artifact verification and device-side navigation checks. Emulator runtime status must be reported independently from static build success.
