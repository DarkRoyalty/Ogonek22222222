#!/usr/bin/env python3
"""Emit narrowly scoped full Smali methods needed to prove VK drawer callback wiring."""
from pathlib import Path
import argparse, re

CALLBACKS = (
    "Lcom/vkontakte/android/ui/widget/MenuListView$e;",
    "Lcom/vkontakte/android/ui/widget/MenuListView$h;",
    "Lcom/vkontakte/android/ui/widget/MenuListView$i;",
)
TARGET_SIGS = {
    "svb0.smali": ("d(Lxsna/jhg0;IZLandroid/os/Bundle;I)Ljava/lang/Class;",
                   "e(Lxsna/jhg0;Ljava/lang/Class;Landroid/os/Bundle;Z)V"),
    "pig0.smali": ("w0(Landroid/view/View;)V",),
}
METHOD_RE = re.compile(r"^\.method\s+.*?\s([^ ]+)$")

def split_methods(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    out, i = [], 0
    while i < len(lines):
        if not lines[i].startswith(".method "):
            i += 1
            continue
        start = i
        sig_match = METHOD_RE.match(lines[i])
        sig = sig_match.group(1) if sig_match else "unknown"
        i += 1
        while i < len(lines) and not lines[i].startswith(".end method"):
            i += 1
        if i < len(lines):
            i += 1
        out.append((sig, start + 1, lines[start:i]))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    out = ["# Focused VK drawer callback proof", "",
           "Targeted Smali method excerpts for callback registration, menu dispatch and settings destination.", ""]
    seen = set()
    for path in sorted(args.root.rglob("*.smali")):
        methods = split_methods(path)
        for sig, line, body in methods:
            joined = "\n".join(body)
            selected = False
            reason = ""
            if path.name in TARGET_SIGS and sig in TARGET_SIGS[path.name]:
                selected, reason = True, "dispatcher / candidate View callback"
            elif path.name == "MenuListView.smali" and any(
                token in joined for token in ("setOnItemClickListener", "setOnItemLongClickListener",
                                               "MenuListView$i;", "MenuListView$e;", "MenuListView$h;",
                                               "UsableRecyclerView")):
                selected, reason = True, "MenuListView listener / adapter wiring"
            elif path.name == "jqs0.smali":
                selected, reason = True, "base ViewHolder implementation and click-listener wiring"
            elif "setOnClickListener" in joined or "MenuListView$i;->onClick" in joined:
                selected, reason = True, "explicit Android click-listener registration / dispatch"
            elif any(token in joined for token in CALLBACKS):
                selected, reason = True, "callback construction or registration"
            if selected:
                key = (str(path.relative_to(args.root)), sig)
                if key in seen:
                    continue
                seen.add(key)
                out += [f"## {path.relative_to(args.root)} :: {sig}",
                        f"- first source line: {line}",
                        f"- selection: {reason}", "SMALI_BEGIN"]
                out.extend(body)
                out += ["SMALI_END", ""]
    if not seen:
        raise SystemExit("No target methods found")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Emitted {len(seen)} targeted Smali methods")

if __name__ == "__main__":
    main()
