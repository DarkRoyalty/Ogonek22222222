#!/usr/bin/env python3
"""Extract the native VK SettingsListFragment and its real adapter candidates.

Diagnostic only: does not modify decoded APK files or Smali.
"""
from pathlib import Path
import argparse
import re

CLASS_RE = re.compile(r"^\.class\s+.*?\s(L[^;]+;)")
REF_RE = re.compile(r"L[^;]+;")
METHOD_RE = re.compile(r"^\.method\s+.*?\s([^ ]+)$")

def read_class(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    descriptor = next((m.group(1) for line in lines if (m := CLASS_RE.match(line))), None)
    return descriptor, lines

def method_blocks(lines):
    i = 0
    while i < len(lines):
        if not lines[i].startswith(".method "):
            i += 1
            continue
        start = i
        m = METHOD_RE.match(lines[i])
        sig = m.group(1) if m else "unknown"
        i += 1
        while i < len(lines) and not lines[i].startswith(".end method"):
            i += 1
        if i < len(lines):
            i += 1
        yield sig, start + 1, lines[start:i]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    files = sorted(args.root.rglob("*.smali"))
    by_desc = {}
    parsed = {}
    for path in files:
        desc, lines = read_class(path)
        if desc:
            by_desc[desc] = path
            parsed[path] = (desc, lines)

    target_desc = "Lcom/vkontakte/android/fragments/SettingsListFragment;"
    if target_desc not in by_desc:
        raise SystemExit("Exact SettingsListFragment descriptor not found")
    target = by_desc[target_desc]
    target_lines = parsed[target][1]

    # Always include the native fragment, its nested classes, and the known
    # recycler-fragment parents. Adapter candidates are selected from exact
    # class descriptors referenced by the fragment, then verified by metadata.
    selected = {target}
    exact_support = {
        "Lcom/vkontakte/android/fragments/CardRecyclerFragment;",
        "Lme/grishka/appkit/fragments/BaseRecyclerFragment;",
        "Lme/grishka/appkit/fragments/AppKitFragment;",
        "Lxsna/ars0;",
        "Lxsna/ars0$a;",
        "Lxsna/tep0;",
        "Lxsna/tep0$a;",
        "Lxsna/klz;",
        "Lxsna/jqs0;",
    }
    for path, (desc, lines) in parsed.items():
        if desc.startswith(target_desc[:-1] + "$") or desc in exact_support:
            selected.add(path)

    refs = set()
    for line in target_lines:
        refs.update(REF_RE.findall(line))
    adapter_candidates = []
    for desc in sorted(refs):
        path = by_desc.get(desc)
        if not path or path in selected:
            continue
        lines = parsed[path][1]
        metadata = "\n".join(lines[:60])
        simple = desc.rsplit("/", 1)[-1].rstrip(";")
        if (
            "RecyclerView$Adapter" in metadata
            or "RecyclerView$ListAdapter" in metadata
            or "BaseAdapter" in metadata
            or "Adapter" in simple
            or "Settings" in simple
        ):
            adapter_candidates.append(path)
    for path in adapter_candidates[:24]:
        selected.add(path)

    out = [
        "# VK 10.2 native SettingsListFragment audit",
        "",
        "Source is the exact pinned VK APK. This report is diagnostic only.",
        f"- Fragment source: {target.relative_to(args.root)}",
        f"- Direct adapter/settings candidates found: {len(adapter_candidates)}",
        "",
        "## Direct adapter/settings candidate inventory",
    ]
    for path in adapter_candidates:
        desc, lines = parsed[path]
        meta = [x for x in lines[:60] if x.startswith((".class ", ".super ", ".implements "))]
        out += [f"- {desc} — {path.relative_to(args.root)}", *[f"  {x}" for x in meta]]
    out += ["", "## Full native class bodies", ""]
    for path in sorted(selected):
        desc, lines = parsed[path]
        out += [f"### {path.relative_to(args.root)}", f"- descriptor: {desc}", "SMALI_CLASS_BEGIN"]
        for line in lines:
            if line.startswith((".class ", ".super ", ".implements ", ".source ", ".field ")):
                out.append(line)
        out += ["SMALI_CLASS_META_END", ""]
        for sig, line_no, body in method_blocks(lines):
            out += [f"#### {sig}", f"- source line: {line_no}", "SMALI_BEGIN"]
            out.extend(body)
            out += ["SMALI_END", ""]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Extracted SettingsListFragment plus {len(selected)-1} related classes; {len(adapter_candidates)} adapter/settings candidates.")

if __name__ == "__main__":
    main()
