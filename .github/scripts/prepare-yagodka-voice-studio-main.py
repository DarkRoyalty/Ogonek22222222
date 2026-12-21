#!/usr/bin/env python3
"""Install Voice Studio directly into the canonical VK client app module."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
repo_root = Path(__file__).resolve().parents[2]
source_root = repo_root / ".github/templates/voice-studio"
target_root = root / "app/src/main/kotlin/dev/meloda/yagodka/voice"
target_root.mkdir(parents=True, exist_ok=True)

sources = sorted(source_root.glob("*.kt"))
if len(sources) != 7:
    raise RuntimeError(f"Expected 7 Voice Studio Kotlin sources, found {len(sources)}")

for source in sources:
    target = target_root / source.name
    content = source.read_text(encoding="utf-8")
    if not content.startswith("package dev.meloda.yagodka.voice"):
        raise RuntimeError(f"Unexpected package declaration in {source.name}")
    target.write_text(content, encoding="utf-8")

gradle = root / "app/build.gradle.kts"
gradle_text = gradle.read_text(encoding="utf-8")
dependency = '    implementation("io.github.jaredmdobson:concentus:1.0.2")'
if dependency not in gradle_text:
    marker = "dependencies {"
    if gradle_text.count(marker) != 1:
        raise RuntimeError("Cannot locate app dependencies block")
    gradle_text = gradle_text.replace(marker, marker + "\\n" + dependency, 1)
    gradle.write_text(gradle_text, encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
permission = '<uses-permission android:name="android.permission.RECORD_AUDIO" />'
if permission not in manifest_text:
    marker = "<manifest "
    index = manifest_text.find(">", manifest_text.find(marker))
    if index < 0:
        raise RuntimeError("Cannot locate manifest root element")
    manifest_text = manifest_text[:index + 1] + "\\n    " + permission + manifest_text[index + 1:]
    manifest.write_text(manifest_text, encoding="utf-8")

print("Voice Studio installed inside :app; no standalone Gradle module is used.")
