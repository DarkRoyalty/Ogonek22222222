#!/usr/bin/env python3
"""Emit a compact structural audit of pinned VK Smali seams (never copies method bodies)."""
from __future__ import annotations
import argparse
import re
from pathlib import Path

TARGETS = {
    "MenuListView.smali": {"e(Z)V", "g()V", "c()Ljava/util/ArrayList;", "d(I)Landroid/view/MenuItem;"},
    "svb0.smali": {"d(Lxsna/jhg0;IZLandroid/os/Bundle;I)Ljava/lang/Class;", "e(Lxsna/jhg0;Ljava/lang/Class;Landroid/os/Bundle;Z)V"},
}
INVOKE = re.compile(r"^\s*(invoke-[\w/-]+)\s+\{([^}]*)\},\s*(.+)$")
CONST = re.compile(r"^\s*(const(?:/\w+)?|sget(?:-object)?|iget(?:-object)?)\s+([^,]+),\s*(.+)$")
BRANCH = re.compile(r"^\s*(if-[\w-]+|goto(?:/\w+)?)\s+(.+)$")
LABEL = re.compile(r"^\s*(:\w+)")
METHOD = re.compile(r"^\.method\s+.*?\s([^ ]+)$")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    out = ["# VK host seam structural audit", "", "Instruction categories and referenced symbols only; no Smali method bodies are copied.", ""]
    found = 0

    # Record only package/build metadata and resource identifiers needed for
    # a deterministic menu patch. Do not copy decoded XML or Smali source.
    manifest = args.root / "AndroidManifest.xml"
    if manifest.exists():
        import xml.etree.ElementTree as ET
        try:
            root = ET.parse(manifest).getroot()
            android_ns = "{http://schemas.android.com/apk/res/android}"
            out += ["## Host APK identity", f"- package: {root.attrib.get('package', 'unknown')}",
                    f"- versionName: {root.attrib.get(android_ns + 'versionName', 'unknown')}",
                    f"- versionCode: {root.attrib.get(android_ns + 'versionCode', 'unknown')}", ""]
        except ET.ParseError:
            out += ["## Host APK identity", "- manifest: decoded but XML parse failed", ""]

    public_ids = {}
    public_xml = args.root / "res/values/public.xml"
    if public_xml.exists():
        import xml.etree.ElementTree as ET
        try:
            public_root = ET.parse(public_xml).getroot()
            for item in public_root.findall("public"):
                key = (item.attrib.get("type"), item.attrib.get("name"))
                if all(key):
                    public_ids[key] = item.attrib.get("id", "")
        except ET.ParseError:
            pass

    menu_xml = args.root / "res/menu/vk_left_menu.xml"
    out += ["## Native VK drawer resource map"]
    if menu_xml.exists():
        import xml.etree.ElementTree as ET
        try:
            menu_root = ET.parse(menu_xml).getroot()
            android_ns = "{http://schemas.android.com/apk/res/android}"
            for item in menu_root.iter():
                if item.tag.rsplit("}", 1)[-1] != "item":
                    continue
                raw_id = item.attrib.get(android_ns + "id", "")
                name = raw_id.split("/", 1)[-1].lstrip("+")
                resolved = public_ids.get(("id", name), "not found in public.xml")
                title = item.attrib.get(android_ns + "title", "")
                out.append(f"- item id: {raw_id or 'none'}; resource id: {resolved}; title ref: {title or 'none'}")
        except ET.ParseError:
            out.append("- menu XML exists but could not be parsed")
    else:
        out.append("- res/menu/vk_left_menu.xml not found")
    out.append("")
    for filename, signatures in TARGETS.items():
        for path in args.root.rglob(filename):
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            out += [f"## {filename}", f"Path: {path.relative_to(args.root)}", ""]
            i = 0
            while i < len(lines):
                m = METHOD.match(lines[i])
                if not m or m.group(1) not in signatures:
                    i += 1
                    continue
                sig = m.group(1)
                block = []
                i += 1
                while i < len(lines) and not lines[i].startswith(".end method"):
                    block.append(lines[i]); i += 1
                found += 1
                registers = next((x.strip() for x in block if re.match(r"\s*\.(locals|registers)\s+", x)), "register-count: unspecified")
                out += [f"### {sig}", f"- {registers}"]
                for line in block:
                    inv, con, br, lab = INVOKE.match(line), CONST.match(line), BRANCH.match(line), LABEL.match(line)
                    if inv: out.append(f"- {inv.group(1)} -> {inv.group(3).strip()}")
                    elif con: out.append(f"- {con.group(1)} {con.group(2).strip()} = {con.group(3).strip()}")
                    elif br: out.append(f"- {br.group(1)} -> {br.group(2).strip()}")
                    elif lab: out.append(f"- label {lab.group(1)}")
                    elif re.match(r"\s*(return(?:-object|-void|-wide)?|move-result(?:-object|-wide)?|new-instance|check-cast|monitor-[\w-]+)", line):
                        out.append(f"- {line.strip().split()[0]}")
                out.append("")
            out.append("")
    if not found: raise SystemExit("No expected host seam methods found; refusing to continue.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Audited {found} exact methods; wrote structural-only report.")
if __name__ == "__main__":
    main()
