#!/usr/bin/env python3
"""Read-only external SDK call-site audit; never mutates the APK.

This scanner is diagnostic only; its output must be reviewed before any patch.
"""
from __future__ import annotations
import argparse
import re
from collections import Counter
from pathlib import Path

TARGETS = {
    "MyTracker": ("Lcom/my/tracker/", "Lcom/mytracker/"),
    "AppMetrica": ("Lio/appmetrica/", "Lcom/yandex/metrica/"),
    "Firebase Analytics": ("Lcom/google/firebase/analytics/",),
    "Crashlytics": ("Lcom/google/firebase/crashlytics/",),
    "MyTarget": ("Lcom/my/target/", "Lcom/mytarget/"),
    "Vungle": ("Lcom/vungle/",),
    "Yandex Ads": ("Lcom/yandex/mobile/ads/",),
    "Unity Ads": ("Lcom/unity3d/ads/", "Lcom/unity3d/services/"),
}
SDK_CALLER_PREFIXES = tuple(prefix for values in TARGETS.values() for prefix in values)
APP_MODEL = re.compile(r"OpenMyTargetAds|com/vk/feed/design/view/newsfeed/ads_mytarget|com/vk/libvideo/ad")
INVOKE = re.compile(r"^\s*invoke-\S+\s+\{[^}]*\},\s*(L[^;]+;)->([^\s(]+)(\([^ ]*)")
CLASS = re.compile(r"^\s*\.class\b.*?(L[^;]+;)")
METHOD = re.compile(r"^\s*\.method\b.*")

def is_sdk_caller(owner: str, rel: str) -> bool:
    if any(owner.startswith(prefix) for prefix in SDK_CALLER_PREFIXES):
        return True
    normalized = "/" + rel
    path_roots = (
        "/com/my/tracker/", "/com/mytracker/", "/io/appmetrica/",
        "/com/yandex/metrica/", "/com/google/firebase/analytics/",
        "/com/google/firebase/crashlytics/", "/com/my/target/",
        "/com/mytarget/", "/com/vungle/", "/com/yandex/mobile/ads/",
        "/com/unity3d/ads/", "/com/unity3d/services/",
    )
    return any(root in normalized for root in path_roots)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True)
    ap.add_argument("--output",required=True)
    a=ap.parse_args()
    root=Path(a.root)
    rows=[]
    model_rows=[]
    source_cache={}
    scanned=0
    for p in sorted(root.glob("smali*/**/*.smali")):
        rel=p.relative_to(root).as_posix()
        try: lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
        except OSError: continue
        source_cache[rel]=lines
        owner=""
        method=""
        for n,line in enumerate(lines,1):
            cm=CLASS.match(line)
            if cm:
                owner=cm.group(1)
                scanned += 1
            if METHOD.match(line): method=line.strip()
            if APP_MODEL.search(line) and not is_sdk_caller(owner,rel):
                model_rows.append((rel,n,owner,method,line.strip()))
            im=INVOKE.match(line)
            if not im or is_sdk_caller(owner,rel):
                continue
            target_class=im.group(1)
            target=target_class+"->"+im.group(2)+im.group(3)
            for label,prefixes in TARGETS.items():
                if target_class.startswith(prefixes):
                    rows.append((label,rel,n,owner,method,target,line.strip()))
    counts=Counter(x[0] for x in rows)
    out=[
      "# SDK external call-site audit (read-only)",
      "",
      "SDK-owned caller classes are excluded. Remaining rows are exact invoke instructions from VK/application code into SDK namespaces. Static references do not prove execution at runtime.",
      "",
      f"- Non-SDK classes scanned: {scanned}",
      f"- External SDK invoke references: {len(rows)}",
      "",
      "| SDK | Caller file | Line | Caller class | Caller method | Invoked target |",
      "|---|---|---:|---|---|---|",
    ]
    for label,path,n,owner,method,target,_ in rows:
        safe=lambda s:s.replace("|","\\\\|")
        out.append(f"| {label} | {path} | {n} | {safe(owner)} | {safe(method)} | {safe(target)} |")
    out += ["","## Counts by SDK",""]
    for label in TARGETS:
        out.append(f"- {label}: {counts[label]} external invoke references")
    out += ["","## MyTarget Newsfeed model references (non-SDK callers)",""]
    for path,n,owner,method,line in model_rows:
        out.append(f"- {path}:{n} {owner} {method} — {line}")

    out += ["","## Focused integration method contexts","",
      "High-level analytics calls are expanded with surrounding method context. Ad model references are limited to feed ad packages. This remains static evidence; runtime reachability still requires review.",
      ""]
    focus_tokens = (
      "FirebaseAnalytics;->getInstance", "FirebaseAnalytics;->setCurrentScreen",
      "FirebaseAnalytics;->logEvent", "FirebaseAnalytics;->setAnalyticsCollectionEnabled",
      "Lcom/my/tracker/MyTracker;->trackEvent", "Lcom/my/tracker/MyTracker;->init",
      "Lio/appmetrica/analytics/AppMetrica;->activate",
      "Lio/appmetrica/analytics/AppMetrica;->reportEvent",
      "Lio/appmetrica/analytics/AppMetrica;->requestStartupParams",
      "Lio/appmetrica/analytics/AppMetricaLibraryAdapter;->activate",
      "Lio/appmetrica/analytics/AppMetricaLibraryAdapter;->reportEvent",
    )
    focus_methods={}
    for row in rows:
        label,path,n,owner,method,target,_=row
        if any(token in target for token in focus_tokens):
            focus_methods.setdefault((path,method), (label,n,target,owner))
    # Keep whole method bodies, not arbitrary line windows. This lets reviewers
    # see guards, exception handling, and all side effects surrounding each SDK call.
    method_bodies={}
    for path,src in source_cache.items():
        current=None
        body=[]
        for idx,line in enumerate(src,1):
            if METHOD.match(line):
                if current is not None:
                    method_bodies[(path,current[0])] = (current[1], body)
                current=(line.strip(),idx)
                body=[(idx,line)]
            elif current is not None:
                body.append((idx,line))
                if line.strip()==".end method":
                    method_bodies[(path,current[0])] = (current[1], body)
                    current=None
                    body=[]
        if current is not None:
            method_bodies[(path,current[0])] = (current[1], body)

    # Build a reverse index for callers that reference focused app-side methods.
    reverse={}
    for path,src in source_cache.items():
        owner=""
        method=""
        for idx,line in enumerate(src,1):
            cm=CLASS.match(line)
            if cm: owner=cm.group(1)
            if METHOD.match(line): method=line.strip()
            im=INVOKE.match(line)
            if im and owner and not is_sdk_caller(owner,path):
                key=(im.group(1),im.group(2),im.group(3))
                reverse.setdefault(key,[]).append((path,idx,owner,method,line.strip()))

    for (path,signature),(label,line_no,target,owner) in sorted(focus_methods.items()):
        src=source_cache.get(path,[])
        body_info=method_bodies.get((path,signature))
        out += [f"### {label}: {path}:{line_no}", "", f"Target: {target}", f"Method: {signature}", ""]
        if body_info:
            out.append("Complete caller method:")
            out.extend(f"    {idx}: {line}" for idx,line in body_info[1])
        else:
            out.append("Complete caller method could not be delimited.")
        out += ["", "Incoming references to this caller method:", ""]
        # Dalvik method descriptors are indexed by exact owner + name + prototype.
        if body_info:
            name_match=re.search(r"\\s([^\\s(]+)(\\([^)]*\\).+)$",signature)
            if name_match:
                key=(owner,name_match.group(1),name_match.group(2))
                incoming=reverse.get(key,[])
                if incoming:
                    out.extend(f"- {p}:{ln} {cl} {m} — {ins}" for p,ln,cl,m,ins in incoming[:100])
                else:
                    out.append("- No direct Smali invoke reference found (may be reflection, framework/DI, or native entry).")
            else:
                out.append("- Could not parse method signature for reverse lookup.")
        out += ["",""]
    out += ["","## Safety boundaries","",
      "- This report does not modify Smali or the APK.",
      "- Do not remove SDK classes based on counts alone; inspect manifest providers, DI registration, reflection, and call chains.",
      "- Firebase Messaging and Crashlytics must remain intact while reviewing Firebase Analytics.",
      "- Ads should be disabled only at a verified ad-card insertion/render boundary, never by filtering generic feed content.",
      "- Reflection, native code, dynamic loading, and server-side configuration are not resolved."]
    Path(a.output).write_text("\n".join(out)+"\n",encoding="utf-8")
    print(f"Non-SDK classes scanned: {scanned}")
    print(f"External SDK invoke references: {len(rows)}")
    print(f"MyTarget model references: {len(model_rows)}")
    print(f"Report: {a.output}")
if __name__=="__main__": main()
