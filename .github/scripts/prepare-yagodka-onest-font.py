#!/usr/bin/env python3
"""Install the self-hosted Onest variable font and apply it to all Material 3 text roles."""
from pathlib import Path
import sys
import urllib.request

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
font_dir = root / "core/ui/src/main/res/font"
font_dir.mkdir(parents=True, exist_ok=True)
font_path = font_dir / "yagodka_onest_variable.ttf"
license_path = root / "core/ui/src/main/assets/fonts/OFL-Onest.txt"
license_path.parent.mkdir(parents=True, exist_ok=True)

sources = {
    font_path: "https://raw.githubusercontent.com/google/fonts/main/ofl/onest/Onest%5Bwght%5D.ttf",
    license_path: "https://raw.githubusercontent.com/google/fonts/main/ofl/onest/OFL.txt",
}
for destination, url in sources.items():
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "YAGODKA-NEXT-font-installer/1.0"}
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = response.read()
    if destination == font_path:
        if len(payload) < 100_000 or payload[:4] not in (b"\x00\x01\x00\x00", b"OTTO"):
            raise RuntimeError("Downloaded Onest font is invalid or incomplete.")
    elif b"SIL OPEN FONT LICENSE" not in payload.upper():
        raise RuntimeError("Onest SIL Open Font License was not downloaded correctly.")
    destination.write_bytes(payload)

# One variable TTF provides the full 100-900 weight axis. Declaring the supported
# weights lets Compose select the intended weight throughout Material typography.
type_file = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/Type.kt"
type_file.write_text(r'''package dev.meloda.fast.ui.theme

import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import dev.meloda.fast.ui.R

val YagodkaOnestFamily = FontFamily(
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.Thin),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.ExtraLight),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.Light),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.Normal),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.Medium),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.SemiBold),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.Bold),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.ExtraBold),
    Font(resId = R.font.yagodka_onest_variable, weight = FontWeight.Black)
)

// Keep source compatibility for any upstream screen that still references these names.
val GoogleSansFamily = YagodkaOnestFamily
val RobotoFamily = YagodkaOnestFamily
''', encoding="utf-8")

app_theme = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt"
if not app_theme.is_file():
    raise RuntimeError("AppTheme.kt was not found; cannot apply Onest globally.")
source = app_theme.read_text(encoding="utf-8")
if "GoogleSansFamily" not in source or "RobotoFamily" not in source:
    raise RuntimeError("AppTheme typography anchors changed; refusing a partial font install.")
source = source.replace("GoogleSansFamily", "YagodkaOnestFamily")
source = source.replace("RobotoFamily", "YagodkaOnestFamily")
app_theme.write_text(source, encoding="utf-8")

print("YAGODKA NEXT typography installed: self-hosted Onest variable font, weights 100-900, Cyrillic support, SIL OFL license.")
