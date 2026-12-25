#!/usr/bin/env python3
"""Audit literal Compose Navigation calls against registered string destinations."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
source_roots = [root / "app/src/main", root / "feature", root / "third_party/fast-messenger/app/src/main"]
route_decl = re.compile(r'\b(?:composable|navigation|dialog)\s*\(\s*"([^"]+)"')
navigate_call = re.compile(r'\b(?:[A-Za-z_][A-Za-z0-9_]*\.)*navigate\s*\(\s*"([^"]+)"')
template = re.compile(r'\$([A-Za-z_][A-Za-z0-9_]*)')


def normalize(route: str) -> str:
    return template.sub(r'{\1}', route)


files = []
for base in source_roots:
    if base.exists():
        files.extend(base.rglob("*.kt"))

registered = {}
references = []
for path in files:
    text = path.read_text(encoding="utf-8")
    relative = path.relative_to(root).as_posix()
    for match in route_decl.finditer(text):
        registered.setdefault(normalize(match.group(1)), []).append(relative)
    for match in navigate_call.finditer(text):
        references.append((normalize(match.group(1)), relative, text.count("\n", 0, match.start()) + 1))

failures = []
for route, path, line in references:
    if route not in registered:
        failures.append(f"{path}:{line}: navigate(\"{route}\") has no registered string destination")

# The canonical YAGODKA app uses a single Compose entry point (MainActivity)
# and enum-based page switching. The RootScreen/MainScreen route assertions below
# belong only to the retired Fast Messenger navigation architecture.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if not canonical_entry.is_file():
    root_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
    main_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
    if not root_screen.is_file() or not main_screen.is_file():
        failures.append("RootScreen.kt or MainScreen.kt is missing")
    else:
        root_text = root_screen.read_text(encoding="utf-8")
        main_text = main_screen.read_text(encoding="utf-8")
        if root_text.count('composable("yagodka_tools")') != 1:
            failures.append("yagodka_tools must be registered exactly once in RootScreen's root NavHost")
        if 'composable("yagodka_tools")' in main_text:
            failures.append("yagodka_tools must not be registered in MainScreen's nested NavHost")
        if 'onOpenTools = {' not in root_text or 'navController.navigate("yagodka_tools")' not in root_text:
            failures.append("RootScreen must pass the root Tools navigation callback into MainScreen")
        if 'onOpenTools = onOpenTools' not in main_text:
            failures.append("MainScreen must forward the root Tools callback to Services")

    settings = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
    services = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
    if settings.is_file():
        settings_text = settings.read_text(encoding="utf-8")
        if 'navigate("yagodka_tools")' not in settings_text:
            failures.append("Settings no longer exposes the Tools Hub route")
    if services.is_file():
        services_text = services.read_text(encoding="utf-8")
        if 'YagodkaServiceTile("Ещё"' not in services_text or "onOpenTools" not in services_text:
            failures.append("Services 'Ещё' tile is not wired to the root Tools callback")
else:
    canonical_text = canonical_entry.read_text(encoding="utf-8")
    if "private fun YagodkaRoot()" not in canonical_text:
        failures.append("Canonical YAGODKA MainActivity entry point is missing")

if failures:
    raise SystemExit("YAGODKA navigation route audit failed:\n- " + "\n- ".join(failures))

print(f"YAGODKA navigation audit passed: {len(registered)} registered string routes, {len(references)} literal navigate() calls; no missing destinations.")
