#!/usr/bin/env python3
"""Remove only the audited VK Clips item from a decoded VK menu XML resource.

This is a resource-only transformation. It does not patch DEX, routes, manifest,
authentication, network code, music, or VK Video. The original APK must first be
verified with verify-vk-host-apk.py and its JSON report supplied here.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

EXPECTED = {
    "package": "com.vkontakte.android",
    "version_name": "10.2",
    "version_code": "62837",
    "sha256": "8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495",
}
ANDROID_ID = "{http://schemas.android.com/apk/res/android}id"
CLIPS_ID = "@+id/menu_clips"
ALTERNATE_CLIPS_ID = "@id/menu_clips"


def verify_report(path: Path) -> dict:
    report = json.loads(path.read_text(encoding="utf-8"))
    mismatches = {
        key: (value, report.get(key))
        for key, value in EXPECTED.items()
        if str(report.get(key, "")).lower() != str(value).lower()
    }
    if mismatches:
        details = ", ".join(
            f"{key}: expected {expected}, got {actual}"
            for key, (expected, actual) in mismatches.items()
        )
        raise ValueError(f"Host report does not match audited VK 10.2 APK: {details}")
    return report


def remove_clips_item(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"Menu XML not found: {source}")
    tree = ET.parse(source)
    root = tree.getroot()
    matches = [
        item for item in list(root)
        if item.tag == "item" and item.attrib.get(ANDROID_ID) in {
            CLIPS_ID, ALTERNATE_CLIPS_ID
        }
    ]
    if len(matches) != 1:
        raise ValueError(
            "Expected exactly one direct menu item with android:id "
            f"@+id/menu_clips or @id/menu_clips; found {len(matches)}"
        )
    root.remove(matches[0])
    destination.parent.mkdir(parents=True, exist_ok=True)
    tree.write(destination, encoding="utf-8", xml_declaration=True)

    check = ET.parse(destination).getroot()
    remaining = [
        item for item in list(check)
        if item.tag == "item" and item.attrib.get(ANDROID_ID) in {
            CLIPS_ID, ALTERNATE_CLIPS_ID
        }
    ]
    if remaining:
        destination.unlink(missing_ok=True)
        raise ValueError("Post-write validation failed: Clips item remains")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-report", required=True, type=Path)
    parser.add_argument("--menu-xml", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    verify_report(args.host_report)
    remove_clips_item(args.menu_xml, args.output)
    print(f"Removed only menu_clips from decoded resource: {args.output}")
    print("No DEX, manifest, authentication, network, music, or video files changed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, ET.ParseError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2)
