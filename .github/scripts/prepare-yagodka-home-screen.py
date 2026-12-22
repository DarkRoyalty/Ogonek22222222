#!/usr/bin/env python3
"""Write the final YAGODKA NEXT Home screen from the prepared live source."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
staged = root / ".yagodka-generated/YagodkaHomeScreen.kt"
target = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"

if not staged.is_file():
    raise RuntimeError("Prepared Home source is missing; run prepare-yagodka.py first.")
source = staged.read_text(encoding="utf-8")

# The Home route is hosted below a Scaffold without a top app bar.
status_import = "import androidx.compose.foundation.layout.statusBarsPadding" + chr(10)
padding_import = "import androidx.compose.foundation.layout.padding" + chr(10)
if status_import not in source:
    if source.count(padding_import) != 1:
        raise RuntimeError("Home status-bar import anchor is missing or ambiguous.")
    source = source.replace(padding_import, padding_import + status_import, 1)

old_modifier = "modifier = Modifier.fillMaxSize(),"
new_modifier = "modifier = Modifier.fillMaxSize().statusBarsPadding(),"
if old_modifier in source:
    if source.count(old_modifier) != 1:
        raise RuntimeError("Home LazyColumn modifier anchor is ambiguous.")
    source = source.replace(old_modifier, new_modifier, 1)
elif new_modifier not in source:
    raise RuntimeError("Home LazyColumn modifier anchor is missing.")

if "fun YagodkaHomeScreen(" not in source:
    raise RuntimeError("Prepared Home source does not contain the canonical YAGODKA Home composable.")

target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(source, encoding="utf-8")
print("Canonical YAGODKA NEXT Home screen generated from live VK-backed source.")
