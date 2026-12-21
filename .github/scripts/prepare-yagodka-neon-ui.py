#!/usr/bin/env python3
"""Apply one final YAGODKA NEXT Neon UI palette pass to every generated Compose screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# Exact legacy brand colors only. Semantic status colors and user content are untouched.
palette = {
    "0xFFA463FF": "0xFFB238F5",
    "0xFFFF35B8": "0xFFB238F5",
    "0xFFC39BFF": "0xFFE3A6FF",
    "0xFFD8C2FF": "0xFFE3A6FF",
    "0xFF4A2398": "0xFF6724A8",
    "0xFF17131F": "0xFF120B1D",
    "0xFF100D17": "0xFF08050E",
    "0xFF080510": "0xFF08050E",
    "0xFF292130": "0xFF241633",
    "0xFFC7B5C9": "0xFFE0D0EF",
    "0xFF776477": "0xFFC84BFF",
    "0xFFE6537D": "0xFFFF4DB8",
    "0xFF986A8D": "0xFFE55BC8",
    "0xFF9B6251": "0xFFFF5BBE",
    "0xFF0C0813": "0xFF08050E",
    "0xFF1B1529": "0xFF1B102B",
    "0xFFB58AFF": "0xFFFF4DB8",
    "0xFF3A2D57": "0xFF5A2A7A",
    "0xFF4B233D": "0xFF210F32",
    "0xFF8C3E61": "0xFFB238F5",
    "0xFF301D38": "0xFF140B20",
    "0xFFFFC2D5": "0xFFF6DDFF",
    "0x661A0718": "0x668A35FF",
    "0xF0170B19": "0xF20C0717",
    "0xFFFF8FC1": "0xFFFF4DB8",
    "0xFFFF83B8": "0xFFE55BC8",
    "0xFFFFB4D1": "0xFFE3A6FF",
    "0xFF45236F": "0xFF6F1F72",
    "0xFF241A38": "0xFF1B102B",
    "0xFFC9B6F0": "0xFFE3A6FF",
    "0xFF241B29": "0xFF1B102B",
    "0xFFB9AECE": "0xFFE0D0EF",
    "0xFF1B1120": "0xFF140B1D",
    "0xFF35243A": "0xFF24152F",
    "0xFF60445F": "0xFF6724A8",
    "0xE6211725": "0xE61B102B",
    "0xFF4DEBFF": "0xFFFF5BBE",
    "0xFFBFFF72": "0xFFE3A6FF",
    "0xFF31D6B0": "0xFF8A35FF",
    "0xFF9BFFDF": "0xFFE3A6FF",
    "0xFF22AFA5": "0xFFB238F5",
    "0xFFE7A6FF": "0xFFE3A6FF",
    "0xFF120B1D": "0xFF140B1D",
    "0xFF241633": "0xFF24152F",
    "0xFFFF62C8": "0xFFC84BFF",
    "0xCCFF4FCB": "0xCCB84BFF",
    "0x99FF4FCB": "0x998D39B4",
    "0x334DEBFF": "0x33FF5BBE",
    "0x997D3EAA": "0x998D39B4",
}

changed_files = 0
replacement_count = 0
for folder_name in ("app", "feature", "features", "core/ui", "core/designsystem"):
    folder = root / folder_name
    if not folder.exists():
        continue
    for path in folder.rglob("*.kt"):
        source = path.read_text(encoding="utf-8")
        updated = source
        for old, new in palette.items():
            updated = updated.replace(old, new)
        if updated != source:
            path.write_text(updated, encoding="utf-8")
            changed_files += 1
            replacement_count += sum(source.count(old) for old in palette)

# The global palette must be the same in MaterialTheme and the adaptive design system.
app_theme = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt"
design_system = root / "core/designsystem/src/main/kotlin/dev/meloda/yagodka/designsystem/YagodkaDesignSystem.kt"
settings = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
home = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
bubble = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt"
main_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
login = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt"
validation = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt"

required = {
    app_theme: ("YAGODKA NEXT NEON UI palette", "0xFFB238F5", "0xFFFF5BBE", "0xFF08050E"),
    design_system: ("0xFFB238F5", "0xFFE3A6FF", "0xFF6724A8"),
    settings: ("0xFFFF4DB8", "0xFF08050E", "0xFF1B102B", "BorderStroke(1.dp, SettingsReferencePalette.Accent.copy(alpha = 0.62f))", "shadowElevation = 12.dp"),
    home: ("0xFFB238F5",),
    bubble: ("0xFF6F1F72", "0xFF1B102B", "0xFFE3A6FF"),
    main_screen: ("Canvas(modifier = Modifier.fillMaxSize())", "0x77FF2EAA", "0x668A35FF", "0x33FF5BBE"),
    login: ("YagodkaBerryMark(", "0xFFB238F5", "0xFFFF5BBE", "BorderStroke(1.dp, Color(0xCCB84BFF))"),
    validation: ("Подтверждение", "0xFF170B29", "BorderStroke(1.dp, Color(0xCCB84BFF))"),
}
missing = []
for path, markers in required.items():
    if not path.is_file():
        missing.append(f"missing generated screen: {path.relative_to(root)}")
        continue
    source = path.read_text(encoding="utf-8")
    absent = [marker for marker in markers if marker not in source]
    if absent:
        missing.append(f"{path.relative_to(root)}: " + ", ".join(absent))

if missing:
    raise RuntimeError("YAGODKA Neon UI palette pass failed:\n- " + "\n- ".join(missing))

print(
    "YAGODKA purple-pink Neon UI applied across generated screens: "
    f"{changed_files} Kotlin files, {replacement_count} legacy palette values normalized."
)
