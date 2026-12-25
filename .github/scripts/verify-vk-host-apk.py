#!/usr/bin/env python3
"""Verify a locally supplied original VK APK before any host-specific mod work.

The APK is a private build input. This tool only inspects it; it does not patch,
re-sign, extract credentials, or upload the file anywhere.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

BASELINE_PACKAGE = "com.vkontakte.android"
BASELINE_VERSION_NAME = "10.2"
BASELINE_VERSION_CODE = "62837"
BASELINE_SHA256 = "8c9c0b8a90fea719a2606f72af280f69394d001b21dd55ff8d726b4c7e465495"
BASELINE_SIGNER_SHA256 = "057d974412032066f1b5edb1fdb550f71854189815c806b27c4d486fb4f1ef32"


def find_sdk_tool(name: str) -> str | None:
    found = shutil.which(name) or shutil.which(name + ".bat")
    if found:
        return found
    sdk = os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME")
    if not sdk:
        return None
    sdk_path = Path(sdk)
    candidates = [
        sdk_path / "cmdline-tools" / "latest" / "bin" / name,
        sdk_path / "cmdline-tools" / "latest" / "bin" / (name + ".bat"),
    ]
    build_tools = sdk_path / "build-tools"
    if build_tools.is_dir():
        for version in sorted((p for p in build_tools.iterdir() if p.is_dir()), reverse=True):
            candidates.extend((version / name, version / (name + ".bat")))
    return next((str(p) for p in candidates if p.is_file()), None)


def run_tool(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n"
            f"{result.stdout}\n{result.stderr}"
        )
    return (result.stdout or "") + (result.stderr or "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", default=os.environ.get("YAGODKA_VK_HOST_APK"))
    parser.add_argument("--expected-package", default=BASELINE_PACKAGE)
    parser.add_argument("--expected-version-name", default=BASELINE_VERSION_NAME)
    parser.add_argument("--expected-version-code", default=BASELINE_VERSION_CODE)
    parser.add_argument("--expected-sha256", default=BASELINE_SHA256)
    parser.add_argument("--expected-signer-sha256", default=BASELINE_SIGNER_SHA256)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    if not args.apk:
        parser.error("provide --apk or set YAGODKA_VK_HOST_APK to the local original VK APK")
    apk = Path(args.apk).expanduser().resolve()
    if not apk.is_file():
        raise SystemExit(f"APK input does not exist: {apk}")

    digest = hashlib.sha256(apk.read_bytes()).hexdigest()
    if args.expected_sha256 and digest.lower() != args.expected_sha256.lower():
        raise SystemExit(
            "Host APK SHA-256 mismatch. Do not patch an unreviewed host build.\n"
            f"Expected: {args.expected_sha256}\nActual:   {digest}"
        )

    with zipfile.ZipFile(apk) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise SystemExit(f"APK ZIP integrity check failed at: {bad_member}")
        names = set(archive.namelist())
        required = {"AndroidManifest.xml", "resources.arsc"}
        missing = sorted(required - names)
        dex_files = sorted(
            name for name in names
            if re.fullmatch(r"classes(?:[2-9][0-9]*)?\.dex", name)
        )
        if missing or not dex_files:
            raise SystemExit(f"APK structure is incomplete; missing={missing}, dex_files={dex_files}")
        native_abis = sorted({
            name.split("/")[1] for name in names
            if name.startswith("lib/") and len(name.split("/")) > 2
        })

    apkanalyzer = find_sdk_tool("apkanalyzer")
    aapt = find_sdk_tool("aapt")
    apksigner = find_sdk_tool("apksigner")
    if not apksigner:
        raise SystemExit("Android build-tools apksigner is required to verify the APK signer.")
    if not apkanalyzer and not aapt:
        raise SystemExit("Android SDK apkanalyzer or aapt is required to read the binary manifest.")

    if apkanalyzer:
        package = run_tool([apkanalyzer, "manifest", "application-id", str(apk)]).strip()
        version_name = run_tool([apkanalyzer, "manifest", "version-name", str(apk)]).strip()
        version_code = run_tool([apkanalyzer, "manifest", "version-code", str(apk)]).strip()
    else:
        badging = run_tool([aapt, "dump", "badging", str(apk)])
        match = re.search(
            r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']*)'",
            badging,
            re.MULTILINE,
        )
        if not match:
            raise SystemExit("Could not parse package/version from aapt badging output.")
        package, version_code, version_name = match.groups()

    if package != args.expected_package:
        raise SystemExit(f"Unexpected package: expected {args.expected_package}, got {package}")
    if version_name != args.expected_version_name:
        raise SystemExit(f"Unexpected version name: expected {args.expected_version_name}, got {version_name}")
    if version_code != args.expected_version_code:
        raise SystemExit(f"Unexpected version code: expected {args.expected_version_code}, got {version_code}")

    signer_output = run_tool([apksigner, "verify", "--print-certs", str(apk)])
    signer_match = re.search(
        r"Signer #1 certificate SHA-256 digest:\s*([0-9a-fA-F:]+)",
        signer_output,
    )
    if not signer_match:
        raise SystemExit("Could not read the APK signer certificate SHA-256 digest.")
    signer_digest = re.sub(r"[^0-9a-fA-F]", "", signer_match.group(1)).lower()
    if args.expected_signer_sha256 and signer_digest != args.expected_signer_sha256.lower():
        raise SystemExit(
            "APK signer mismatch. Do not spoof or work around signing identity.\n"
            f"Expected: {args.expected_signer_sha256}\nActual:   {signer_digest}"
        )

    report = {
        "apk_path": str(apk),
        "package": package,
        "version_name": version_name,
        "version_code": version_code,
        "sha256": digest,
        "signer_sha256": signer_digest,
        "dex_files": dex_files,
        "native_abis": native_abis,
        "zip_integrity": "ok",
        "signer_verification": "ok",
        "status": "verified",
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
