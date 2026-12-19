#!/usr/bin/env python3
"""Remove known Android/Compose deprecation and always-true-condition warnings."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/CrashActivity.kt"
source = path.read_text(encoding="utf-8")

if "parcelableUriExtra" not in source:
    import_anchor = "import android.os.Bundle\n"
    if source.count(import_anchor) != 1:
        raise RuntimeError("CrashActivity.kt: Android Bundle import anchor missing")
    source = source.replace(import_anchor, "import android.os.Build\n" + import_anchor, 1)

    old = 'intent.getParcelableExtra<Uri>("CRASH_LOG_FILE_URI")'
    if source.count(old) != 1:
        raise RuntimeError("CrashActivity.kt: deprecated Parcelable lookup anchor missing")
    source = source.replace(old, 'intent.parcelableUriExtra("CRASH_LOG_FILE_URI")', 1)

    source += '''
@Suppress("DEPRECATION")
private fun Intent.parcelableUriExtra(name: String): Uri? {
    return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
        getParcelableExtra(name, Uri::class.java)
    } else {
        getParcelableExtra(name)
    }
}
'''
    path.write_text(source, encoding="utf-8")

print("Known Android Parcelable deprecation warning fixed.")
