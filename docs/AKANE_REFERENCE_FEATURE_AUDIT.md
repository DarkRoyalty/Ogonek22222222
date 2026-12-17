# Akane APK reference audit — YAGODKA NEXT

## Purpose and legal boundary

The user supplied an installed Akane APK as a product reference. This document records high-level capabilities and interaction patterns observed from package metadata, resource inventory and symbol names. It is an independent feature inventory, not a source-code port.

Allowed work:
- independently design equivalent user-facing capabilities;
- implement new code against documented Android and VK APIs;
- use original YAGODKA NEXT layouts, icons, illustrations, typography and assets;
- use third-party libraries only under their applicable licenses and notices.

Do not copy/decompile/reuse proprietary implementation code, obfuscated classes, app-specific assets, bundled fonts, icons, animations, backgrounds, brand identifiers, private endpoints, undocumented protocols, signing material or protected media. The presence of a library in the APK does not grant a license to redistribute it. Use documented VK API and public Android APIs; do not bypass VK access controls, paywalls, privacy settings or account restrictions.

## Inventory inferred from the supplied APK

This inventory is based on package structure, native-library names, bundled asset categories and exposed symbol names. It is not proof that every feature is enabled for every user or account.

### 1. Conversation and messaging enhancements
- Dialog grouping and conversation categories.
- Local pinned messages and important-message markers.
- Message edit-history viewing where VK exposes the relevant data.
- Read-until / unread-position navigation.
- Rich attachment actions and media download management where allowed.
- Message bubble appearance and local decoration options.
- Hidden/protected conversation UX only when implemented transparently and securely; never disguise access or evade platform restrictions.

### 2. Audio and music
- Persistent playback service and notification controls.
- Queue management: play now, next, append, reorder, remove, restore.
- Playlist browsing and management.
- Playback bookmarks and resume position.
- Playback speed, equalizer and audio effects.
- Local audio folders and local media library.
- Download queue controls (pause/resume/cancel) for content the user is authorized to save.
- Artist/track details and compact/expanded player surfaces.

### 3. Video and live media
- Full-screen video playback and playback controls.
- Clip browsing and creation workflow.
- Live-stream viewing and related UI when supported by VK.
- Video quality and download management where permitted.
- Video attachment and preview surfaces.

### 4. Photos, camera and creative tools
- Photo gallery and album navigation.
- Camera capture entry points.
- Original photo editor with crop, rotate, adjustments and filters.
- Clip/story editor with drafts and preview.
- Sticker/text/overlay editing using original assets.
- Image processing using licensed, maintained libraries.

### 5. Stories and feed
- Stories tray and viewer.
- Story creation/editing workflow and drafts.
- Reactions, replies and share-to-story entry points where API allows.
- Feed navigation, post attachments and context actions.

### 6. Personalization
- Theme and color presets.
- Chat backgrounds (use original artwork or user-provided images).
- Typography controls (use licensed fonts or Android/system fonts).
- Launcher icon choices using original YAGODKA artwork.
- Navigation surface and start-page preferences.
- Per-section settings and searchable settings.

### 7. Privacy, security and data portability
- Local app lock using Android BiometricPrompt / device credential and Android Keystore.
- Notification preview modes.
- Hidden/private local content only with clear user controls and robust protection.
- Typed settings backup, validation, preview and selective restore.
- Cache inspection and safe cleanup that excludes user documents, drafts and authentication data.
- Download and local storage management.

### 8. QR, search and utilities
- QR generation/scanning using documented Android APIs or a licensed library.
- Search history and scoped search.
- Local media bookmarks and saved items.
- Accessibility, large text and responsive layouts.

### 9. Calls and communications
- Call UI and audio-device selection only through documented Android/VK call interfaces.
- WebRTC integration only if the project has a legitimate, documented signaling/API path and compatible license.
- Do not extract native call libraries or private signaling behavior from the reference APK.

## Implementation priority for YAGODKA NEXT

### Wave A — finish the interface foundation
1. Dedicated Media Hub integrated with existing navigation.
2. Conversation organizer: categories, local aliases, archive and local pinned markers.
3. Settings information architecture: search, sections, theme, typography, animations, start page.
4. Privacy Center: notification preview, biometric lock integration, safe cache management.
5. Backup Center: export/import, schema validation, preview and selective restore.

### Wave B — media experience
6. Persistent player shell and notification controls.
7. Queue, playlists, bookmarks, speed and equalizer.
8. Local media folders and download manager.
9. Photo/video library, viewers and album navigation.
10. Original photo/clip/story editing tools.

### Wave C — communication and polish
11. Message edit history / read position / local important markers where supported.
12. Story viewer and creation flows.
13. QR and search improvements.
14. Call UI only after a supported API path is verified.
15. Accessibility, adaptive tablet layouts, empty/error/loading states and regression tests.

## Definition of done

For each capability:
- a visible entry point exists in the approved YAGODKA NEXT design;
- the action is implemented, not a decorative button;
- API and permission limitations are handled with an honest state;
- data ownership is explicit: local-only versus synchronized with VK;
- loading, empty, error, cancellation and retry states are present;
- tests cover data transformations and critical state transitions;
- no reference APK source, assets, branding or private implementation details are copied.

A feature must be marked “not supported” rather than simulated if VK or Android does not provide a permitted API.


## Статус переноса допустимых идей в YAGODKA NEXT

Уже добавлены оригинальные реализации на собственных компонентах и официальных API/библиотеках:
- локальный органайзер бесед (метки, категории, псевдонимы, локальный архив);
- локальное избранное и пользовательские коллекции;
- локальная генерация QR-кодов;
- музыкальная очередь с in-app playback для прямых ссылок, доступных пользователю;
- резервное копирование локальных метаданных, избранного и музыкальной очереди.

Это не перенос кода/ресурсов Akane. QR-сканер, фоновая MediaSession, полный музыкальный каталог VK, редактор фото/видео, полноценный сторис-композер, системная биометрическая блокировка и advanced video pipeline остаются отдельными задачами. Они будут реализовываться только через документированные Android/VK API, оригинальные ресурсы и лицензированные зависимости.
- локальный редактор фото с поворотом, квадратной обрезкой, оригинальными цветовыми фильтрами и безопасным экспортом копии через SAF.
- локальная блокировка приложения через системную биометрию/защиту устройства с повторной проверкой после ухода приложения в фон.
- системная локальная блокировка приложения с повторной аутентификацией и режимы скрытия содержимого локальных уведомлений.
- связка локального органайзера с реальным списком VK-диалогов: метки/псевдонимы, поиск и локальный архив без изменения состояния на сервере.
- локальное чтение QR-кодов из изображений с безопасным открытием только HTTP(S)-адресов.
- полноценная allow-listed резервная копия пользовательских настроек интерфейса и приватности с локальными метаданными, избранным и музыкальной очередью; секреты авторизации исключены.
- локальные черновики историй с оригинальным текстовым слоем и сохранением в приватную память приложения.
- предварительный просмотр и выборочное восстановление резервных копий по независимым разделам.
- расширенные режимы локального музыкального плеера: shuffle, repeat-one и скорость воспроизведения.
- отдельная вкладка Voice Studio в медиатеке с реальной записью AudioRecord/Opus, локальным предпрослушиванием и SAF-экспортом OGG; это собственная реализация на основе подключённого разрешённого модуля.
