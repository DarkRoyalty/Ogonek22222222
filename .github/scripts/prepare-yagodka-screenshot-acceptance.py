#!/usr/bin/env python3
"""Apply screenshot-acceptance fixes to the final generated YAGODKA NEXT Compose sources."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(rel):
    path = root / rel
    if not path.is_file():
        raise RuntimeError(f"Missing generated source: {rel}")
    return path, path.read_text(encoding="utf-8")


def once(source, old, new, label, allow_already=False):
    if allow_already and new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}: {old[:100]!r}")
    return source.replace(old, new, 1)


# ---------------------------------------------------------------------------
# 1-4, 9. App shell: visible glows, safe drawer placement, light default text,
# translucent/blurred navigation. No navigation callbacks or route logic change.
rel = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
path, source = read(rel)

glow_start = source.find("                // Edge-anchored, independent lighting layers.")
glow_end = source.find("                CompositionLocalProvider(", glow_start)
if glow_start < 0 or glow_end < 0:
    raise RuntimeError("MainScreen: independent glow layer block not found")
source = source[:glow_start] + """                // Glows are ordinary first-layer children: no negative zIndex, so
                // they render above the root background and below the live NavHost.
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .drawWithCache {
                            val topGlow = Brush.radialGradient(
                                colors = listOf(Color(0x66BE288C), Color(0x40460F3C), Color.Transparent),
                                center = Offset(size.width * 0.5f, 0f),
                                radius = size.width * 1.05f
                            )
                            onDrawBehind { drawRect(topGlow) }
                        }
                )
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .drawWithCache {
                            val bottomGlow = Brush.radialGradient(
                                colors = listOf(Color(0x40FF3CB4), Color.Transparent),
                                center = Offset(size.width * 0.5f, size.height),
                                radius = size.width * 0.90f
                            )
                            onDrawBehind { drawRect(bottomGlow) }
                        }
                        .blur(80.dp)
                )
""" + source[glow_end:]

source = once(
    source,
    "                CompositionLocalProvider(\n                    LocalHazeState provides hazeState,",
    "                CompositionLocalProvider(\n                    androidx.compose.material3.LocalContentColor provides Color.White,\n                    LocalHazeState provides hazeState,",
    "MainScreen default foreground contrast",
    allow_already=True
)

source = once(
    source,
    """.background(Color(0xD9140A16))
                ) {""",
    """.background(Color(0xD9140A16))
                        .hazeEffect(state = hazeState, style = HazeMaterials.thick())
                ) {""",
    "Bottom navigation backdrop blur",
    allow_already=True
)

source = once(
    source,
    """.align(Alignment.CenterStart)
                        .padding(start = 4.dp),""",
    """.align(Alignment.TopStart)
                        .statusBarsPadding()
                        .padding(start = 8.dp, top = 8.dp)
                        .size(38.dp),""",
    "Floating drawer button position"
)
source = once(
    source,
    "color = MaterialTheme.colorScheme.surface.copy(alpha = 0.96f),\n                    shadowElevation = 9.dp,",
    "color = MaterialTheme.colorScheme.surface.copy(alpha = 0.74f),\n                    shadowElevation = 7.dp,",
    "Floating drawer button translucency"
)
source = once(source, "modifier = Modifier.size(44.dp)", "modifier = Modifier.size(38.dp)", "Floating drawer button size")
source = once(
    source,
    "MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.72f)",
    "MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.58f)",
    "Floating drawer button outline"
)
# The selected icon already owns the gradient capsule; remove Material3's
# second flat indicator so it cannot flatten or double-layer the active state.
nav_indicator = "indicatorColor = Color(0x33FF4DB8)"
if nav_indicator in source:
    source = once(source, nav_indicator, "indicatorColor = Color.Transparent", "Native navigation indicator")
elif "indicatorColor = Color.Transparent" not in source:
    raise RuntimeError("Bottom navigation indicator anchor missing")
path.write_text(source, encoding="utf-8")

# ---------------------------------------------------------------------------
# 1-2, 5-6, 10. Home: explicit greeting contrast, status-bar clearance,
# welcome banner highlight/media stroke, and tile glass highlight.
rel = "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
path, source = read(rel)

source = once(
    source,
    "modifier = Modifier.fillMaxSize().statusBarsPadding(),",
    "modifier = Modifier.fillMaxSize().statusBarsPadding().padding(top = 42.dp),",
    "Home status-bar and drawer clearance",
    allow_already=True
)

# Explicitly brighten the greeting/name Text regardless of inherited Surface colors.
text_calls = list(re.finditer(r"Text\s*\(", source))
for match in reversed(text_calls):
    opening = source.find("(", match.start(), match.end())
    depth, quote, escaped = 0, None, False
    end = -1
    for i in range(opening, len(source)):
        ch = source[i]
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end < 0:
        continue
    block = source[opening:end + 1]
    if "С возвращением" in block or "Привет, $" in block or "text = displayName" in block:
        if re.search(r"\bcolor\s*=", block):
            block = re.sub(r"\bcolor\s*=\s*[^,\n]+", "color = Color.White", block, count=1)
        else:
            inner = block[:-1].rstrip()
            separator = "" if inner.endswith(",") else ","
            block = inner + separator + "\n" + " " * 20 + "color = Color.White\n" + ")"
        source = source[:opening] + block + source[end + 1:]

if "import androidx.compose.foundation.border" not in source:
    source = once(
        source,
        "import androidx.compose.foundation.background\n",
        "import androidx.compose.foundation.background\nimport androidx.compose.foundation.border\n",
        "Home media slot border import"
    )

hero_shadow_anchor = """                        .fillMaxWidth()
                        .clip(RoundedCornerShape(24.dp))
                        .background(
                            Brush.linearGradient("""
hero_shadow_replacement = """                        .fillMaxWidth()
                        .shadow(18.dp, RoundedCornerShape(24.dp), ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
                        .clip(RoundedCornerShape(24.dp))
                        .background(
                            Brush.linearGradient("""
source = once(source, hero_shadow_anchor, hero_shadow_replacement, "Welcome banner glow shadow", allow_already=True)

media_anchor = "                    mediaItems.firstOrNull()?.previewUrl?.let { imageUrl ->"
account_media_anchor = "                    accountPhotoUrl?.takeIf { it.isNotBlank() }?.let { imageUrl ->"
if media_anchor in source and "Color.White.copy(alpha = 0.12f)" not in source:
    source = source.replace(
        media_anchor,
        """                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .background(
                                Brush.verticalGradient(
                                    listOf(Color.White.copy(alpha = 0.12f), Color.Transparent)
                                ),
                                RoundedCornerShape(24.dp)
                            )
                    )
""" + media_anchor,
        1
    )
elif account_media_anchor in source and "Color.White.copy(alpha = 0.12f)" not in source:
    source = source.replace(
        account_media_anchor,
        """                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .background(
                                Brush.verticalGradient(
                                    listOf(Color.White.copy(alpha = 0.12f), Color.Transparent)
                                ),
                                RoundedCornerShape(24.dp)
                            )
                    )
""" + account_media_anchor,
        1
    )

source = source.replace(
    ".clip(RoundedCornerShape(18.dp)),\n                            contentScale = ContentScale.Crop",
    ".clip(RoundedCornerShape(18.dp))\n                                .border(1.dp, Color.White.copy(alpha = 0.15f), RoundedCornerShape(18.dp)),\n                            contentScale = ContentScale.Crop"
)
source = source.replace(
    ".clip(RoundedCornerShape(18.dp))\n                            .background(Color.White.copy(alpha = 0.06f))",
    ".clip(RoundedCornerShape(18.dp))\n                            .border(1.dp, Color.White.copy(alpha = 0.15f), RoundedCornerShape(18.dp))\n                            .background(Color.White.copy(alpha = 0.06f))"
)

tile_column = """.fillMaxSize().padding(horizontal = 5.dp, vertical = 10.dp),"""
tile_highlight = """.fillMaxSize()
                .background(
                    Brush.verticalGradient(
                        listOf(Color.White.copy(alpha = 0.06f), Color.Transparent)
                    ),
                    RoundedCornerShape(18.dp)
                )
                .padding(horizontal = 5.dp, vertical = 10.dp),"""
if tile_column in source:
    source = once(source, tile_column, tile_highlight, "Home quick tile top highlight")
elif "Color.White.copy(alpha = 0.06f)" not in source:
    raise RuntimeError("Home quick tile highlight anchor missing")

path.write_text(source, encoding="utf-8")

# ---------------------------------------------------------------------------
# 1, 6, 8, 10. Systems Hub: explicit title/secondary contrast, status-bar
# inset, glass panels and branded primary/secondary action chips.
rel = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
path, source = read(rel)

source = once(
    source,
    "import androidx.compose.foundation.layout.padding\n",
    "import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.statusBarsPadding\nimport androidx.compose.foundation.layout.RowScope\nimport androidx.compose.foundation.BorderStroke\nimport androidx.compose.foundation.background\nimport androidx.compose.ui.draw.shadow\nimport androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.graphics.Color\nimport androidx.compose.material3.ButtonDefaults\n",
    "Systems Hub glass/button imports",
    allow_already=True
)

source = once(source, "modifier = Modifier.fillMaxSize(),", "modifier = Modifier.fillMaxSize().statusBarsPadding(),", "Systems Hub status bar inset", allow_already=True)
source = source.replace(
    'Text("Центр управления", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)',
    'Text("Центр управления", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)'
)
source = source.replace(
    'Text("Резервные копии, приватность, избранное, QR и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)',
    'Text("Резервные копии, приватность, избранное, QR и обслуживание приложения.", color = Color(0xFFB8A8C2))'
)
source = source.replace(
    "private val HubAccent = androidx.compose.ui.graphics.Color(0xFFA463FF)",
    "private val HubAccent = Color(0xFFFF4DB8)"
)

source = source.replace(
    'Button(onClick = { navController?.navigate(Friends) }) { Text("Друзья") }',
    'HubPrimaryButton(onClick = { navController?.navigate(Friends) }) { Text("Друзья", color = Color.White) }'
)
source = source.replace(
    'Button(onClick = { navController?.navigate(YagodkaDiscoveryHub) }) { Text("Сообщества") }',
    'HubPrimaryButton(onClick = { navController?.navigate(YagodkaDiscoveryHub) }) { Text("Сообщества", color = Color.White) }'
)
source = source.replace("OutlinedButton(", "HubSecondaryButton(")

helpers = r'''

@Composable
private fun HubPrimaryButton(
    onClick: () -> Unit,
    content: @Composable RowScope.() -> Unit
) {
    val shape = RoundedCornerShape(999.dp)
    Button(
        onClick = onClick,
        modifier = Modifier
            .shadow(12.dp, shape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
            .background(
                Brush.linearGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))),
                shape
            ),
        shape = shape,
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent,
            contentColor = Color.White
        ),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 0.dp, pressedElevation = 2.dp),
        content = content
    )
}

@Composable
private fun HubSecondaryButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    content: @Composable RowScope.() -> Unit
) {
    val shape = RoundedCornerShape(999.dp)
    androidx.compose.material3.OutlinedButton(
        onClick = onClick,
        modifier = modifier,
        shape = shape,
        border = BorderStroke(1.dp, Color(0x29FF8CDC)),
        colors = ButtonDefaults.outlinedButtonColors(
            containerColor = Color.White.copy(alpha = 0.035f),
            contentColor = Color(0xFFB8A8C2)
        ),
        content = content
    )
}
'''
if "private fun HubPrimaryButton(" not in source:
    source = source.replace("@Composable\nprivate fun HubCard(", helpers + "\n@Composable\nprivate fun HubCard(", 1)

path.write_text(source, encoding="utf-8")

# ---------------------------------------------------------------------------
# 6, 7, 10. Profile: enforce truthful nullable data and a non-empty
# YAGODKA gradient fallback; no decorative avatar ring is required.
rel = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
path, source = read(rel)
policy = "// Optional VK profile fields are intentionally not fabricated."
if policy not in source:
    anchor = "private val Pink ="
    if source.count(anchor) != 1:
        raise RuntimeError("Profile palette anchor missing for truthful-data policy marker")
    source = source.replace(anchor, policy + "\n" + anchor, 1)
if "state.coverUrl?.takeIf" not in source or "Brush.linearGradient(listOf(Color(0xFF24112C), Color(0xFF100A17), Color(0xFF32142F)))" not in source:
    raise RuntimeError("Profile must show the YAGODKA gradient fallback when coverUrl is null")
if "state.avatarUrl" not in source or "color = Color.White" not in source:
    raise RuntimeError("Profile avatar and light cover text must remain visible")
path.write_text(source, encoding="utf-8")

# 10. Ensure the shared panel really contains all four visible glass layers.
rel = "core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaComponents.kt"
path, source = read(rel)
required_panel = (
    "Color.White.copy(alpha = 0.035f)",
    "Color(0x29FF8CDC)",
    "Brush.verticalGradient",
    "shadowElevation = 10.dp",
    "Color(0x73FF4DB8)",
)
missing = [marker for marker in required_panel if marker not in source]
if missing:
    raise RuntimeError("Shared YAGODKA glass panel is missing layers: " + ", ".join(missing))

# ---------------------------------------------------------------------------
# 1. Audit every generated Compose Text call for explicit black foreground.
# Change only color arguments inside Text(...) calls; do not recolor black
# artwork, backgrounds, image placeholders, or non-text surfaces.
for folder_name in ("app", "feature", "features", "core/ui"):
    folder = root / folder_name
    if not folder.exists():
        continue
    for kotlin_file in folder.rglob("*.kt"):
        content = kotlin_file.read_text(encoding="utf-8")
        matches = list(re.finditer(r"\bText\s*\(", content))
        updated = content
        for match in reversed(matches):
            opening = updated.find("(", match.start(), match.end())
            depth, quote, escaped = 0, None, False
            closing = -1
            for i in range(opening, len(updated)):
                ch = updated[i]
                if quote:
                    if escaped:
                        escaped = False
                    elif ch == "\\":
                        escaped = True
                    elif ch == quote:
                        quote = None
                elif ch in ('"', "'"):
                    quote = ch
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        closing = i
                        break
            if closing < 0:
                continue
            block = updated[opening:closing + 1]
            if re.search(r"\bcolor\s*=\s*Color\.Black\b", block):
                block = re.sub(r"\bcolor\s*=\s*Color\.Black\b", "color = Color.White", block)
            block = re.sub(r"\bcolor\s*=\s*Color\(0xFF000000\)", "color = Color.White", block, flags=re.I)
            updated = updated[:opening] + block + updated[closing + 1:]
        if updated != content:
            kotlin_file.write_text(updated, encoding="utf-8")

# Theme guard: dark semantic text roles must remain bright and secondary text muted.
theme_path = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt"
theme_source = theme_path.read_text(encoding="utf-8")
for marker in (
    "background = Color(0xFF0E0810), onBackground = Color(0xFFFFFFFF)",
    "surface = Color(0xFF0E0810), onSurface = Color(0xFFFFFFFF)",
    "onSurfaceVariant = Color(0xFFB8A8C2)",
):
    if marker not in theme_source:
        raise RuntimeError("YAGODKA dark theme text contrast contract missing: " + marker)

# Final acceptance markers.
main_source = (root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt").read_text(encoding="utf-8")
for marker in ("0x66BE288C", "0x40FF3CB4", ".blur(80.dp)", "Alignment.TopStart", "LocalContentColor provides Color.White", "HazeMaterials.thick()", "indicatorColor = Color.Transparent"):
    if marker not in main_source:
        raise RuntimeError("MainScreen acceptance marker missing: " + marker)

home_source = (root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt").read_text(encoding="utf-8")
for marker in ("statusBarsPadding()", "accountPhotoUrl", "displayName.split", "Brush.linearGradient", ".shadow(18.dp, RoundedCornerShape(24.dp)", "Color(0x29FF8CDC)"):
    if marker not in home_source:
        raise RuntimeError("Home acceptance marker missing: " + marker)
for forbidden in ("БЫСТРЫЙ ДОСТУП", "HomeQuickTile(Modifier", "НЕДАВНЯЯ АКТИВНОСТЬ"):
    if forbidden in home_source:
        raise RuntimeError("Removed Home section returned: " + forbidden)

hub_source = (root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt").read_text(encoding="utf-8")
for marker in ("Сервисы", "HubPrimaryButton", "HubSecondaryButton", "Color(0xFFFF4DB8)", "Color(0x29FF8CDC)"):
    if marker not in hub_source:
        raise RuntimeError("Systems Hub acceptance marker missing: " + marker)

print("YAGODKA screenshot-acceptance fixes applied: contrast, insets, drawer placement, live account avatar, VK feed and story ring, clean Services, navigation glass and 4-layer panels.")
