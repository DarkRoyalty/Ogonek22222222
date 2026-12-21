#!/usr/bin/env python3
"""Keep web-only actions in core YAGODKA screens from launching a browser.

Until dedicated in-app destinations exist, a tap receives local feedback rather
than leaving the client. The verifier runs immediately after this transform.
"""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
TARGETS = (
    ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", "YagodkaDiscoveryScreen"),
    ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", "YagodkaSystemsScreen"),
    ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", "YagodkaHomeScreen"),
)
START_ACTIVITY = re.compile(r"\b[A-Za-z_]\w*\s*\.\s*startActivity\s*\(")
FORBIDDEN = (
    re.compile(r"Intent\s*\(\s*Intent\.ACTION_VIEW"),
    re.compile(r"\bstartActivity\s*\("),
    re.compile(r"WebView\s*\("),
    re.compile(r"\.loadUrl\s*\("),
    re.compile(r"CustomTabsIntent"),
    re.compile(r"uriHandler\.openUri\s*\("),
    re.compile(r"LocalUriHandler"),
)


def matching_paren(source: str, opening: int) -> int:
    depth = 0
    quote = None
    escaped = False
    for index in range(opening, len(source)):
        char = source[index]
        if quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in ('"', "'"):
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index
    raise RuntimeError("Unclosed startActivity call in generated screen")


def add_local_context(source: str, function_name: str, relative: str) -> str:
    declaration = re.search(r"\bfun\s+" + re.escape(function_name) + r"\s*\(", source)
    if not declaration:
        raise RuntimeError(f"{relative}: {function_name} was not found")
    opening = source.find("(", declaration.start())
    closing = matching_paren(source, opening)
    body = source.find("{", closing)
    if body < 0:
        raise RuntimeError(f"{relative}: body for {function_name} was not found")
    if "yagodkaSafeContext" not in source[body + 1:body + 200]:
        source = (
            source[:body + 1]
            + "\n    val yagodkaSafeContext = androidx.compose.ui.platform.LocalContext.current"
            + source[body + 1:]
        )
    return source


def replace_external_launches(source: str) -> tuple[str, int]:
    count = 0
    while True:
        match = START_ACTIVITY.search(source)
        if not match:
            break
        opening = source.find("(", match.start())
        closing = matching_paren(source, opening)
        replacement = (
            'android.widget.Toast.makeText('
            'yagodkaSafeContext, '
            '"Внешний переход отключён: откройте соответствующий раздел Ягодки", '
            'android.widget.Toast.LENGTH_SHORT'
            ').show()'
        )
        source = source[:match.start()] + replacement + source[closing + 1:]
        count += 1
    return source, count


total = 0
for relative, function_name in TARGETS:
    path = ROOT / relative
    if not path.is_file():
        raise RuntimeError(f"Missing generated screen: {relative}")
    source = path.read_text(encoding="utf-8")
    source = add_local_context(source, function_name, relative)
    source, count = replace_external_launches(source)
    # Keep platform imports: some screens also use Uri for local validation
    # and may retain Intent types outside intercepted browser-launch calls.
    for pattern in FORBIDDEN:
        match = pattern.search(source)
        if match:
            line = source.count("\n", 0, match.start()) + 1
            raise RuntimeError(f"{relative}:{line}: external navigation remains ({pattern.pattern})")
    path.write_text(source, encoding="utf-8")
    total += count
    print(f"{relative}: replaced {count} external browser launch(es)")

print(f"YAGODKA browser guard applied; {total} external launch(es) intercepted.")
