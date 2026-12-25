#!/usr/bin/env python3
"""Create a local, non-invasive inventory of an original VK APK.

This tool reads only the APK container, binary Android manifest and DEX headers.
It does not decompile code, extract resources, patch, re-sign or upload the APK.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import zipfile


def u16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def read_length8(data: bytes, offset: int) -> tuple[int, int]:
    first = data[offset]
    if first & 0x80:
        return ((first & 0x7F) << 8) | data[offset + 1], 2
    return first, 1


def read_length16(data: bytes, offset: int) -> tuple[int, int]:
    first = u16(data, offset)
    if first & 0x8000:
        return ((first & 0x7FFF) << 16) | u16(data, offset + 2), 4
    return first, 2


def parse_string_pool(blob: bytes) -> list[str]:
    cursor = 8
    while cursor + 8 <= len(blob):
        chunk_type = u16(blob, cursor)
        header_size = u16(blob, cursor + 2)
        chunk_size = u32(blob, cursor + 4)
        if chunk_size < 8 or cursor + chunk_size > len(blob):
            raise ValueError("Malformed Android binary XML chunk.")
        if chunk_type == 0x0001:
            string_count = u32(blob, cursor + 8)
            flags = u32(blob, cursor + 16)
            strings_start = u32(blob, cursor + 20)
            offsets = [
                u32(blob, cursor + header_size + index * 4)
                for index in range(string_count)
            ]
            utf8 = bool(flags & 0x100)
            result: list[str] = []
            for relative_offset in offsets:
                position = cursor + strings_start + relative_offset
                if utf8:
                    _, consumed = read_length8(blob, position)
                    position += consumed
                    byte_length, consumed = read_length8(blob, position)
                    position += consumed
                    value = blob[position : position + byte_length].decode("utf-8", "replace")
                else:
                    char_length, consumed = read_length16(blob, position)
                    position += consumed
                    value = blob[position : position + char_length * 2].decode("utf-16le", "replace")
                result.append(value)
            return result
        cursor += chunk_size
    raise ValueError("Android binary XML has no string pool.")


def string_at(strings: list[str], index: int) -> str | None:
    return strings[index] if index != 0xFFFFFFFF and 0 <= index < len(strings) else None


def parse_typed_value(strings: list[str], raw_index: int, value_type: int, value_data: int):
    raw = string_at(strings, raw_index)
    if raw is not None:
        return raw
    if value_type == 0x03:
        return string_at(strings, value_data)
    if value_type == 0x12:
        return bool(value_data)
    if value_type in (0x10, 0x11):
        return value_data
    if value_type == 0x01:
        return f"@0x{value_data:08x}"
    return None


def parse_manifest(blob: bytes) -> dict:
    strings = parse_string_pool(blob)
    cursor = 8
    elements: list[tuple[str, dict]] = []
    filters: list[dict] = []
    component_stack: list[str | None] = []
    current_component: str | None = None

    while cursor + 8 <= len(blob):
        chunk_type = u16(blob, cursor)
        header_size = u16(blob, cursor + 2)
        chunk_size = u32(blob, cursor + 4)
        if chunk_size < 8 or cursor + chunk_size > len(blob):
            raise ValueError("Malformed Android binary XML chunk.")

        if chunk_type == 0x0102:  # RES_XML_START_ELEMENT_TYPE
            extension = cursor + 16
            name_index = u32(blob, extension + 4)
            tag = string_at(strings, name_index) or "<unknown>"
            attribute_start = u16(blob, extension + 8)
            attribute_size = u16(blob, extension + 10)
            attribute_count = u16(blob, extension + 12)
            attributes: dict = {}
            attribute_cursor = extension + attribute_start

            for _ in range(attribute_count):
                name_index = u32(blob, attribute_cursor + 4)
                raw_index = u32(blob, attribute_cursor + 8)
                value_type = blob[attribute_cursor + 15]
                value_data = u32(blob, attribute_cursor + 16)
                key = string_at(strings, name_index) or f"attribute_{name_index}"
                attributes[key] = parse_typed_value(strings, raw_index, value_type, value_data)
                attribute_cursor += attribute_size

            elements.append((tag, attributes))
            if tag in {"activity", "activity-alias", "service", "receiver", "provider"}:
                current_component = attributes.get("name")
            if tag == "intent-filter":
                filters.append({
                    "component": current_component,
                    "actions": [],
                    "categories": [],
                    "data": [],
                })
            elif tag == "action" and filters:
                filters[-1]["actions"].append(attributes.get("name"))
            elif tag == "category" and filters:
                filters[-1]["categories"].append(attributes.get("name"))
            elif tag == "data" and filters:
                filters[-1]["data"].append(attributes)
            component_stack.append(current_component)

        elif chunk_type == 0x0103:  # RES_XML_END_ELEMENT_TYPE
            extension = cursor + 16
            name_index = u32(blob, extension + 4)
            tag = string_at(strings, name_index) or ""
            if component_stack:
                component_stack.pop()
            if tag in {"activity", "activity-alias", "service", "receiver", "provider"}:
                current_component = component_stack[-1] if component_stack else None

        cursor += chunk_size

    first = next((attrs for tag, attrs in elements if tag == "manifest"), {})
    sdk = next((attrs for tag, attrs in elements if tag == "uses-sdk"), {})
    application = next((attrs for tag, attrs in elements if tag == "application"), {})
    component_tags = {"activity", "activity-alias", "service", "receiver", "provider"}
    components = [
        {"type": tag, **attrs}
        for tag, attrs in elements
        if tag in component_tags
    ]
    permissions = sorted({
        str(attrs.get("name"))
        for tag, attrs in elements
        if tag.startswith("uses-permission") and attrs.get("name")
    })
    launchers = [
        item for item in filters
        if "android.intent.action.MAIN" in item["actions"]
        and "android.intent.category.LAUNCHER" in item["categories"]
    ]
    return {
        "package": first.get("package"),
        "version_name": first.get("versionName"),
        "version_code": first.get("versionCode"),
        "compile_sdk": first.get("compileSdkVersion"),
        "min_sdk": sdk.get("minSdkVersion"),
        "target_sdk": sdk.get("targetSdkVersion"),
        "application_class": application.get("name"),
        "application_label_resource": application.get("label"),
        "activity_count": sum(1 for item in components if item["type"] == "activity"),
        "service_count": sum(1 for item in components if item["type"] == "service"),
        "receiver_count": sum(1 for item in components if item["type"] == "receiver"),
        "provider_count": sum(1 for item in components if item["type"] == "provider"),
        "launcher_intent_filters": launchers,
        "components": components,
        "permissions": permissions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    apk = args.apk.expanduser().resolve()
    if not apk.is_file():
        parser.error(f"APK does not exist: {apk}")

    digest = hashlib.sha256()
    with apk.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)

    with zipfile.ZipFile(apk) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise SystemExit(f"ZIP integrity failure at {bad_member}")
        names = archive.namelist()
        manifest = parse_manifest(archive.read("AndroidManifest.xml"))
        dex_files = []
        for name in sorted(
            (item for item in names if re.fullmatch(r"classes(?:[0-9]+)?\.dex", item)),
            key=lambda item: int(re.search(r"[0-9]+", item).group()) if re.search(r"[0-9]+", item) else 1,
        ):
            header = archive.read(name)[:112]
            if len(header) < 112 or header[:4] != b"dex\n":
                raise SystemExit(f"Invalid DEX header: {name}")
            dex_files.append({
                "name": name,
                "class_defs": u32(header, 96),
                "method_ids": u32(header, 88),
                "size_bytes": archive.getinfo(name).file_size,
            })
        native_abis = sorted({
            item.split("/")[1]
            for item in names
            if item.startswith("lib/") and len(item.split("/")) > 2
        })

    report = {
        "apk_file": apk.name,
        "sha256": digest.hexdigest(),
        "zip_integrity": "ok",
        **manifest,
        "dex_count": len(dex_files),
        "dex_class_defs_total": sum(item["class_defs"] for item in dex_files),
        "dex_inventory": dex_files,
        "native_abis": native_abis,
        "note": "Signer certificate verification is performed separately by verify-vk-host-apk.py using Android SDK apksigner.",
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
