#!/usr/bin/env python3
"""Install the approved YAGODKA NEXT reference wallpaper into the Android UI resources."""
from pathlib import Path
import shutil
import sys

repo_root = Path(__file__).resolve().parents[2]
app_root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
asset = repo_root / ".github" / "assets" / "yagodka_reference_wallpaper.webp"
if not asset.is_file():
    raise RuntimeError(f"Reference wallpaper asset is missing: {asset}")

resource_dir = app_root / "core/ui/src/main/res/drawable-nodpi"
resource_dir.mkdir(parents=True, exist_ok=True)
shutil.copy2(asset, resource_dir / "yagodka_reference_wallpaper.webp")

root_screen = app_root / "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
source = root_screen.read_text(encoding="utf-8")
imports = (
    "import androidx.compose.foundation.Image",
    "import androidx.compose.ui.layout.ContentScale",
    "import androidx.compose.ui.res.painterResource",
)
for line in imports:
    if line not in source:
        marker = "import androidx.compose.foundation.layout.Box\n"
        if marker not in source:
            raise RuntimeError("RootScreen import anchor missing")
        source = source.replace(marker, marker + line + "\n", 1)

anchor = """                        NavHost(
                            navController = navController,"""
image = """                        Image(
                            painter = painterResource(id = R.drawable.yagodka_reference_wallpaper),
                            contentDescription = null,
                            modifier = Modifier.fillMaxSize(),
                            contentScale = ContentScale.Crop,
                            alpha = 0.42f
                        )
                        NavHost(
                            navController = navController,"""
if source.count(anchor) == 1:
    source = source.replace(anchor, image, 1)
elif "R.drawable.yagodka_reference_wallpaper" not in source:
    raise RuntimeError("RootScreen NavHost anchor missing or ambiguous")
root_screen.write_text(source, encoding="utf-8")
print("Approved YAGODKA NEXT berry/crown reference wallpaper installed below all screens.")
