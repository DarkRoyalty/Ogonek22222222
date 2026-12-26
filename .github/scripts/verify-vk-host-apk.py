#!/usr/bin/env python3
"""Verify a private, locally supplied VK 10.2 / 62837 APK intake.

The APK is never uploaded, copied into the repository, or included in artifacts.
This tool performs identity, ZIP, DEX-header, manifest and signer checks only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import zipfile

BASELINE_PACKAGE = "com.vkontakte.android"
BASELINE_VERSION_NAME = "10.2"
BASELINE_VERSION_CODE = "62837"
BASELINE_SIZE = 210_591_690
BASELINE_SHA256 = "8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495"
BASELINE_SIGNER_SHA256 = "057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32"


def find_sdk_tool(name: str) -> str | None:
    found = shutil.which(name) or shutil.which(name + ".bat")
    if found:
        return found
    sdk = os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME")
    if not sdk:
        return None
    root = Path(sdk)
    candidates = [root / "cmdline-tools" / "latest" / "bin" / name,
                  root / "cmdline-tools" / "latest" / "bin" / (name + ".bat")]
    build_tools = root / "build-tools"
    if build_tools.is_dir():
        for version in sorted((p for p in build_tools.iterdir() if p.is_dir()), reverse=True):
            candidates.extend((version / name, version / (name + ".bat")))
    return next((str(p) for p in candidates if p.is_file()), None)


def run_tool(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(command)}\n"
                           f"{result.stdout}\n{result.stderr}")
    return (result.stdout or "") + (result.stderr or "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", default=os.environ.get("YAGODKA_VK_HOST_APK"))
    parser.add_argument("--expected-package", default=BASELINE_PACKAGE)
    parser.add_argument("--expected-version-name", default=BASELINE_VERSION_NAME)
    parser.add_argument("--expected-version-code", default=BASELINE_VERSION_CODE)
    parser.add_argument("--expected-size", type=int, default=BASELINE_SIZE)
    parser.add_argument("--expected-sha256", default=BASELINE_SHA256)
    parser.add_argument("--expected-signer-sha256", default=BASELINE_SIGNER_SHA256)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if not args.apk:
        parser.error("provide --apk or set YAGODKA_VK_HOST_APK to the private local APK path")

    apk = Path(args.apk).expanduser().resolve()
    if not apk.is_file():
        raise SystemExit(f"APK input does not exist: {apk}")
    size = apk.stat().st_size
    if args.expected_size is not None and size != args.expected_size:
        raise SystemExit(f"APK size mismatch: expected {args.expected_size}, got {size}")

    digest = hashlib.sha256()
    with apk.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    sha256 = digest.hexdigest()
    if args.expected_sha256 and sha256.lower() != args.expected_sha256.lower():
        raise SystemExit(f"APK SHA-256 mismatch: expected {args.expected_sha256}, got {sha256}")

    dex_inventory = []
    with zipfile.ZipFile(apk) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise SystemExit(f"APK ZIP integrity failed at {bad_member}")
        names = set(archive.namelist())
        required = {"AndroidManifest.xml", "resources.arsc"}
        missing = sorted(required - names)
        dex_names = sorted((n for n in names if re.fullmatch(r"classes(?:[0-9]+)?\\.dex", n)),
                           key=lambda n: int(re.search(r"[0-9]+", n).group()) if re.search(r"[0-9]+", n) else 1)
        if missing or not dex_names:
            raise SystemExit(f"APK structure incomplete: missing={missing}, dex={dex_names}")
        for name in dex_names:
            info = archive.getinfo(name)
            with archive.open(name) as stream:
                header = stream.read(112)
            if len(header) < 112 or not header.startswith(b"dex\n"):
                raise SystemExit(f"Invalid DEX header: {name}")
            dex_inventory.append({"name": name, "size_bytes": info.file_size,
                                  "class_defs": struct.unpack_from("<I", header, 96)[0]})
        native_abis = sorted({n.split("/")[1] for n in names
                              if n.startswith("lib/") and len(n.split("/")) > 2})

    apkanalyzer = find_sdk_tool("apkanalyzer")
    aapt = find_sdk_tool("aapt")
    apksigner = find_sdk_tool("apksigner")
    if not apksigner:
        raise SystemExit("Android build-tools apksigner is required for cryptographic signer verification.")
    if not apkanalyzer and not aapt:
        raise SystemExit("Android SDK apkanalyzer or aapt is required to read the binary manifest.")
    if apkanalyzer:
        package = run_tool([apkanalyzer, "manifest", "application-id", str(apk)]).strip()
        version_name = run_tool([apkanalyzer, "manifest", "version-name", str(apk)]).strip()
        version_code = run_tool([apkanalyzer, "manifest", "version-code", str(apk)]).strip()
    else:
        badging = run_tool([aapt, "dump", "badging", str(apk)])
        match = re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']*)'",
                          badging, re.MULTILINE)
        if not match:
            raise SystemExit("Could not parse package/version from aapt badging.")
        package, version_code, version_name = match.groups()
    if package != args.expected_package:
        raise SystemExit(f"Unexpected package: expected {args.expected_package}, got {package}")
    if version_name != args.expected_version_name:
        raise SystemExit(f"Unexpected version name: expected {args.expected_version_name}, got {version_name}")
    if version_code != args.expected_version_code:
        raise SystemExit(f"Unexpected version code: expected {args.expected_version_code}, got {version_code}")

    signer_output = run_tool([apksigner, "verify", "--verbose", "--print-certs", str(apk)])
    signer_match = re.search(r"Signer #1 certificate SHA-256 digest:\\s*([0-9a-fA-F:]+)", signer_output)
    if not signer_match:
        raise SystemExit("Could not read signer certificate SHA-256 from apksigner output.")
    signer_sha256 = re.sub(r"[^0-9a-fA-F]", "", signer_match.group(1)).lower()
    if args.expected_signer_sha256 and signer_sha256 != args.expected_signer_sha256.lower():
        raise SystemExit(f"Signer certificate mismatch: expected {args.expected_signer_sha256}, got {signer_sha256}")
    schemes = {}
    for scheme in ("v1", "v2", "v3", "v4"):
        match = re.search(rf"Verified using {scheme} scheme.*?:\\s*(true|false)", signer_output, re.IGNORECASE)
        if match:
            schemes[scheme] = match.group(1).lower() == "true"

    report = {
        "apk_file": apk.name,
        "size_bytes": size,
        "sha256": sha256,
        "package": package,
        "version_name": version_name,
        "version_code": version_code,
        "signer_certificate_sha256": signer_sha256,
        "verified_signature_schemes": schemes,
        "zip_integrity": "pass",
        "dex_count": len(dex_inventory),
        "dex_class_defs_total": sum(item["class_defs"] for item in dex_inventory),
        "dex_inventory": dex_inventory,
        "native_abis": native_abis,
        "status": "verified",
        "privacy": "APK bytes and decoded source are not uploaded or emitted as artifacts."
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, zipfile.BadZipFile, RuntimeError) as error:
        raise SystemExit(str(error))
