#!/usr/bin/env python3
"""Polish Settings after the shared YAGODKA NEXT UI pass."""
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
    "import dev.meloda.fast.ui.components.YagodkaPanel\n",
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
                        color = MaterialTheme.colorScheme.primary,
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
                    YagodkaPanel(modifier = Modifier.fillMaxWidth()) {
                        Text(
                            text = "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                        )
                    }
                }
                OutlinedTextField(
"""
if source.count(settings_header_anchor) == 1:
    source = source.replace(settings_header_anchor, settings_header_replacement, 1)
else:
    # strict-ui runs immediately before this pass and inserts a compact intro.
    # Upgrade that exact intro into the shared YagodkaPanel composition.
    settings_strict_header_anchor = """                Text(
                    "ПЕРСОНАЛИЗАЦИЯ",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                    color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
                Text(
                    "Собери интерфейс под себя",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
                Text(
                    "Внешний вид, поведение, приватность и инструменты Ягодки.",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
"""
    settings_strict_header_replacement = """                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    Text(
                        text = "ТВОЯ ЯГОДКА",
                        color = MaterialTheme.colorScheme.primary,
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
                    YagodkaPanel(modifier = Modifier.fillMaxWidth()) {
                        Text(
                            text = "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                        )
                    }
                }
"""
    if source.count(settings_strict_header_anchor) != 1:
        raise RuntimeError(
            f"Expected one strict Settings intro to upgrade in {settings_path}, "
            f"found {source.count(settings_strict_header_anchor)}"
        )
    source = source.replace(settings_strict_header_anchor, settings_strict_header_replacement, 1)
settings.write_text(source, encoding="utf-8")
print("YAGODKA NEXT Settings screen now uses the shared component system.")
