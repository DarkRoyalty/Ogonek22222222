#!/usr/bin/env python3
"""Polish the YAGODKA NEXT Home and Settings destinations after the shared UI pass."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# Home is generated and wired with live VK data in prepare-yagodka.py.
# Never replace that screen here; this pass only polishes Settings.

settings_path = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
settings = root / settings_path
source = settings.read_text(encoding="utf-8")

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"Expected one {label} anchor in {settings_path}, found {count}")
    return text.replace(old, new, 1)

source = replace_once(
    source,
    "import androidx.compose.material3.Scaffold\n",
    "import androidx.compose.material3.Scaffold\n"
    "import androidx.compose.material3.Surface\n",
    "Surface import"
)
settings_header_anchor = """            item {
                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                OutlinedTextField(
"""
settings_header_replacement = """            item {
                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    Text(
                        text = "ТВОЯ ЯГОДКА",
                        color = Color(0xFFFF8EAC),
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                    )
                    Text(
                        text = "Настрой всё под себя",
                        color = MaterialTheme.colorScheme.onBackground,
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                    )
                    Text(
                        text = "Внешний вид, приватность и поведение приложения",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Surface(
                        modifier = Modifier.fillMaxWidth(),
                        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                        shape = MaterialTheme.shapes.large,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.48f)),
                        shadowElevation = 4.dp
                    ) {
                        Text(
                            text = "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ",
                            modifier = Modifier.padding(horizontal = 14.dp, vertical = 11.dp),
                            color = Color(0xFFFFB4C7),
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                        )
                    }
                }
                OutlinedTextField(
"""
if source.count(settings_header_anchor) == 1:
    source = source.replace(settings_header_anchor, settings_header_replacement, 1)
elif "ПЕРСОНАЛИЗАЦИЯ" not in source:
    raise RuntimeError(f"Expected existing settings intro or one insertion anchor in {settings_path}")
settings.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Home and Settings visual polish applied.")
