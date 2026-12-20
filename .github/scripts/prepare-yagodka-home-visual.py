#!/usr/bin/env python3
"""Refine the YAGODKA NEXT home shortcuts into berry-glass cards."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
source = path.read_text(encoding="utf-8")

# The violet branch already replaces Home shortcut cards with the canonical shared
# YagodkaPanel and action buttons. Do not apply the older berry-card patch twice.
if "YagodkaPanel(" in source and "YagodkaPrimaryButton(" in source:
    print("YAGODKA NEXT Home already uses canonical shared panels and buttons; visual patch skipped.")
    raise SystemExit(0)

old = """        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
"""
new = """        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f)
        ),
        border = BorderStroke(
            1.dp,
            MaterialTheme.colorScheme.primary.copy(alpha = 0.24f)
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp)
"""
if source.count(old) != 1:
    raise RuntimeError(f"HomeShortcut card style anchor count: {source.count(old)}")
source = source.replace(old, new, 1)

old = """                            color = PlumSoft,
                            shape = RoundedCornerShape(16.dp)
"""
new = """                            color = MaterialTheme.colorScheme.primary.copy(alpha = 0.13f),
                            shape = RoundedCornerShape(16.dp)
"""
if source.count(old) != 1:
    raise RuntimeError(f"Home shortcut icon tile anchor count: {source.count(old)}")
source = source.replace(old, new, 1)

old = """                        color = BerryPink,
                        style = MaterialTheme.typography.titleLarge,
"""
new = """                        color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.titleLarge,
"""
if source.count(old) != 1:
    raise RuntimeError(f"Home shortcut icon tint anchor count: {source.count(old)}")
source = source.replace(old, new, 1)

path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Home shortcut cards now use translucent berry-glass surfaces and outlined icon tiles.")
