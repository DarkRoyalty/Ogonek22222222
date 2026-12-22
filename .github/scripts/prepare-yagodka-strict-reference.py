#!/usr/bin/env python3
"""Apply the strict YAGODKA NEXT profile/feed/chat visual reference after all generators."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def edit(relative: str, transform) -> None:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Strict reference source missing: {relative}")
    source = path.read_text(encoding="utf-8")
    updated = transform(source)
    if updated != source:
        path.write_text(updated, encoding="utf-8")


def add_import(source: str, line: str, anchor: str) -> str:
    if line in source:
        return source
    if source.count(anchor) != 1:
        raise RuntimeError(f"Strict reference import anchor missing: {anchor.strip()}")
    return source.replace(anchor, anchor + line, 1)


# The live profile gets the reference's short gradient banner and overlapping
# centered avatar. The name and photo continue to come from the VK account.
profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"


def profile_pass(source: str) -> str:
    source = source.replace("Color(0x66FF83B8)", "Color(0x336E6A78)")
    source = source.replace("Color(0x55FF83B8)", "Color(0x336E6A78)")
    return source


# Convos: functional Recents / Favorites / Groups filters, not decorative tabs.
convos = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"


def convos_pass(source: str) -> str:
    for line, anchor in (
        ("import androidx.compose.foundation.background\n", "import androidx.compose.foundation.layout.Column\n"),
        ("import androidx.compose.foundation.clickable\n", "import androidx.compose.foundation.background\n"),
        ("import androidx.compose.foundation.layout.Row\n", "import androidx.compose.foundation.layout.Column\n"),
        ("import androidx.compose.foundation.layout.Box\n", "import androidx.compose.foundation.layout.Column\n"),
        ("import androidx.compose.foundation.shape.RoundedCornerShape\n", "import androidx.compose.foundation.layout.Row\n"),
        ("import androidx.compose.foundation.shape.GenericShape\n", "import androidx.compose.foundation.shape.RoundedCornerShape\n"),
        ("import androidx.compose.ui.draw.clip\n", "import androidx.compose.ui.Modifier\n"),
        ("import androidx.compose.ui.graphics.Color\n", "import androidx.compose.ui.Modifier\n"),
        ("import androidx.compose.ui.graphics.Brush\n", "import androidx.compose.ui.graphics.Color\n"),
    ):
        source = add_import(source, line, anchor)

    state_anchor = """    var dropDownMenuExpanded by remember {
        mutableStateOf(false)
    }
"""
    state_new = state_anchor + """
    var selectedChatTab by remember { mutableStateOf(0) }
    val filteredConvos = remember(screenState.convos, selectedChatTab) {
        val all = screenState.convos.values
        when (selectedChatTab) {
            1 -> all.filter { it.isPinned }
            2 -> all.filter { it.peerType.isGroup() || it.peerType.isChat() }
            else -> all
        }
    }
    val visibleConvos = remember(filteredConvos) {
        buildImmutableList { filteredConvos.forEach { add(it) } }
    }

    val selectedTabShape = remember {
        GenericShape { size, _ ->
            val w = size.width
            val h = size.height
            moveTo(0f, h)
            lineTo(0f, h * 0.38f)
            cubicTo(0f, 0f, w * 0.12f, 0f, w * 0.22f, h * 0.24f)
            cubicTo(w * 0.32f, h * 0.48f, w * 0.37f, h * 0.66f, w * 0.50f, h * 0.66f)
            cubicTo(w * 0.63f, h * 0.66f, w * 0.68f, h * 0.48f, w * 0.78f, h * 0.24f)
            cubicTo(w * 0.88f, 0f, w, 0f, w, h * 0.38f)
            lineTo(w, h)
            close()
        }
    }
"""
    if "var selectedChatTab by remember" not in source:
        if source.count(state_anchor) != 1:
            raise RuntimeError("Convos dropdown state anchor missing")
        source = source.replace(state_anchor, state_new, 1)

    topbar_anchor = """        topBar = {
            Column(modifier = Modifier.fillMaxWidth()) {
"""
    topbar_new = """        topBar = {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(
                        Brush.verticalGradient(
                            listOf(
                                Color(0xFFE44BC6),
                                Color(0xFFB93BB5),
                                Color(0xFF1A1520)
                            )
                        )
                    )
            ) {
"""
    if source.count(topbar_anchor) == 1:
        source = source.replace(topbar_anchor, topbar_new, 1)
    elif "Color(0xFFE44BC6)" not in source:
        raise RuntimeError("Convos top bar container anchor missing")

    old_colors = """                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = toolbarContainerColor.copy(
                            alpha = if (currentTheme.enableBlur) toolbarColorAlpha else 1f
                        )
                    ),
"""
    new_colors = """                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = Color.Transparent,
                        titleContentColor = Color.White,
                        navigationIconContentColor = Color.White,
                        actionIconContentColor = Color.White
                    ),
"""
    if old_colors in source:
        source = source.replace(old_colors, new_colors, 1)
    elif "containerColor = Color.Transparent" not in source:
        raise RuntimeError("Convos transparent app bar anchor missing")

    tab_anchor = """
                val showHorizontalProgressBar by remember(screenState) {
"""
    tab_block = """
                if (!isArchive) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(start = 16.dp, end = 16.dp, top = 2.dp, bottom = 8.dp),
                        horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(6.dp),
                        verticalAlignment = Alignment.Bottom
                    ) {
                        listOf("Recents", "Favorites", "Groups").forEachIndexed { index, label ->
                            Box(
                                modifier = Modifier
                                    .weight(1f)
                                    .clip(if (selectedChatTab == index) selectedTabShape else RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp))
                                    .background(
                                        if (selectedChatTab == index) Color(0xFF121016)
                                        else Color.White.copy(alpha = 0.10f)
                                    )
                                    .clickable { selectedChatTab = index }
                                    .padding(vertical = 13.dp),
                                contentAlignment = Alignment.Center
                            ) {
                                Text(
                                    text = label,
                                    color = if (selectedChatTab == index) Color.White
                                    else Color.White.copy(alpha = 0.76f),
                                    style = MaterialTheme.typography.labelLarge,
                                    fontWeight = if (selectedChatTab == index) androidx.compose.ui.text.font.FontWeight.Bold
                                    else androidx.compose.ui.text.font.FontWeight.Medium
                                )
                            }
                        }
                    }
                }

                val showHorizontalProgressBar by remember(screenState) {
"""
    if "listOf(\"Recents\", \"Favorites\", \"Groups\")" not in source:
        if source.count(tab_anchor) != 1:
            raise RuntimeError("Convos tab insertion anchor missing")
        source = source.replace(tab_anchor, tab_block, 1)

    source = source.replace("convos = screenState.convos,", "convos = if (isArchive) screenState.convos else visibleConvos,", 1)
    source = source.replace("if (screenState.convos.isEmpty()) {", "if ((if (isArchive) screenState.convos else visibleConvos).isEmpty()) {", 1)
    return source


edit(profile, profile_pass)
edit(convos, convos_pass)

# Keep the list surface on the exact charcoal-plum base beneath the gradient tabs.
# The shared application shell still owns the global bottom navigation.
print("Strict YAGODKA reference applied: live VK profile composition and functional chat filters.")
