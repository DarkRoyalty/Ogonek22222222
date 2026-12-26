#!/usr/bin/env python3
"""Dump the exact RecyclerView click dispatch chain for VK drawer auditing."""
from pathlib import Path
import argparse, re

METHOD_RE = re.compile(r"^\\.method\\s+.*?\\s([^ ]+)$")

def methods(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    out, i = [], 0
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
        out.append((sig, start + 1, lines[start:i]))
    return lines, out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    files = sorted(args.root.rglob("*.smali"))
    metadata = {}
    parsed = {}
    for p in files:
        lines, ms = methods(p)
        parsed[p] = ms
        metadata[p] = "\\n".join(lines[:40])

    targets = set()
    for p in files:
        name = p.name
        meta = metadata[p]
        if name == "UsableRecyclerView.smali" or name.startswith("UsableRecyclerView$"):
            targets.add(p)
        if name in {"MenuListView$i.smali", "MenuListView$j.smali", "jqs0.smali"}:
            targets.add(p)
        if ("UsableRecyclerView$s;" in meta or "UsableRecyclerView$r;" in meta
                or "UsableRecyclerView$e;" in meta):
            targets.add(p)

    out = [
        "# VK UsableRecyclerView click-dispatch proof",
        "",
        "Exact decoded methods for the widget, callback interfaces, menu adapter and implementing holders.",
        "The report is diagnostic only; it does not modify the APK.",
        ""
    ]
    emitted = 0
    for p in sorted(targets):
        rel = p.relative_to(args.root)
        out += [f"## {rel}", "", "SMALI_CLASS_BEGIN"]
        # Class/interface declarations and fields are needed to identify the callback contracts.
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in lines:
            if line.startswith((".class ", ".super ", ".implements ", ".source ")):
                out.append(line)
        out += ["SMALI_CLASS_META_END", ""]
        for sig, line_no, body in parsed[p]:
            joined = "\\n".join(body)
            selected = (
                p.name in {"UsableRecyclerView.smali", "MenuListView$i.smali",
                           "MenuListView$j.smali", "jqs0.smali"}
                or p.name.startswith("UsableRecyclerView$")
                or any(x in joined for x in (
                    "UsableRecyclerView$s;->", "UsableRecyclerView$r;->",
                    "UsableRecyclerView$e;->", "MenuListView$i;->S5()Z",
                    "MenuListView$i;->onClick()V", "MenuListView$i;->M7(",
                    "setOnClickListener", "performClick", "onClick(Landroid/view/View;)V",
                    "onBindViewHolder", "onCreateViewHolder"
                ))
            )
            if selected:
                out += [f"### {sig}", f"- source line: {line_no}", "SMALI_BEGIN"]
                out.extend(body)
                out += ["SMALI_END", ""]
                emitted += 1
    if not emitted:
        raise SystemExit("No RecyclerView click-dispatch methods found")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\\n".join(out) + "\\n", encoding="utf-8")
    print(f"Emitted {emitted} targeted methods from {len(targets)} Smali classes")

if __name__ == "__main__":
    main()
