#!/usr/bin/env python3
"""Apply the personal Yagodka identity to the pinned GPL-3.0 Fast Messenger source."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
app_gradle = root / "app/build.gradle.kts"
source = app_gradle.read_text(encoding="utf-8")

def replace_gradle_block(text: str, marker: str, replacement: str) -> str:
    start = text.index(marker)
    brace = text.index("{", start)
    depth = 0
    for index in range(brace, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[:start] + replacement + text[index + 1:]
    raise RuntimeError(f"Unclosed Gradle block: {marker}")

source = replace_gradle_block(source, "    signingConfigs {", "")
source = replace_gradle_block(
    source,
    "    buildTypes {",
    '''    buildTypes {
        // Use the standard per-run Android debug key. Never reuse the upstream
        // project's private signing key for this personal derivative.
        named("debug") {
            // Keep the stable Yagodka application ID.
        }
    }'''
)
source = source.replace('applicationId = "dev.meloda.fastvk"', 'applicationId = "com.vknofeelings.app"')
source = source.replace("versionCode = 11", "versionCode = 10")
source = source.replace('versionName = "0.2.3"', 'versionName = "1.0.0"')
app_gradle.write_text(source, encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
manifest_text = manifest_text.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/ic_yagodka"')
manifest.write_text(manifest_text, encoding="utf-8")

strings = root / "core/ui/src/main/res/values/strings.xml"
strings_text = strings.read_text(encoding="utf-8")
strings_text = strings_text.replace(
    '<string name="app_name" translatable="false">Fast</string>',
    '<string name="app_name" translatable="false">Ягодка</string>'
)
strings.write_text(strings_text, encoding="utf-8")

debug_strings = root / "app/src/debug/res/values/strings.xml"
if debug_strings.exists():
    debug_text = debug_strings.read_text(encoding="utf-8")
    debug_text = debug_text.replace(
        '<string name="app_name" translatable="false">Fast Debug</string>',
        '<string name="app_name" translatable="false">Ягодка</string>'
    )
    debug_strings.write_text(debug_text, encoding="utf-8")

icon = root / "app/src/main/res/drawable/ic_yagodka.xml"
icon.parent.mkdir(parents=True, exist_ok=True)
icon.write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#171923" android:pathData="M0,0h108v108h-108z" />
    <path android:fillColor="#67C587" android:pathData="M53,34 C42,18 31,23 30,31 C39,31 45,35 51,42 Z" />
    <path android:fillColor="#55AE78" android:pathData="M55,34 C64,17 78,22 79,31 C69,30 63,36 56,43 Z" />
    <path android:fillColor="#EA5578"
        android:pathData="M54,35 C39,35 28,46 31,61 C34,77 47,89 54,94 C62,88 75,76 78,61 C81,46 69,35 54,35 Z" />
    <path android:fillColor="#FFE8B5" android:pathData="M43,49a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M60,47a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M51,60a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M67,61a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M41,65a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M57,76a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M48,80a2,2 0,1 0,4 0a2,2 0,1 0,-4 0" />
</vector>
''', encoding="utf-8")

# The upstream repository currently declares preview API 37. The hosted runner
# does not publish that platform yet, so use the latest available stable API 36.
version_catalog = root / "gradle/libs.versions.toml"
if version_catalog.exists():
    catalog_text = version_catalog.read_text(encoding="utf-8")
    catalog_text = catalog_text.replace('compileSdk = "37"', 'compileSdk = "36"')
    catalog_text = catalog_text.replace('targetSdk = "37"', 'targetSdk = "36"')
    version_catalog.write_text(catalog_text, encoding="utf-8")
