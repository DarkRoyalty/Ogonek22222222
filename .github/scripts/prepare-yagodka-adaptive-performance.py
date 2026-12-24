#!/usr/bin/env python3
"""YAGODKA NEXT responsive glass surfaces, safe insets and chat performance pass."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def ensure_import(path: Path, line: str) -> str:
    source = path.read_text(encoding="utf-8")
    if line in source:
        return source
    first_import = source.find("\nimport ")
    if first_import >= 0:
        insert_at = first_import + 1
        return source[:insert_at] + line + "\n" + source[insert_at:]
    package_end = source.find("\n")
    return source[:package_end + 1] + "\n" + line + source[package_end + 1:]


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{path}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def call_end(source: str, open_paren: int) -> int:
    depth = 0
    i = open_paren
    quote = None
    triple = False
    escaped = False
    line_comment = False
    block_comment = False
    while i < len(source):
        ch = source[i]
        nxt = source[i:i + 2]
        if line_comment:
            if ch == "\n":
                line_comment = False
            i += 1
            continue
        if block_comment:
            if nxt == "*/":
                block_comment = False
                i += 2
            else:
                i += 1
            continue
        if quote:
            if triple:
                if source[i:i + 3] == '"""':
                    quote = None
                    triple = False
                    i += 3
                    continue
            elif escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            i += 1
            continue
        if nxt == "//":
            line_comment = True
            i += 2
            continue
        if nxt == "/*":
            block_comment = True
            i += 2
            continue
        if source[i:i + 3] == '"""':
            quote = '"'
            triple = True
            i += 3
            continue
        if ch in ('"', "'"):
            quote = ch
            i += 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise RuntimeError("Unclosed Scaffold call while applying translucent surfaces")


def has_top_level_container_color(source: str, open_paren: int, end: int) -> bool:
    depth = 1
    braces = 0
    brackets = 0
    i = open_paren + 1
    quote = None
    triple = False
    escaped = False
    line_comment = False
    block_comment = False
    while i < end:
        ch = source[i]
        nxt = source[i:i + 2]
        if line_comment:
            if ch == "\n":
                line_comment = False
            i += 1
            continue
        if block_comment:
            if nxt == "*/":
                block_comment = False
                i += 2
            else:
                i += 1
            continue
        if quote:
            if triple:
                if source[i:i + 3] == '"""':
                    quote = None
                    triple = False
                    i += 3
                    continue
            elif escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            i += 1
            continue
        if nxt == "//":
            line_comment = True
            i += 2
            continue
        if nxt == "/*":
            block_comment = True
            i += 2
            continue
        if source[i:i + 3] == '"""':
            quote = '"'
            triple = True
            i += 3
            continue
        if ch in ('"', "'"):
            quote = ch
            i += 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "{":
            braces += 1
        elif ch == "}":
            braces -= 1
        elif ch == "[":
            brackets += 1
        elif ch == "]":
            brackets -= 1
        if depth == 1 and braces == 0 and brackets == 0 and source.startswith("containerColor", i):
            after = i + len("containerColor")
            if re.match(r"\s*=", source[after:end]):
                return True
        i += 1
    return False


def apply_translucent_scaffolds() -> int:
    changed = 0
    for path in root.rglob("*.kt"):
        source = path.read_text(encoding="utf-8")
        original_source = source
        source = source.replace(
            "containerColor = MaterialTheme.colorScheme.background,",
            "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.74f),"
        ).replace(
            "containerColor = MaterialTheme.colorScheme.surface,",
            "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f),"
        )
        if "import androidx.compose.material3.Scaffold" not in source:
            if source != original_source:
                path.write_text(source, encoding="utf-8")
            continue
        if "MaterialTheme" not in source:
            source = ensure_import(path, "import androidx.compose.material3.MaterialTheme")
        cursor = 0
        while True:
            start = source.find("Scaffold(", cursor)
            if start < 0:
                break
            open_paren = start + len("Scaffold")
            end = call_end(source, open_paren)
            call = source[start:end + 1]
            if not has_top_level_container_color(source, open_paren, end):
                insert_at = open_paren + 1
                source = (
                    source[:insert_at]
                    + "\n        containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.74f),"
                    + source[insert_at:]
                )
                cursor = insert_at + 100
                changed += 1
            else:
                cursor = end + 1
        if changed:
            path.write_text(source, encoding="utf-8")
    return changed


# A real app-wide branded backdrop sits below every destination in the retired shell.
root_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
if root_screen.is_file():
    root_source = root_screen.read_text(encoding="utf-8")
    for import_line in (
        "import androidx.compose.foundation.background",
        "import androidx.compose.ui.graphics.Brush",
        "import androidx.compose.ui.graphics.Color",
    ):
        root_source = ensure_import(root_screen, import_line)
        root_screen.write_text(root_source, encoding="utf-8")
    root_source = root_screen.read_text(encoding="utf-8")
    root_anchor = "Box(modifier = Modifier.fillMaxSize()) {"
    root_replacement = """Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .background(
                                Brush.linearGradient(
                                    colors = if (themeConfig.darkMode) {
                                        listOf(
                                            Color(0xFF17111F),
                                            Color(0xFF38243D),
                                            Color(0xFF542B45),
                                            Color(0xFF211827)
                                        )
                                    } else {
                                        listOf(
                                            Color(0xFFFFE7F0),
                                            Color(0xFFF2E6F5),
                                            Color(0xFFFFF0E8),
                                            Color(0xFFF8EAF2)
                                        )
                                    }
                                )
                            )
                    ) {"""
    if root_source.count(root_anchor) == 1:
        root_source = root_source.replace(root_anchor, root_replacement, 1)
    elif ".background(\\n                                Brush.linearGradient(" not in root_source:
        raise RuntimeError("RootScreen: expected one root NavHost Box for the global Yagodka backdrop")
    root_screen.write_text(root_source, encoding="utf-8")

    # Use the actual app window bounds (not physical display pixels) for adaptive size classes.
    root_source = root_screen.read_text(encoding="utf-8")
    root_source = ensure_import(root_screen, "import androidx.compose.ui.platform.LocalConfiguration")
    root_source = root_screen.read_text(encoding="utf-8")
    if "val configuration = androidx.compose.ui.platform.LocalConfiguration.current" not in root_source:
        anchor = "    val deviceWidthDp = remember(true) {"
        if root_source.count(anchor) != 1:
            raise RuntimeError("RootScreen: window-size calculation anchor not found")
        root_source = root_source.replace(anchor, "    val configuration = androidx.compose.ui.platform.LocalConfiguration.current\\n\\n" + anchor, 1)
    root_source = root_source.replace(
        "val deviceWidthDp = remember(true) {\\n        resources.displayMetrics.widthPixels.pxToDp()\\n    }",
        "val deviceWidthDp = remember(configuration.screenWidthDp) {\\n        configuration.screenWidthDp.toFloat()\\n    }"
    )
    root_source = root_source.replace(
        "val deviceHeightDp = remember(true) {\\n        resources.displayMetrics.heightPixels.pxToDp()\\n    }",
        "val deviceHeightDp = remember(configuration.screenHeightDp) {\\n        configuration.screenHeightDp.toFloat()\\n    }"
    )
    root_screen.write_text(root_source, encoding="utf-8")
else:
    print("Skipping obsolete Fast Messenger RootScreen backdrop and adaptive-size patches.")

# Keep the background visible through all Material 3 screen scaffolds.
scaffold_count = apply_translucent_scaffolds()
print(f"Yagodka surfaces: {scaffold_count} Scaffold containers made translucent.")

# Safe drawing insets include status/navigation bars and display cutouts.
for relative in (
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if relative.endswith("SettingsScreen.kt"):
        source = source.replace(
            "alpha = if (themeConfig.enableBlur) 0f else 1f",
            "alpha = if (themeConfig.enableBlur) 0f else 0.82f"
        )
    if "WindowInsets.statusBars" in source:
        source = source.replace("WindowInsets.statusBars", "WindowInsets.safeDrawing")
        source = source.replace(
            "import androidx.compose.foundation.layout.statusBars\n",
            "import androidx.compose.foundation.layout.safeDrawing\n"
        )
        if "import androidx.compose.foundation.layout.safeDrawing\n" not in source:
            source = ensure_import(path, "import androidx.compose.foundation.layout.safeDrawing")
        path.write_text(source, encoding="utf-8")

# Settings rows must occupy the available width; large headings were forcing narrow labels to wrap.
settings_items = (
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/item/ListItem.kt",
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/item/SwitchItem.kt",
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/item/TitleTextItem.kt",
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/item/TextFieldItem.kt",
)
for relative in settings_items:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if relative.endswith("SwitchItem.kt"):
        source = ensure_import(path, "import androidx.compose.foundation.layout.fillMaxWidth")
    source = source.replace("style = MaterialTheme.typography.headlineSmall,", "style = MaterialTheme.typography.titleMedium,")
    source = source.replace("style = MaterialTheme.typography.bodyMedium,", "style = MaterialTheme.typography.bodySmall,")
    source = source.replace("overflow = TextOverflow.Ellipsis,", "overflow = TextOverflow.Ellipsis,\n                        softWrap = true,")
    if relative.endswith("SwitchItem.kt"):
        source = source.replace(".fillMaxSize()", ".fillMaxWidth()", 1)
    path.write_text(source, encoding="utf-8")

# Conversation rows: memoize avatar resolution and annotated previews instead of rebuilding on every recomposition.
convo_path = root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
convo_source = convo_path.read_text(encoding="utf-8")
convo_source = convo_source.replace(
    """    val bottomStartCornerRadius by animateDpAsState(
        targetValue = if (convo.isExpanded) 10.dp else 34.dp,
        label = "bottomStartCornerRadius"
    )
""",
    """    val bottomStartCornerRadius = if (convo.isExpanded) 10.dp else 34.dp
"""
)
convo_source = convo_source.replace(
    "                        val avatarImage = convo.avatar?.getImage()\n",
    ""
)
convo_source = convo_source.replace(
    "                    } else {\n                        if (avatarImage is Painter) {",
    "                    } else {\n                        val avatarImage = convo.avatar?.getImage()\n                        if (avatarImage is Painter) {"
)
if "val avatarImage = remember(convo.avatar)" not in convo_source:
    anchor = "    val hapticFeedback = LocalHapticFeedback.current\n"
    preview = """    val hapticFeedback = LocalHapticFeedback.current
    val previewPrimary = MaterialTheme.colorScheme.primary
    val previewText = remember(
        convo.message.text,
        convo.message.spanStyles,
        convo.message.paragraphStyles,
        previewPrimary
    ) {
        AnnotatedString.Builder(convo.message.text).apply {
            convo.message.spanStyles.forEach { spanStyleRange ->
                val updatedSpanStyle =
                    if (spanStyleRange.item.color == Color.Red) {
                        spanStyleRange.item.copy(color = previewPrimary)
                    } else {
                        spanStyleRange.item
                    }
                addStyle(updatedSpanStyle, spanStyleRange.start, spanStyleRange.end)
            }
            convo.message.paragraphStyles.forEach { style ->
                addStyle(style.item, style.start, style.end)
            }
        }.toAnnotatedString()
    }
"""
    if convo_source.count(anchor) != 1:
        raise RuntimeError("ConvoItem: haptic-feedback anchor missing")
    convo_source = convo_source.replace(anchor, preview, 1)
pattern = re.compile(
    r"text = kotlin\.run \{\s*val builder =\s*AnnotatedString\.Builder\(convo\.message\.text\).*?builder\.toAnnotatedString\(\)\s*\},",
    re.DOTALL
)
convo_source, replaced = pattern.subn("text = previewText,", convo_source, count=1)
if replaced != 1:
    raise RuntimeError("ConvoItem: annotated preview builder block not found exactly once")
convo_path.write_text(convo_source, encoding="utf-8")

# Each visible message previously created two extra coroutine collectors just to detect swipe-to-reply.
messages_path = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt"
messages_source = messages_path.read_text(encoding="utf-8")
messages_source = messages_source.replace(
    "import kotlinx.coroutines.flow.distinctUntilChanged\n",
    ""
).replace(
    "import androidx.compose.runtime.snapshotFlow\n",
    ""
)
messages_source = messages_source.replace(
    "                    var offsetDistinct by remember { mutableFloatStateOf(0f) }\n",
    ""
)
messages_source = messages_source.replace(
    "                    val offsetAnimatable = remember { Animatable(0f) }\n",
    "                    val offsetAnimatable = remember { Animatable(0f) }\n"
    "                    var replyThresholdReached by remember(item.cmId) { mutableStateOf(false) }\n"
)
old_collectors = """                    LaunchedEffect(Unit) {
                        snapshotFlow { offsetX.minus(5f).coerceIn(-100f, 0f) }
                            .distinctUntilChanged()
                            .collect { offsetDistinct = it }
                    }

                    LaunchedEffect(offsetDistinct) {
                        if (offsetDistinct == -100f && AppSettings.General.enableHaptic) {
                            view.performHapticFeedback(HapticFeedbackConstantsCompat.CONTEXT_CLICK)
                        }
                    }

"""
if messages_source.count(old_collectors) != 1:
    raise RuntimeError("MessagesList: per-message swipe collector block not found exactly once")
messages_source = messages_source.replace(old_collectors, "", 1)
old_drag = """                                                onHorizontalDrag = { change, dragAmount ->
                                                    change.consume()
                                                    offsetX =
                                                        (offsetX + dragAmount).coerceIn(-100f, 0f)
                                                }
"""
new_drag = """                                                onHorizontalDrag = { change, dragAmount ->
                                                    change.consume()
                                                    val nextOffset = (offsetX + dragAmount).coerceIn(-100f, 0f)
                                                    val crossedReplyThreshold = nextOffset <= -95f
                                                    if (crossedReplyThreshold && !replyThresholdReached &&
                                                        AppSettings.General.enableHaptic
                                                    ) {
                                                        view.performHapticFeedback(HapticFeedbackConstantsCompat.CONTEXT_CLICK)
                                                    }
                                                    replyThresholdReached = crossedReplyThreshold
                                                    offsetX = nextOffset
                                                }
"""
if messages_source.count(old_drag) != 1:
    raise RuntimeError("MessagesList: horizontal drag handler anchor not found")
messages_source = messages_source.replace(old_drag, new_drag, 1)
messages_source = messages_source.replace(
    "                                                onDragCancel = {\n",
    "                                                onDragCancel = {\n                                                    replyThresholdReached = false\n",
    1
)
messages_source = messages_source.replace(
    "                                                onDragEnd = {\n",
    "                                                onDragEnd = {\n                                                    replyThresholdReached = false\n",
    1
)
messages_path.write_text(messages_source, encoding="utf-8")

print("YAGODKA NEXT adaptive visual/performance pass applied.")
