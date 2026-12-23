#!/usr/bin/env python3
"""Replace the stock message options popup with a compact YAGODKA glass menu."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryDialogs.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

imports = [
    ("import androidx.compose.foundation.border\n", "import androidx.compose.foundation.clickable\n"),
    ("import androidx.compose.foundation.layout.Arrangement\n", "import androidx.compose.foundation.layout.Column\n"),
    ("import androidx.compose.foundation.layout.height\n", "import androidx.compose.foundation.layout.fillMaxWidth\n"),
    ("import androidx.compose.foundation.layout.heightIn\n", "import androidx.compose.foundation.layout.height\n"),
    ("import androidx.compose.foundation.layout.size\n", "import androidx.compose.foundation.layout.padding\n"),
    ("import androidx.compose.foundation.layout.widthIn\n", "import androidx.compose.foundation.layout.width\n"),
    ("import androidx.compose.foundation.rememberScrollState\n", "import androidx.compose.foundation.shape.RoundedCornerShape\n"),
    ("import androidx.compose.foundation.verticalScroll\n", "import androidx.compose.foundation.rememberScrollState\n"),
    ("import androidx.compose.material3.HorizontalDivider\n", "import androidx.compose.material3.DropdownMenuItem\n"),
    ("import androidx.compose.material3.Surface\n", "import androidx.compose.material3.Text\n"),
    ("import androidx.compose.ui.Alignment\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.ui.window.Dialog\n", "import androidx.compose.ui.unit.dp\n"),
]
for line, anchor in imports:
    if line not in source:
        if source.count(anchor) != 1:
            raise RuntimeError(f"{relative}: cannot add import {line.strip()}")
        source = source.replace(anchor, anchor + line, 1)

source = source.replace("import androidx.compose.material3.DropdownMenuItem\n", "")
start = source.find("    MaterialDialog(onDismissRequest = onDismissed) {", source.find("fun MessageOptionsDialog"))
end = source.find("\n}\n\n@Composable\nprivate fun MessageOptionItem", start)
if start < 0 or end < 0:
    raise RuntimeError(f"{relative}: message options dialog boundaries not found")

replacement = """    val panelShape = RoundedCornerShape(18.dp)
    val panelBackground = Color(0xFF17111D)

    Dialog(onDismissRequest = onDismissed) {
        Surface(
            modifier = Modifier
                .fillMaxWidth()
                .widthIn(max = 360.dp)
                .border(1.dp, Color(0x29FF8CDC), panelShape),
            shape = panelShape,
            color = panelBackground,
            tonalElevation = 0.dp,
            shadowElevation = 18.dp
        ) {
            Column(
                modifier = Modifier
                    .heightIn(max = 560.dp)
                    .verticalScroll(rememberScrollState())
                    .padding(vertical = 6.dp)
            ) {
                if (showReadPeers) {
                    var viewCount by remember {
                        mutableStateOf<Int?>(null)
                    }

                    LaunchedEffect(message.peerId, message.cmId) {
                        viewCount = messageReadPeersLoader.invoke(message.peerId, message.cmId)
                    }

                    MessageOptionItem(
                        title = viewCount?.let {
                            if (it == 0) "Нет просмотров" else "Просмотров: $it"
                        } ?: "Загрузка просмотров…",
                        iconResId = R.drawable.ic_visibility_round_24,
                        tintColor = Color(0xFFFF8CDC),
                        enabled = false,
                        showDivider = options.isNotEmpty(),
                        onClick = {}
                    )
                }

                messageOptions.forEachIndexed { index, (titleResId, iconResId, tintColor) ->
                    MessageOptionItem(
                        title = stringResource(titleResId),
                        iconResId = iconResId,
                        tintColor = if (tintColor == errorColor) Color(0xFFFF718D) else Color(0xFFFF8CDC),
                        showDivider = index < messageOptions.lastIndex,
                        onClick = {
                            onDismissed()
                            val pickedOption = options[index]
                            onItemPicked(
                                bundleOf(
                                    "option" to pickedOption,
                                    "messageId" to message.id,
                                    "cmId" to message.cmId
                                )
                            )
                        }
                    )
                }
            }
        }
    }"""

source = source[:start] + replacement + source[end:]

helper_start = source.find("@Composable\nprivate fun MessageOptionItem(")
helper_end = source.find("\n@Composable\nfun MessageDeleteDialog", helper_start)
if helper_start < 0 or helper_end < 0:
    raise RuntimeError(f"{relative}: MessageOptionItem helper boundaries not found")

helper = """@Composable
private fun MessageOptionItem(
    title: String,
    iconResId: Int,
    tintColor: Color,
    enabled: Boolean = true,
    showDivider: Boolean = true,
    onClick: () -> Unit
) {
    Column {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .height(48.dp)
                .clickable(enabled = enabled, onClick = onClick)
                .padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                painter = painterResource(iconResId),
                contentDescription = null,
                tint = tintColor,
                modifier = Modifier.size(20.dp)
            )
            Spacer(modifier = Modifier.width(14.dp))
            Text(
                text = title,
                modifier = Modifier.weight(1f),
                color = Color(0xFFF7EEF7),
                style = MaterialTheme.typography.bodyLarge
            )
        }

        if (showDivider) {
            HorizontalDivider(
                modifier = Modifier.padding(horizontal = 14.dp),
                thickness = 0.6.dp,
                color = Color(0x1FFFFFFF)
            )
        }
    }
}
"""
source = source[:helper_start] + helper + source[helper_end:]

# Fail fast if the stock menu or its default color-coupled layout returns.
if "DropdownMenuItem(" in source:
    raise RuntimeError(f"{relative}: stock DropdownMenuItem remains in message context menu")
if "Color(0x29FF8CDC)" not in source or "height(48.dp)" not in source:
    raise RuntimeError(f"{relative}: glass panel or 48dp action rows were not installed")
if '"messageId" to message.id' not in source or '"cmId" to message.cmId' not in source:
    raise RuntimeError(f"{relative}: existing message action payload was changed")

path.write_text(source, encoding="utf-8")
print("YAGODKA message context menu installed: opaque glass panel, separate icons/text, 48dp rows and existing actions preserved.")
