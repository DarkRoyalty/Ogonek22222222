#!/usr/bin/env python3
"""Yagodka NEXT media foundation: serialize already-uploaded VK attachments."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt"
source = path.read_text(encoding="utf-8")

marker = "// TODO: 05/05/2024, Danil Nikolaev: add attachments"
if source.count(marker) != 1:
    raise RuntimeError(f"MessagesRequest.kt: expected one attachment TODO marker, found {source.count(marker)}")

start = source.index(marker)
end = source.index("\n        }", start)
replacement = """attachments?.takeIf { it.isNotEmpty() }?.let { items ->
                this["attachment"] = items.joinToString(separator = ",") { attachment ->
                    attachment.toString()
                }
            }"""
source = source[:start] + replacement + source[end:]
path.write_text(source, encoding="utf-8")
print("Yagodka media attachment serialization foundation applied.")
