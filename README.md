# YAGODKA NEXT

**Персональный Android-клиент VK**

- Application ID: `com.vknofeelings.app`
- Версия приложения: `1.0.0`
- Название и визуальная идентичность: YAGODKA NEXT

## О проекте

YAGODKA NEXT — самостоятельный пользовательский проект с собственным названием, оформлением и набором дополнительных функций. Приложение не является официальным клиентом VK и не аффилировано с VK.

В проекте используется исходный код Fast Messenger, лицензированный по GNU GPL v3.0. Его исходная лицензия сохраняется в подключённом submodule. Условия распространения производного кода применяются независимо от переименования приложения. Сторонние лицензии и правила атрибуции ведутся отдельно в [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). VKUI пока используется только как визуальный и поведенческий ориентир: React-код и Figma-ассеты VKUI не заявлены как включённые в приложение.

## Сборка

APK-сборка временно приостановлена на время интеграции интерфейса. Workflow запускается только вручную после отдельного подтверждения. До этого этапа изменения вносятся в `main`, проверяются статически, без запуска Gradle и упаковки APK.

## Важно

- Это не официальный клиент VK.
- Возможности зависят от доступности VK API и изменений на стороне VK.
- Не все функции могут быть проверены на реальном устройстве и аккаунте.
- При распространении производного приложения необходимо соблюдать применимые условия GPL v3.0, включая предоставление соответствующего исходного кода и текста лицензии.


## YAGODKA OTA updater

The application contains an optional signed OTA checker and staged-rollout client. It is disabled unless the following Gradle properties are supplied locally or through the protected build environment:

```properties
YAGODKA_OTA_BASE_URL=https://ota.example.com
YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64=<pinned-public-key-from-OTA-key-generation>
YAGODKA_OTA_CHANNEL=stable-akane
YAGODKA_OTA_VARIANT=akane
```

Generate the Ed25519 keypair using `backend/app/manifest_keys.py` in the YAGODKA OTA repository. Store only the private key in the OTA backend secret `OTA_MANIFEST_PRIVATE_KEY_B64`; pin the matching public key in `YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64` for the Android build. Do not commit either deployment configuration or private key. The manifest key ID is currently pinned as `primary`.

The updater verifies the Ed25519 signature over the exact signed payload bytes, checks channel, package ID, variant and increasing versionCode, applies a stable SHA-256 device cohort using the installation UUID + channel + signed salt, downloads only from the configured HTTPS host, verifies APK size, SHA-256 and signing-certificate fingerprint, and then opens Android's system package installer. It never performs a silent install. Internal/test rollout is debug-build-only. Release builds receive no update until a rollout is explicitly started and advanced to a percentage stage.

A random installation UUID is stored locally and sent only with rollout telemetry. The OTA backend HMAC-hashes it before persistence. A successful installation is reported on the next app launch after the installed versionCode reaches the pending target. Set the OTA telemetry HMAC key on the backend to enable reporting.
