#!/usr/bin/env python3
"""Read-only Smali call-site report for analytics and ad SDK audit."""
from __future__ import annotations
import argparse
import re
from pathlib import Path

RULES = {
    "MyTracker": re.compile(r"Lcom/my/tracker/"),
    "AppMetrica": re.compile(r"Lio/appmetrica/analytics/"),
    "Firebase Analytics": re.compile(r"Lcom/google/firebase/analytics/|setAnalyticsCollectionEnabled|AnalyticsConnector"),
    "Crashlytics": re.compile(r"Lcom/google/firebase/crashlytics/|Crashlytics"),
    "MyTarget / VK Newsfeed ads": re.compile(r"MyTarget|OpenMyTargetAds|ads_mytarget|mytarget"),
    "Vungle": re.compile(r"Lcom/vungle/ads/|Vungle"),
    "Yandex Ads": re.compile(r"Lcom/yandex/mobile/ads/|YandexAds|MobileAds"),
    "Unity Ads": re.compile(r"Lcom/unity3d/ads/|UnityAds"),
}
SKIP_PREFIXES = (
    "com/my/tracker/", "io/appmetrica/analytics/",
    "com/google/firebase/analytics/", "com/google/firebase/crashlytics/",
    "com/vungle/ads/", "com/yandex/mobile/ads/", "com/unity3d/ads/",
)
INIT_WORDS = re.compile(
    r"(?i)(<init>|initialize|init|activate|start|register|reportEvent|"
    r"sendEvent|logEvent|setAnalyticsCollectionEnabled|loadAd|showAd|"
    r"requestAd|fetchAd|bindAd|OpenMyTargetAds)"
)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True)
    ap.add_argument("--output",required=True)
    a=ap.parse_args()
    root=Path(a.root)
    rows=[]
    for p in sorted(root.glob("smali*/**/*.smali")):
        rel=p.relative_to(root).as_posix()
        if any("/"+prefix in "/"+rel for prefix in SKIP_PREFIXES):
            continue
        try: lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
        except OSError: continue
        method=""
        for n,line in enumerate(lines,1):
            m=re.match(r"\s*\.method\b.*",line)
            if m: method=line.strip()
            for label,pat in RULES.items():
                if pat.search(line):
                    if "invoke-" not in line and not INIT_WORDS.search(line):
                        continue
                    context=" ".join(x.strip() for x in lines[max(0,n-2):min(len(lines),n+2)])
                    rows.append((label,rel,n,method,line.strip(),context))
    out=[
      "# SDK and advertising Smali call-site audit",
      "",
      "Read-only scan. A reference is not proof of execution; inspect control flow and runtime behavior before patching.",
      "",
      "| Component | Caller file | Line | Caller method | Matching instruction |",
      "|---|---|---:|---|---|",
    ]
    for label,path,n,method,line,_ in rows:
        safe=lambda s:s.replace("|","\\\\|")
        out.append(f"| {label} | {path} | {n} | {safe(method)} | {safe(line)} |")
    out += ["","## Adjacent source context",""]
    for label,path,n,method,line,context in rows:
        out.append(f"- **{label}** — {path}:{n} in {method}")
        out.append(f"  - {context}")
    out += ["","## Notes","",
      "- SDK implementation classes are excluded from caller results; SDK references from app/VK code remain.",
      "- The scan is lexical and does not resolve reflection, DI graph reachability, generated registrars, or runtime feature flags.",
      "- Firebase Messaging, Crashlytics, account/authentication, feed content, and push components must be preserved unless a separate dependency proof shows otherwise.",
      "- No source or APK files are modified by this script."]
    Path(a.output).write_text("\n".join(out)+"\n",encoding="utf-8")
    print(f"Call-site candidates: {len(rows)}")
    print(f"Report: {a.output}")
if __name__=="__main__": main()
