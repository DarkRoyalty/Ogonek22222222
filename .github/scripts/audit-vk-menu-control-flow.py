#!/usr/bin/env python3
"""Narrow VK drawer callback control-flow map; no full method bodies are emitted."""
from pathlib import Path
import argparse,re
TARGETS={
 "MenuListView$e.smali":{"S5()Z"},
 "MenuListView$h.smali":{"S5()Z"},
 "MenuListView$i.smali":{"S5()Z"},
 "svb0.smali":{"d(Lxsna/jhg0;IZLandroid/os/Bundle;I)Ljava/lang/Class;","e(Lxsna/jhg0;Ljava/lang/Class;Landroid/os/Bundle;Z)V"},
 "pig0.smali":{"w0(Landroid/view/View;)V"},
}
KEEP=re.compile(r"^(?:const(?:/[^ ]+)?|move(?:-result(?:-object|-wide)?|-object|-wide)?|invoke-[^ ]+|if-[^ ]+|goto(?:/[^ ]+)?|packed-switch|sparse-switch|return(?:-object|-void)?|check-cast|instance-of|iget(?:-[^ ]+)?|iput(?:-[^ ]+)?|sget(?:-[^ ]+)?|new-instance|throw|monitor-[^ ]+)(?:\\s|$)")
METHOD=re.compile(r"^\\.method\\s+.*?\\s([^ ]+)$")
CLASS=re.compile(r"^\\.class\\s+(.+)$")
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,required=True); ap.add_argument("--output",type=Path,required=True); a=ap.parse_args()
 out=["# VK drawer callback control-flow map","","Only selected methods and control-flow-relevant instructions are summarized; no APK or decoded source is included.",""]; found=set()
 for path in sorted(a.root.rglob("*.smali")):
  wanted=TARGETS.get(path.name)
  if not wanted: continue
  lines=path.read_text(encoding="utf-8",errors="replace").splitlines()
  cls=next((m.group(1) for x in lines if (m:=CLASS.match(x))),"unknown")
  header=[]
  for x in lines:
   if x.startswith(".method "): break
   if x.startswith((".super ",".implements ")): header.append(x.strip()[:240])
  i=0
  while i<len(lines):
   m=METHOD.match(lines[i])
   if not m: i+=1; continue
   sig=m.group(1); i+=1; body=[]
   while i<len(lines) and not lines[i].startswith(".end method"): body.append((i+1,lines[i])); i+=1
   if sig in wanted:
    found.add((path.name,sig)); out += [f"## {cls} -> {sig}",f"- file: {path.relative_to(a.root)}"]+[f"- class metadata: {x}" for x in header]
    for ln,raw in body:
     s=raw.strip()
     if s and not s.startswith((".",":")) and KEEP.match(s): out.append(f"- {ln}: {s[:260]}")
    out.append("")
   i+=1
 missing=[f"{fn}: {sig}" for fn,sigs in TARGETS.items() for sig in sigs if (fn,sig) not in found]
 if missing: out += ["## Missing targets"]+[f"- {x}" for x in missing]
 a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text("\n".join(out)+"\n",encoding="utf-8")
 print(f"Mapped {len(found)} selected methods; missing={len(missing)}")
 if missing: raise SystemExit(2)
if __name__=="__main__": main()
