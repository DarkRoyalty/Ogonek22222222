#!/usr/bin/env python3
"""Replace Apktool's DEX set with a D8-merged original-plus-YAGODKA DEX set."""
from pathlib import Path
import argparse
import re
import zipfile

DEX_RE = re.compile(r"classes(?:[0-9]+)?\.dex$")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", type=Path, required=True)
    parser.add_argument("--dex-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dex_files = sorted(args.dex_dir.glob("classes*.dex"),
                       key=lambda p: 1 if p.name == "classes.dex" else int(re.search(r"\d+", p.name).group()))
    if not dex_files or dex_files[0].name != "classes.dex":
        raise SystemExit("D8 output must contain classes.dex")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.apk, "r") as source, zipfile.ZipFile(args.output, "w") as target:
        for info in source.infolist():
            if DEX_RE.fullmatch(info.filename):
                continue
            if info.filename.startswith("META-INF/") and info.filename.upper().endswith((".RSA", ".DSA", ".EC", ".SF")):
                continue
            target.writestr(info, source.read(info.filename))
        for dex in dex_files:
            target.write(dex, dex.name, compress_type=zipfile.ZIP_STORED)
    with zipfile.ZipFile(args.output) as result:
        bad = result.testzip()
        if bad:
            raise SystemExit(f"ZIP integrity failed at {bad}")
        output_dex = sorted(n for n in result.namelist() if DEX_RE.fullmatch(n))
    print(f"DEX merge complete: {len(dex_files)} files -> {output_dex}")
    print(f"APK output: {args.output} ({args.output.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
