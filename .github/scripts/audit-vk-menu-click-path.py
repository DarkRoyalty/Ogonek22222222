#!/usr/bin/env python3
"""Locate VK drawer click callers without copying proprietary Smali bodies."""
from __future__ import annotations
import argparse
import re
from pathlib import Path

METHOD = re.compile(r"^\.method\s+.*?\s([^ ]+)$")
CLASS = re.compile(r"^\.class\s+.*?\s(L[^;]+;)")
CALLS = (
    "Lxsna/svb0;->d(",
    "Lxsna/svb0;->e(",
    "Lcom/vkontakte/android/ui/widget/MenuListView;->g()V",
    "Lcom/vkontakte/android/ui/widget/MenuListView;->d(I)Landroid/view/MenuItem;",
)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    out = [
        "# VK menu click-path caller map",
        "",
        "Structural references only. No original method bodies or resource XML are reproduced.",
        "",
    ]
    hits = 0
    for path in sorted(args.root.rglob("*.smali")):
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        class_name = next((m.group(1) for line in lines if (m := CLASS.match(line))), "unknown")
        i = 0
        while i < len(lines):
            match = METHOD.match(lines[i])
            if not match:
                i += 1
                continue
            signature = match.group(1)
            start = i
            i += 1
            body = []
            while i < len(lines) and not lines[i].startswith(".end method"):
                body.append(lines[i])
                i += 1
            references = [(n + start + 2, line.strip()) for n, line in enumerate(body)
                          if any(token in line for token in CALLS)]
            if references:
                hits += 1
                locals_line = next((line.strip() for line in body
                                    if re.match(r"\s*\.(locals|registers)\s+", line)), "register-count: unspecified")
                out += [
                    f"## {class_name} -> {signature}",
                    f"- file: {path.relative_to(args.root)}",
                    f"- {locals_line}",
                ]
                for line_no, line in references:
                    # Keep only the called symbol and opcode, never surrounding source.
                    out.append(f"- line {line_no}: {line[:240]}")
                # Summarize register/branch footprint for the owning callback.
                opcodes = {}
                for line in body:
                    stripped = line.strip()
                    if stripped and not stripped.startswith((".", ":")):
                        opcode = stripped.split()[0]
                        opcodes[opcode] = opcodes.get(opcode, 0) + 1
                out.append("- opcode counts: " + ", ".join(f"{k}={v}" for k, v in sorted(opcodes.items())))
                out.append("")
            i += 1
    if not hits:
        raise SystemExit("No callers of the pinned VK menu dispatch methods were found.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Found {hits} VK menu-dispatch caller methods; wrote structural-only report.")

if __name__ == "__main__":
    main()
