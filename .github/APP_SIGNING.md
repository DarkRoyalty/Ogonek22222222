# YAGODKA application signing

Debug and Release use the same application signing certificate. Preserve the established package identities: Debug is `com.vknofeelings.app.debug` (keep `.debug` so new Debug APKs update the previously distributed Debug app), while Release is `com.vknofeelings.app`. Android treats these as separate installation tracks; a Debug APK updates an existing Debug install, and a Release APK updates an existing Release install. Do not switch tracks if you need an in-place update. Increase `versionCode` for every distributed update. The private keystore and all passwords stay outside Git.

## GitHub Actions

Configure these repository Actions secrets:

- `ANDROID_KEYSTORE_BASE64`: Base64-encoded PKCS#12/JKS keystore file.
- `ANDROID_KEYSTORE_PASSWORD`: keystore password.
- `ANDROID_KEY_ALIAS`: signing key alias.
- `ANDROID_KEY_PASSWORD`: private-key password.

The workflow decodes the keystore into the ignored path `vendor/fast-messenger/app/keystore/keystore.jks` for the duration of the job. It is not uploaded as an artifact. Debug always requires this key; Release uses it too when `build_release` is enabled.

## Local Windows build

Place the exact same keystore file whose Base64 contents are stored in the GitHub `ANDROID_KEYSTORE_BASE64` secret at `vendor/fast-messenger/app/keystore/keystore.jks` (this path is ignored by Git). Do not generate a second local key: different certificates prevent in-place updates. From PowerShell, set the three credential variables in the current shell without committing them:

```powershell
$env:ANDROID_KEYSTORE_PASSWORD = Read-Host "Keystore password"
$env:ANDROID_KEY_ALIAS = Read-Host "Key alias"
$env:ANDROID_KEY_PASSWORD = Read-Host "Key password"
Set-Location vendor/fast-messenger
.\gradlew.bat :app:assembleDebug
# Optional:
.\gradlew.bat :app:assembleRelease
```

If the keystore is stored elsewhere, set `ANDROID_KEYSTORE_PATH` to its absolute path. Do not put credentials in Gradle files, command-line arguments, logs, or repository files.

The CI verifies the Debug APK certificate against the configured keystore. When Release is built, it also compares the Debug and Release SHA-256 certificate fingerprints.
