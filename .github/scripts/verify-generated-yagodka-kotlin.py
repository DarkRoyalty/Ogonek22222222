#!/usr/bin/env python3
"""Fail early on malformed generated Settings and conversation-search Kotlin."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
settings_path = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
messages_path = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
settings = settings_path.read_text(encoding="utf-8")
messages = messages_path.read_text(encoding="utf-8")

if not settings.startswith("package dev.meloda.fast.settings.presentation\n"):
    raise SystemExit("SettingsScreen.kt: package declaration is malformed")
if "\\nimport " in settings:
    raise SystemExit("SettingsScreen.kt: escaped newline remains before an import")
if len(re.findall(r"^import ", settings, re.M)) < 20:
    raise SystemExit("SettingsScreen.kt: imports appear to have been collapsed")

for token in (
    "var searchVisible by",
    "var messageSearchQuery by",
    "val filteredUiMessages =",
    "val searchResultCount =",
):
    count = messages.count(token)
    if count != 1:
        raise SystemExit(f"MessagesHistoryScreen.kt: expected one {token!r}, found {count}")

for name in ("uiMessages", "filteredUiMessages", "messages"):
    if re.search(rf"\b{name}\s*\.\s*(?:filter|filterIsInstance|indexOfFirst|sortedBy)\b", messages):
        raise SystemExit(f"MessagesHistoryScreen.kt: {name} is an ImmutableList wrapper; use .values before collection operations")

if messages.count("onSearchClicked =") != 1:
    raise SystemExit("MessagesHistoryScreen.kt: duplicate or missing onSearchClicked argument")
if messages.count("onChatMenuAction =") != 1:
    raise SystemExit("MessagesHistoryScreen.kt: duplicate or missing onChatMenuAction argument")

print("Generated Settings and conversation-search Kotlin contracts are consistent.")
