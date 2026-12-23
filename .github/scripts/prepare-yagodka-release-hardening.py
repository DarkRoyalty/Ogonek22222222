#!/usr/bin/env python3
"""Harden the generated Android release configuration and remove remote preview fixtures."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(path: str, old: str, new: str, label: str) -> None:
    target = root / path
    source = target.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor in {path}, found {count}")
    target.write_text(source.replace(old, new, 1), encoding="utf-8")


# Explicit release hardening without narrowing the dependency-provided ABI set.
gradle_path = "app/build.gradle.kts"
gradle = (root / gradle_path).read_text(encoding="utf-8")
release_anchor = '        named("release") {\n'
if gradle.count(release_anchor) != 1:
    raise RuntimeError("Expected exactly one Release build type.")
if "isDebuggable = false" not in gradle:
    gradle = gradle.replace(
        release_anchor,
        release_anchor + "            isDebuggable = false\n",
        1
    )
default_anchor = '        versionName = "1.0.0"\n'
if gradle.count(default_anchor) != 1:
    raise RuntimeError("Expected generated YAGODKA versionName in defaultConfig.")
# Keep all ABIs supplied by Android dependencies. In particular, do not
# remove armeabi-v7a or x86 from devices that still rely on 32-bit native code.
if "abiFilters" in gradle:
    raise RuntimeError("ABI filters are not allowed: preserve all dependency-provided Android ABIs.")
if 'applicationIdSuffix = ".debug"' not in gradle:
    raise RuntimeError("Debug applicationIdSuffix is missing.")
if 'applicationId = "com.vknofeelings.app"' not in gradle:
    raise RuntimeError("Canonical Release applicationId is missing.")
(root / gradle_path).write_text(gradle, encoding="utf-8")

# Disable platform backup and explicitly exclude every app-data domain on both
# legacy cloud backup and Android 12+ cloud/device-transfer paths.
manifest_path = root / "app/src/main/AndroidManifest.xml"
manifest = manifest_path.read_text(encoding="utf-8")
if 'android:allowBackup="true"' not in manifest:
    if 'android:allowBackup="false"' not in manifest:
        raise RuntimeError("Manifest allowBackup attribute is missing.")
else:
    manifest = manifest.replace('android:allowBackup="true"', 'android:allowBackup="false"', 1)
manifest = manifest.replace('        android:fullBackupOnly="true"\n', '')
if 'android:fullBackupContent="@xml/backup_rules"' not in manifest:
    manifest = manifest.replace(
        '        android:enableOnBackInvokedCallback="true"\n',
        '        android:enableOnBackInvokedCallback="true"\n'
        '        android:fullBackupContent="@xml/backup_rules"\n'
        '        android:dataExtractionRules="@xml/data_extraction_rules"\n',
        1
    )
manifest_path.write_text(manifest, encoding="utf-8")

xml_dir = root / "app/src/main/res/xml"
xml_dir.mkdir(parents=True, exist_ok=True)
(xml_dir / "backup_rules.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<full-backup-content>
    <exclude domain="root" path="." />
    <exclude domain="file" path="." />
    <exclude domain="database" path="." />
    <exclude domain="sharedpref" path="." />
    <exclude domain="external" path="." />
</full-backup-content>
''', encoding="utf-8")
(xml_dir / "data_extraction_rules.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<data-extraction-rules>
    <cloud-backup>
        <exclude domain="root" path="." />
        <exclude domain="file" path="." />
        <exclude domain="database" path="." />
        <exclude domain="sharedpref" path="." />
        <exclude domain="external" path="." />
    </cloud-backup>
    <device-transfer>
        <exclude domain="root" path="." />
        <exclude domain="file" path="." />
        <exclude domain="database" path="." />
        <exclude domain="sharedpref" path="." />
        <exclude domain="external" path="." />
    </device-transfer>
</data-extraction-rules>
''', encoding="utf-8")

# Picsum is used only by the Compose preview fixture. Replace it with a local
# drawable so previews never make external requests and production remains data-driven.
preview_path = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/Previews.kt"
preview = (root / preview_path).read_text(encoding="utf-8")
preview, removed = re.subn(r'"https://picsum\.photos/id/\d+/\d+/\d+"', '""', preview)
if removed != 10:
    raise RuntimeError(f"Expected 10 Picsum preview URLs, replaced {removed}.")
image_anchor = "                                model = preview.url,"
if preview.count(image_anchor) != 1:
    raise RuntimeError("Expected one DynamicPreviewGrid image model.")
preview = preview.replace(
    image_anchor,
    '                                model = preview.url.takeIf { it.isNotBlank() } ?: R.drawable.ic_yagodka_preview,',
    1
)
(root / preview_path).write_text(preview, encoding="utf-8")

placeholder = root / "core/ui/src/main/res/drawable/ic_yagodka_preview.xml"
placeholder.parent.mkdir(parents=True, exist_ok=True)
placeholder.write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="96dp"
    android:height="96dp"
    android:viewportWidth="96"
    android:viewportHeight="96">
    <path android:fillColor="#211625" android:pathData="M0,0h96v96h-96z" />
    <path android:fillColor="#38263F" android:pathData="M0,68L34,34L58,58L74,42L96,64V96H0Z" />
    <path android:fillColor="#754B80" android:alpha="0.8" android:pathData="M66,18 C70.97,18 75,22.03 75,27 C75,31.97 70.97,36 66,36 C61.03,36 57,31.97 57,27 C57,22.03 61.03,18 66,18 Z" />
</vector>
''', encoding="utf-8")

# Fail fast if any demo endpoint or unsafe backup setting survives.
if "picsum.photos" in preview:
    raise RuntimeError("Picsum URL remains in preview source.")
if 'android:allowBackup="false"' not in manifest:
    raise RuntimeError("Backup is not disabled.")
if 'android:dataExtractionRules="@xml/data_extraction_rules"' not in manifest:
    raise RuntimeError("Android 12+ extraction rules are not attached.")
if "isDebuggable = false" not in gradle:
    raise RuntimeError("Release debuggable flag is not explicitly disabled.")

network_gradle = (root / "core/network/build.gradle.kts").read_text(encoding="utf-8")
if "debugImplementation(libs.chucker)" not in network_gradle or "releaseImplementation(libs.chucker.noop)" not in network_gradle:
    raise RuntimeError("Chucker must be available only in Debug; Release must use the no-op artifact.")
if "implementation(libs.chucker)" in network_gradle:
    raise RuntimeError("A global Chucker dependency would leak into Release.")

# Chucker 4.3.1 exposes ChuckerCollector.showNotification. Disable the
# persistent request notification by default while retaining Debug capture.
network_module_path = root / "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
network_module = network_module_path.read_text(encoding="utf-8")
collector_default = "single { ChuckerCollector(get()) }"
collector_disabled = "single { ChuckerCollector(get(), showNotification = false) }"
if collector_default in network_module:
    network_module = network_module.replace(collector_default, collector_disabled, 1)
elif collector_disabled not in network_module:
    raise RuntimeError("Expected the single ChuckerCollector registration in NetworkModule.kt.")
if network_module.count(collector_disabled) != 1:
    raise RuntimeError("Chucker notification must be disabled on exactly one collector.")
network_module_path.write_text(network_module, encoding="utf-8")

print("Release hardening applied: Release is non-debuggable, backup is excluded, dependency ABIs are preserved, Chucker is Debug-only and its persistent notification is off by default.")
