#!/usr/bin/env python3
"""Integrate the standalone Voice Studio panel into the Yagodka Tools hub."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
source = screen.read_text(encoding="utf-8")

import_anchor = "import dev.meloda.fast.yagodka.privacy.YagodkaPrivacyCenter\n"
import_value = import_anchor + "import dev.meloda.yagodka.voice.VoiceStudioPanel\n"
if "import dev.meloda.yagodka.voice.VoiceStudioPanel" not in source:
    if source.count(import_anchor) != 1:
        raise RuntimeError("Voice Studio import anchor not found uniquely")
    source = source.replace(import_anchor, import_value, 1)

card_anchor = '''        item {
            Surface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
'''
card_value = '''        item {
            HubCard("Voice Studio", "Запись в Opus, профили обработки, библиотека, импорт и экспорт аудио.") {
                VoiceStudioPanel()
            }
        }
        item {
            Surface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
'''
if "HubCard(\"Voice Studio\"" not in source:
    if source.count(card_anchor) != 1:
        raise RuntimeError("Voice Studio card insertion anchor not found uniquely")
    source = source.replace(card_anchor, card_value, 1)

screen.write_text(source, encoding="utf-8")
print("Voice Studio integrated into the Yagodka Tools hub.")
