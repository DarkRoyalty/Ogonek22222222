#!/usr/bin/env python3
"""Apply one final YAGODKA NEXT Neon UI palette pass to every generated Compose screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# Exact legacy brand colors only. Semantic status colors and user content are untouched.
palette = {
    "0xFFF044B8": "0xFFFF4DB8",
    "0xFF9B2FAE": "0xFFB03AE0",
    "0xFFE843C5": "0xFFFF4DB8",
    "0xFFE3A6FF": "0xFFB8A8C2",
    "0xFF6724A8": "0xFFB03AE0",
    "0xFF121016": "0xFF0E0810",
    "0xFF1A1520": "0x08FFFFFF",
    "0xFF1E1B24": "0x08FFFFFF",
    "0xFF23202A": "0x08FFFFFF",
    "0xFFFF8CDC": "0x29FF8CDC",
    "0xFF170B29": "0xFF0E0810",
    "0xCCB84BFF": "0xCCFF4DB8",
    "0xFFB238F5": "0xFFB03AE0",
    "0xFFFF5BBE": "0xFFFF4DB8",
    "0xFF08050E": "0xFF0E0810",
    "0xFF140B1D": "0x08FFFFFF",
    "0xFF10091A": "0x08FFFFFF",
    "0xFF180F25": "0x08FFFFFF",
    "0xFF211431": "0x08FFFFFF",
    "0xFF24152F": "0x08FFFFFF",
    "0xFF2B1A3F": "0x12FFFFFF",
    "0xFF38234C": "0x12FFFFFF",
    "0xFFE0D0EF": "0xFFB8A8C2",
    "0xFF8E83A5": "0xFF7A6A85",
    "0xFFA463FF": "0xFFB03AE0",
    "0xFFFF35B8": "0xFFB03AE0",
    "0xFFC39BFF": "0xFFB8A8C2",
    "0xFFD8C2FF": "0xFFB8A8C2",
    "0xFF4A2398": "0xFF7A2BD9",
    "0xFF17131F": "0x08FFFFFF",
    "0xFF100D17": "0xFF0E0810",
    "0xFF080510": "0xFF0E0810",
    "0xFF110C1C": "0xFF0E0810",
    "0xFF1B1529": "0x08FFFFFF",
    "0xFF261D3A": "0x08FFFFFF",
    "0xFF8E3BFF": "0xFFB03AE0",
    "0xFFB77CFF": "0xFFB8A8C2",
    "0xFFB4A9C9": "0xFFC9B8DA",
    "0xFF6A2BD9": "0xFF7A2BD9",
    "0xFFA24DFF": "0xFFB03AE0",
    "0xFF292130": "0x08FFFFFF",
    "0xFFC7B5C9": "0xFFE0D0EF",
    "0xFF776477": "0xFFC84BFF",
    "0xFFE6537D": "0xFFFF4DB8",
    "0xFF986A8D": "0xFFE55BC8",
    "0xFF9B6251": "0xFFFF4DB8",
    "0xFF0C0813": "0xFF0E0810",
    "0xFFB58AFF": "0xFFFF4DB8",
    "0xFF3A2D57": "0xFFB03AE0",
    "0xFF4B233D": "0x08FFFFFF",
    "0xFF8C3E61": "0xFFB03AE0",
    "0xFF301D38": "0x08FFFFFF",
    "0xFFFFC2D5": "0xFFF6DDFF",
    "0x661A0718": "0x668A35FF",
    "0xF0170B19": "0xF20C0717",
    "0xFFFF8FC1": "0xFFFF4DB8",
    "0xFFFF83B8": "0xFFE55BC8",
    "0xFFFFB4D1": "0xFFB8A8C2",
    "0xFF45236F": "0xFF0E0810",
    "0x08FFFFFF": "0x08FFFFFF",
    "0xFFC9B6F0": "0xFFB8A8C2",
    "0x08FFFFFF": "0x08FFFFFF",
    "0xFFB9AECE": "0xFFE0D0EF",
    "0xFF1B1120": "0x08FFFFFF",
    "0x08FFFFFF": "0x08FFFFFF",
    "0xFF60445F": "0xFF7A2BD9",
    "0xE6211725": "0xE61B102B",
    "0xFFE7A6FF": "0xFFB8A8C2",
    "0x08FFFFFF": "0x08FFFFFF",
    "0x08FFFFFF": "0x08FFFFFF",
    "0xFFFF62C8": "0xFFC84BFF",
    "0xCCFF4FCB": "0xCCB84BFF",
    "0x99FF4FCB": "0x998D39B4",
    "0xFF351522": "0xFF1B0B20",
    "0xFF51283D": "0x08FFFFFF",
    "0xFFFFD9E3": "0xFFF6DDFF",
    "0xFFD6A6C5": "0xFFB8A8C2",
    "0xFF2D1A2A": "0x08FFFFFF",
    "0xFFF4D8EC": "0xFFF6DDFF",
    "0xFFE7B6A2": "0xFFE55BC8",
    "0xFF3B2119": "0xFF0E0810",
    "0xFFFFF1F5": "0xFFFFF5FF",
    "0xFF3A1020": "0x08FFFFFF",
    "0xFFF2DCEB": "0xFFF6DDFF",
    "0xFF321D30": "0x08FFFFFF",
    "0xFFFFF8FA": "0xFFFFF5FF",
    "0xFF241923": "0x08FFFFFF",
    "0xFFFFFBFC": "0xFFFFF5FF",
    "0xFFF4E8EF": "0xFFF6DDFF",
    "0xFF665563": "0xFFC9B8DA",
    "0xFF9A8795": "0xFFE0D0EF",
    "0xFFB9A5FF": "0xFFB8A8C2",
    "0xFFB7C2D4": "0xFFE0D0EF",
    "0xFF17181C": "0xFF0E0810",
    "0xFF222329": "0x08FFFFFF",
    "0xFF303139": "0x08FFFFFF",
    "0xFF555B6B": "0xFFC9B8DA",
    "0xFF697386": "0xFFE0D0EF",
    "0xFFF1F2F4": "0xFFFFF5FF",
    "0xFFE5E7EB": "0xFFF6DDFF",
    "0xFF20232A": "0x08FFFFFF",
    "0xFF5C626E": "0xFFC9B8DA",
    "0xFF9FA8DA": "0xFFB8A8C2",
    "0xFFB0BEC5": "0xFFE0D0EF",
    "0xFF15171E": "0xFF0E0810",
    "0xFF1D2029": "0x08FFFFFF",
    "0xFF292D38": "0x08FFFFFF",
    "0xFFF2F3F8": "0xFFFFF5FF",
    "0xFFB9BECC": "0xFFE0D0EF",
    "0xFF303F9F": "0xFF7A2BD9",
    "0xFF52618F": "0xFFB03AE0",
    "0xFFF7F8FC": "0xFFFFF5FF",
    "0xFFEAECF4": "0xFFF6DDFF",
    "0xFF20243A": "0x08FFFFFF",
    "0xFF62677D": "0xFFC9B8DA",
    "0xFF001B35": "0xFF1B0B29",
    "0xFF9CCAFF": "0xFFB8A8C2",
    "0xFF101722": "0xFF0E0810",
    "0xFF172231": "0x08FFFFFF",
    "0xFF26384B": "0x08FFFFFF",
    "0xFFF2F7FF": "0xFFFFF5FF",
    "0xFFB8C8DA": "0xFFE0D0EF",
    "0xFF0077FF": "0xFFB03AE0",
    "0xFF326DAA": "0xFF7A2BD9",
    "0xFFF4F8FD": "0xFFFFF5FF",
    "0xFFE7F0FA": "0xFFF6DDFF",
    "0xFF142235": "0x08FFFFFF",
    "0xFF52677E": "0xFFC9B8DA",
    "0xFF2B1020": "0xFF1B0B20",
    "0xFFD7B5E0": "0xFFB8A8C2",
    "0xFF151019": "0xFF0E0810",
    "0xFFFFF3F7": "0xFFFFF5FF",
    "0xFF2A1D2B": "0x08FFFFFF",
    "0xFF5B4A60": "0xFFB03AE0",
    "0xFFC33D68": "0xFFFF4DB8",
    "0xFF80528B": "0xFFB03AE0",
    "0xFFF5E8EE": "0xFFF6DDFF",
    "0xFF241720": "0x08FFFFFF",
    "0xFF75616D": "0xFFC9B8DA",
    "0xFFD8C4CE": "0xFFE0D0EF",
    "0x334DEBFF": "0x33FF5BBE",
    "0x997D3EAA": "0x998D39B4",
}

changed_files = 0
replacement_count = 0
seen_paths = set()
for base in (root,):
    for folder_name in ("app", "feature", "features", "core/ui", "core/designsystem"):
        folder = base / folder_name
        if not folder.exists():
            continue
        for path in folder.rglob("*.kt"):
            resolved = path.resolve()
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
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
design_system = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaDesignTokens.kt"
settings = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
home = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
bubble = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt"

# Give the live VK message bubble a real, subtle YAGODKA outline. Keep the
# original dynamic bubble fill and geometry; only add a theme-aware 1 dp stroke.
bubble_source = bubble.read_text(encoding="utf-8")
border_import = "import androidx.compose.foundation.border\n"
if border_import not in bubble_source:
    import_anchor = "import androidx.compose.foundation.background\n"
    if bubble_source.count(import_anchor) != 1:
        raise RuntimeError("MessageBubble.kt: foundation import anchor missing or ambiguous")
    bubble_source = bubble_source.replace(import_anchor, import_anchor + border_import, 1)

color_anchor = "    val colors = messageBubbleColors(isOut = isOut)\n"
color_replacement = color_anchor + """    val bubbleBorderColor = when {
        isOut -> Color(0xFFB8A8C2).copy(alpha = 0.30f)
        isSystemInDarkTheme() -> Color(0xFF0E0810).copy(alpha = 0.72f)
        else -> Color(0x08FFFFFF).copy(alpha = 0.22f)
    }
"""
if "val bubbleBorderColor = when {" not in bubble_source:
    if bubble_source.count(color_anchor) != 1:
        raise RuntimeError("MessageBubble.kt: bubble color anchor missing or ambiguous")
    bubble_source = bubble_source.replace(color_anchor, color_replacement, 1)

background_anchor = "                        .background(colors.container)\n"
border_replacement = background_anchor + """                        .then(Modifier.border(
                            width = 1.dp,
                            color = bubbleBorderColor,
                            shape = RoundedCornerShape(
                                topStart = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                topEnd = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                bottomStart = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else if (isOut) 24.dp else 4.dp,
                                bottomEnd = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else if (isOut) 4.dp else 24.dp
                            )
                        ))
"""
# Messages 2.0 already installs a theme-aware outline before this final pass.
# Preserve that outline instead of requiring the upstream background(colors.container) anchor.
if ".border(" not in bubble_source:
    if bubble_source.count(background_anchor) != 1:
        raise RuntimeError("MessageBubble.kt: bubble background anchor missing or ambiguous")
    bubble_source = bubble_source.replace(background_anchor, border_replacement, 1)

bubble.write_text(bubble_source, encoding="utf-8")
main_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
login = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt"
validation = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt"

required = {
    app_theme: ("YAGODKA NEXT NEON UI palette", "0xFFB03AE0", "0xFFFF4DB8", "0xFF0E0810"),
    design_system: ("object YagodkaDesignTokens", "object Colors", "object Spacing", "object Radius", "object Motion"),
    settings: ("SettingsReferencePalette", "SettingsSectionCard", "SettingsNavigationRow"),
    home: ("fun YagodkaHomeScreen(",),
    bubble: ("messageBubbleColors", "Brush.linearGradient", "0xFFFF4DB8", "0xFFB03AE0", "0xFF7A2BD9"),
    main_screen: ("Brush.radialGradient", "0x59BE288C", "0x26FF3CB4"),
}
# Login and validation belong to the retired Fast Messenger authentication flow.
# The canonical YAGODKA entry flow is validated by its own app-level checks.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if not canonical_entry.is_file():
    required[login] = ("YagodkaBerryMark(",)
    required[validation] = ("Подтверждение",)
missing = []
for path, markers in required.items():
    if not path.is_file():
        missing.append(f"missing generated screen: {path}")
        continue
    source = path.read_text(encoding="utf-8")
    absent = [marker for marker in markers if marker not in source]
    if absent:
        missing.append(f"{path.relative_to(root)}: " + ", ".join(absent))

if missing:
    raise RuntimeError("YAGODKA Neon UI palette pass failed:\n- " + "\n- ".join(missing))

legacy_hexes = ("121016", "1A1520", "1E1B24", "23202A", "1E1E1E", "E843C5", "9B2FAE", "FFFF8CDC")
legacy_hits = []
for folder_name in ("app", "feature", "features", "core/ui", "core/designsystem"):
    folder = root / folder_name
    if not folder.exists():
        continue
    for kotlin_file in folder.rglob("*.kt"):
        content = kotlin_file.read_text(encoding="utf-8")
        for legacy in legacy_hexes:
            if legacy.lower() in content.lower():
                legacy_hits.append(f"{kotlin_file.relative_to(root)} still contains {legacy}")
if legacy_hits:
    raise RuntimeError("Legacy YAGODKA palette remains in Compose sources:\\n- " + "\\n- ".join(legacy_hits))

print("YAGODKA Compose legacy-hex audit PASSED: 121016, 1A1520, 1E1B24, 23202A, E843C5, 9B2FAE and FFFF8CDC absent from generated Kotlin sources.")
print(
    "YAGODKA near-black neon glass UI applied across generated screens: "
    f"{changed_files} Kotlin files, {replacement_count} legacy palette values normalized."
)
