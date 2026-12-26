#!/usr/bin/env python3
"""Focused read-only report of SDK invoke instructions from non-SDK Smali."""
from __future__ import annotations
import argparse
import re
from collections import Counter
from pathlib import Path

TARGETS = {
    "MyTracker": re.compile(r"Lcom/my/tracker/"),
    "AppMetrica": re.compile(r"Lio/appmetrica/analytics/"),
    "Firebase Analytics": re.compile(r"Lcom/google/firebase/analytics/"),
    "Crashlytics": re.compile(r"Lcom/google/firebase/crashlytics/"),
    "MyTarget": re.compile(r"Lcom/my/target/|Lcom/mytarget/"),
    "Vungle": re.compile(r"Lcom/vungle/"),
    "Yandex Ads": re.compile(r"Lcom/yandex/mobile/ads/"),
    "Unity Ads": re.compile(r"Lcom/unity3d/ads/"),
}
APP_MODEL = re.compile(r"OpenMyTargetAds|MyTargetAd")
INVOKE = re.compile(r"^\s*invoke-\S+\s+\{[^}]*\},\s*(L[^;]+;)->([^\s(]+)(\([^ ]*)")
CLASS = re.compile(r"^\s*\.class\b.*?(L[^;]+;)")
METHOD = re.compile(r"^\s*\.method\b.*")
SDK_PATH = re.compile(
    r"^smali[^/]*/(?:com/my/tracker/|io/appmetrica/analytics/|"
    r"com/google/firebase/analytics/|com/google/firebase/crashlytics/|"
    r"com/my/target/|com/mytarget/|com/vungle/|com/yandex/mobile/ads/|com/unity3d/ads/)"
)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True)
    ap.add_argument("--output",required=True)
    a=ap.parse_args()
    root=Path(a.root)
    rows=[]
    model_rows=[]
    for p in sorted(root.glob("smali*/**/*.smali")):
        rel=p.relative_to(root).as_posix()
        if SDK_PATH.search(rel):
            continue
        try: lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
        except OSError: continue
        owner=""
        method=""
        for n,line in enumerate(lines,1):
            cm=CLASS.match(line)
            if cm: owner=cm.group(1)
            if METHOD.match(line): method=line.strip()
            im=INVOKE.match(line)
            if im:
                target=im.group(1)+";->"+im.group(2)+im.group(3)
                for label,pat in TARGETS.items():
                    if pat.search(im.group(1)+";"):
                        rows.append((label,rel,n,owner,method,target,line.strip()))
            if APP_MODEL.search(line):
                model_rows.append((rel,n,owner,method,line.strip()))
    out=[
      "# Focused SDK invoke call-site audit",
      "",
      "Only invoke instructions from non-SDK Smali callers are listed. Static evidence is not proof the path executes at runtime.",
      "",
      "| SDK | Caller file | Line | Caller class | Caller method | Invoked target |",
      "|---|---|---:|---|---|---|",
    ]
    for label,path,n,owner,method,target,_ in rows:
        safe=lambda s:s.replace("|","\\\\|")
        out.append(f"| {label} | {path} | {n} | {safe(owner)} | {safe(method)} | {safe(target)} |")
    counts=Counter(x[0] for x in rows)
    out += ["","## Counts by SDK",""]
    for label in TARGETS:
        out.append(f"- {label}: {counts[label]} invoke references")
    out += ["","## MyTarget Newsfeed model references",""]
    for path,n,owner,method,line in model_rows:
        out.append(f"- {path}:{n} {owner} {method} — {line}")
    out += ["","## Interpretation limits","",
      "- References in generated DI code, registrars, providers, or callbacks may be conditional; inspect call chains before changing them.",
      "- No call is stubbed or removed by this report.",
      "- Firebase Messaging and Crashlytics are separate from Firebase Analytics and must remain intact.",
      "- Ads must be disabled at the ad-card creation/render boundary, not by filtering ordinary feed posts or generic notification models.",
      "- Reflection, native code, dynamic loading, and server-side configuration are not resolved."]
    Path(a.output).write_text("\n".join(out)+"\n",encoding="utf-8")
    print(f"SDK invoke references: {len(rows)}")
    print(f"MyTarget model references: {len(model_rows)}")
    print(f"Report: {a.output}")
if __name__=="__main__": main()
