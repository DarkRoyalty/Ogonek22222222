#!/usr/bin/env python3
"""Append the standalone YAGODKA bridge DEX without rewriting VK's original DEX files."""
from pathlib import Path
import argparse
import re
import zipfile

DEX_RE = re.compile(r"classes(?:[0-9]+)?\.dex$")

def dex_index(name: str) -> int:
    if name == "classes.dex":
        return 1
    match = re.fullmatch(r"classes([0-9]+)\.dex", name)
    return int(match.group(1)) if match else 0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", type=Path, required=True)
    parser.add_argument("--bridge-dex-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    bridge = sorted(args.bridge_dex_dir.glob("classes*.dex"))
    if len(bridge) != 1 or bridge[0].name != "classes.dex":
        raise SystemExit(f"Expected one bridge classes.dex, got {[p.name for p in bridge]}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.apk, "r") as source:
        original_dex = [n for n in source.namelist() if DEX_RE.fullmatch(n)]
        if "classes.dex" not in original_dex:
            raise SystemExit("Host APK has no primary classes.dex")
        next_index = max(map(dex_index, original_dex)) + 1
        bridge_name = f"classes{next_index}.dex"
        if bridge_name in source.namelist():
            raise SystemExit(f"Refusing to overwrite existing {bridge_name}")
        with zipfile.ZipFile(args.output, "w") as target:
            for info in source.infolist():
                if info.filename.startswith("META-INF/") and info.filename.upper().endswith((".RSA", ".DSA", ".EC", ".SF")):
                    continue
                target.writestr(info, source.read(info.filename))
            target.write(bridge[0], bridge_name, compress_type=zipfile.ZIP_STORED)

    with zipfile.ZipFile(args.output) as result:
        bad = result.testzip()
        if bad:
            raise SystemExit(f"ZIP integrity failed at {bad}")
        names = [n for n in result.namelist() if DEX_RE.fullmatch(n)]
        if bridge_name not in names or len(names) != len(original_dex) + 1:
            raise SystemExit(f"DEX append verification failed: {names}")
        bridge_bytes = result.read(bridge_name)
        required = (
            b"dev/yagodka/ui/YagodkaSettingsActivity",
            b"dev/yagodka/ui/YagodkaThemeActivity",
            b"com/vknofeelings/yagodka/voice/VoiceStudioActivity",
        )
        missing = [name.decode("ascii") for name in required if name not in bridge_bytes]
        if missing:
            raise SystemExit(f"YAGODKA host Activity descriptors missing from appended DEX: {missing}")
    print(f"Preserved {len(original_dex)} original DEX files; appended {bridge_name}")
    print(f"APK output: {args.output} ({args.output.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
