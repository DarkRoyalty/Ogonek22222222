#!/usr/bin/env python3
"""Read-only inventory of APK size contributors and SDK indicators.

This deliberately does not modify APK contents. String hits are candidates for
manual call-site review, not proof that an SDK is active or safe to remove.
"""
from __future__ import annotations
import argparse
import collections
import json
import re
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

PATTERNS = {
    "mytracker": [b"com/my/tracker", b"mytracker", b"my.tracker"],
    "appmetrica": [b"com/yandex/metrica", b"appmetrica", b"app_metrica"],
    "firebase_analytics": [b"com/google/firebase/analytics", b"firebase_analytics", b"google_analytics"],
    "firebase_crashlytics": [b"com/google/firebase/crashlytics", b"crashlytics"],
    "statshouse": [b"statshouse", b"stats_house", b"com/vk/statshouse"],
    "vk_ads": [b"com/vk/ads", b"vk_ads", b"adfox", b"mytarget"],
    "generic_ads": [b"adview", b"adsdk", b"advertising", b"ad_loader"],
}
ANDROID = "{http://schemas.android.com/apk/res/android}"

def human(n: int) -> str:
    return f"{n / (1024 * 1024):.2f} MiB"

def category(name: str) -> str:
    if name.endswith(".dex"): return "dex"
    if name.startswith("lib/"): return "native_libraries"
    if name.startswith("assets/"): return "assets"
    if name.startswith("res/") or name == "resources.arsc": return "resources"
    if name.startswith("META-INF/"): return "signing_metadata"
    return "other"

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", required=True)
    ap.add_argument("--decoded", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    apk = Path(args.apk)
    root = Path(args.decoded)
    report = []
    summary = collections.defaultdict(lambda: [0, 0, 0])
    largest = []
    abi = collections.defaultdict(lambda: [0, 0])
    dex_hits = collections.defaultdict(set)
    with zipfile.ZipFile(apk) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit(f"APK ZIP integrity failure: {bad}")
        for info in z.infolist():
            if info.is_dir(): continue
            cat = category(info.filename)
            summary[cat][0] += info.file_size
            summary[cat][1] += info.compress_size
            summary[cat][2] += 1
            largest.append((info.file_size, info.compress_size, info.filename))
            if info.filename.startswith("lib/"):
                parts = info.filename.split("/")
                if len(parts) >= 3:
                    abi[parts[1]][0] += info.file_size
                    abi[parts[1]][1] += info.compress_size
            if info.filename.endswith(".dex"):
                data = z.read(info)
                low = data.lower()
                for sdk, needles in PATTERNS.items():
                    for needle in needles:
                        if needle.lower() in low:
                            dex_hits[sdk].add(info.filename)
    manifest_path = root / "AndroidManifest.xml"
    permissions, components = [], []
    if manifest_path.exists():
        try:
            tree = ET.parse(manifest_path)
            app = tree.getroot().find("application")
            for el in tree.getroot():
                if el.tag.endswith("uses-permission") or el.tag.endswith("uses-permission-sdk-23"):
                    permissions.append(el.attrib.get(ANDROID + "name", ""))
            if app is not None:
                for el in app:
                    if el.tag in {"activity", "activity-alias", "service", "receiver", "provider"}:
                        components.append({
                            "type": el.tag,
                            "name": el.attrib.get(ANDROID + "name", ""),
                            "exported": el.attrib.get(ANDROID + "exported", ""),
                            "enabled": el.attrib.get(ANDROID + "enabled", ""),
                        })
        except ET.ParseError as exc:
            report.append(f"WARNING: decoded manifest XML parse failed: {exc}")
    smali_hits = collections.defaultdict(list)
    smali_root = root
    for sdk, needles in PATTERNS.items():
        terms = [n.decode("ascii", "ignore").lower().replace("/", ".") for n in needles]
        for p in smali_root.glob("smali*/**/*.smali"):
            path_l = str(p).lower().replace("/", ".")
            if any(t in path_l for t in terms):
                smali_hits[sdk].append(str(p.relative_to(root)))
    total_u = sum(x[0] for x in summary.values())
    total_c = sum(x[1] for x in summary.values())
    report += [
        "# VK 10.2 APK size and SDK candidate inventory",
        "",
        f"- APK: `{apk.name}`",
        f"- File size: {human(apk.stat().st_size)} ({apk.stat().st_size:,} bytes)",
        f"- ZIP entry payload: {human(total_u)} uncompressed; {human(total_c)} compressed",
        "- This is a read-only inventory. SDK string hits are candidates only; they do not prove active collection or safe removability.",
        "",
        "## Size by APK area",
        "",
        "| Area | Uncompressed | Compressed | Files |",
        "|---|---:|---:|---:|",
    ]
    for cat, (u, c, count) in sorted(summary.items(), key=lambda x: -x[1][0]):
        report.append(f"| {cat} | {human(u)} | {human(c)} | {count} |")
    report += ["", "## Native libraries by ABI", "", "| ABI | Uncompressed | Compressed |", "|---|---:|---:|"]
    for name, (u, c) in sorted(abi.items()):
        report.append(f"| {name} | {human(u)} | {human(c)} |")
    report += ["", "## Largest APK entries", "", "| Uncompressed | Compressed | Entry |", "|---:|---:|---|"]
    for u, c, name in sorted(largest, reverse=True)[:60]:
        report.append(f"| {human(u)} | {human(c)} | `{name}` |")
    report += ["", "## SDK / advertising indicators in DEX strings", "",
               "A match is a lead for call-site analysis, not a deletion instruction.", ""]
    for sdk in PATTERNS:
        report.append(f"- **{sdk}**: DEX hits: {', '.join(sorted(dex_hits[sdk])) or 'none'}; decoded Smali path hits: {len(smali_hits[sdk])}")
        for item in smali_hits[sdk][:12]:
            report.append(f"  - `{item}`")
    report += ["", "## Manifest permissions", ""]
    report += [f"- `{p}`" for p in sorted(set(permissions))] or ["- No decoded permissions found."]
    report += ["", "## Manifest components with ad/analytics-like names", ""]
    candidates = [c for c in components if re.search(r"ad|track|metric|stat|analytic|crash|firebase", c["name"], re.I)]
    report += [f"- {c['type']}: `{c['name']}` (exported={c['exported'] or 'unspecified'}, enabled={c['enabled'] or 'default'})" for c in candidates] or ["- No obvious name matches."]
    report += ["", "## Safety boundary", "",
        "- Do not remove SDK classes based only on package names or DEX string hits.",
        "- Trace initialization and call sites before disabling any component; preserve authentication, messaging, feed, profile, push delivery, networking, and crash diagnostics needed for stability.",
        "- Keep both shipped ABIs unless device coverage is deliberately narrowed and validated. This APK baseline contains only the ABIs listed above.",
        "- Resource/locale shrinking is not applied in this inventory pass. Apply only after a resource-configuration and runtime regression test.",
        "- APK file size and encrypted artifact size are different measurements."]
    Path(args.output).write_text("\n".join(report) + "\n", encoding="utf-8")
    machine = {
        "apk_bytes": apk.stat().st_size,
        "areas": {k: {"uncompressed_bytes": v[0], "compressed_bytes": v[1], "files": v[2]} for k,v in summary.items()},
        "abis": {k: {"uncompressed_bytes": v[0], "compressed_bytes": v[1]} for k,v in abi.items()},
        "dex_sdk_indicators": {k: sorted(v) for k,v in dex_hits.items()},
        "manifest_permissions": sorted(set(permissions)),
        "manifest_candidate_components": candidates,
    }
    Path(args.output).with_suffix(".json").write_text(json.dumps(machine, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
