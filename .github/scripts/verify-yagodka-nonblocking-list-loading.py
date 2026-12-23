#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(path):
    p = root / path
    if not p.is_file(): raise RuntimeError(f"Missing loading target: {path}")
    return p.read_text(encoding="utf-8")

convos = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt")
friends = read("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt")
if "ConvosLoadingSkeleton(" not in convos or "FullScreenContainedLoader" in convos:
    raise SystemExit("Conversations must render a non-blocking skeleton instead of a full-screen loader")
if "FriendsLoadingSkeleton(" not in friends or "FullScreenContainedLoader" in friends:
    raise SystemExit("Friends must render a non-blocking skeleton instead of a full-screen loader")
for path, marker in (
    ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosLoadingSkeleton.kt", "key ="),
    ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsLoadingSkeleton.kt", "key ="),
):
    source = read(path)
    if "LazyColumn(" not in source or "items(count = 7, key =" not in source or "MaterialTheme.colorScheme.onSurface" not in source:
        raise SystemExit(f"Loading skeleton must be lightweight, theme-derived and keyed: {path}")
print("YAGODKA non-blocking list loading verification passed: both screens retain content shell and use keyed theme-derived placeholders.")
