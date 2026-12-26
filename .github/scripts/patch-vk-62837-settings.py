#!/usr/bin/env python3
"""Patch only the verified VK 10.2 drawer Settings click callback."""
from pathlib import Path
import argparse
import re
import xml.etree.ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
TARGET = "0x7f0b1d7f"
CLASS = "dev.yagodka.host.VkYagodkaSettingsActivity"

PATCHED_METHOD = """.method public final onClick()V
    .locals 3

    # YAGODKA SETTINGS INTERCEPT BEGIN
    iget-object v0, p0, Lcom/vkontakte/android/ui/widget/MenuListView$i;->s:Lcom/vkontakte/android/ui/widget/MenuListView;
    iget-object v0, v0, Lcom/vkontakte/android/ui/widget/MenuListView;->b:Lxsna/pig0;
    iget-object v1, p0, Lxsna/jqs0;->m:Ljava/lang/Object;
    check-cast v1, Landroid/view/MenuItem;
    invoke-interface {v1}, Landroid/view/MenuItem;->getItemId()I
    move-result v1
    const v2, 0x7f0b1d7f
    if-ne v1, v2, :yagodka_original_vk_route

    iget-object v0, p0, Landroidx/recyclerview/widget/RecyclerView$d0;->itemView:Landroid/view/View;
    invoke-virtual {v0}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v0
    invoke-static {v0}, Ldev/yagodka/host/VkYagodkaSettingsActivity;->open(Landroid/content/Context;)V
    return-void

    :yagodka_original_vk_route
    const/4 v2, 0x0
    invoke-static {v0, v1, v2}, Lxsna/svb0;->c(Lxsna/jhg0;IZ)Ljava/lang/Class;
    # YAGODKA SETTINGS INTERCEPT END
    return-void
.end method
"""

def patch_smali(root: Path) -> Path:
    candidates = list(root.glob("smali*/com/vkontakte/android/ui/widget/MenuListView$i.smali"))
    if len(candidates) != 1:
        raise SystemExit(f"Expected exactly one MenuListView$i.smali, found {len(candidates)}")
    path = candidates[0]
    source = path.read_text(encoding="utf-8")
    if "YAGODKA SETTINGS INTERCEPT BEGIN" in source:
        return path
    pattern = re.compile(r"(?ms)^\.method public final onClick\(\)V\s+.*?^\.end method")
    matches = list(pattern.finditer(source))
    if len(matches) != 1:
        raise SystemExit(f"Expected one exact onClick()V in {path}, found {len(matches)}")
    old = matches[0].group(0)
    required = (
        "invoke-interface {v1}, Landroid/view/MenuItem;->getItemId()I",
        "invoke-static {v0, v1, v2}, Lxsna/svb0;->c(Lxsna/jhg0;IZ)Ljava/lang/Class;",
    )
    if not all(token in old for token in required):
        raise SystemExit("MenuListView$i.onClick()V no longer matches the audited VK 10.2 baseline; refusing patch")
    path.write_text(source[:matches[0].start()] + PATCHED_METHOD + source[matches[0].end():], encoding="utf-8")
    return path

def patch_manifest(root: Path) -> None:
    path = root / "AndroidManifest.xml"
    tree = ET.parse(path)
    manifest = tree.getroot()
    app = manifest.find("application")
    if app is None:
        raise SystemExit("Decoded manifest has no application element")
    for activity in app.findall("activity"):
        if activity.get(ANDROID + "name") == CLASS:
            return
    activity = ET.SubElement(app, "activity")
    activity.set(ANDROID + "name", CLASS)
    activity.set(ANDROID + "exported", "false")
    activity.set(ANDROID + "label", "YAGODKA")
    activity.set(ANDROID + "theme", "@android:style/Theme.Material.NoActionBar")
    tree.write(path, encoding="utf-8", xml_declaration=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--decoded", type=Path, required=True)
    args = parser.parse_args()
    root = args.decoded.resolve()
    if not (root / "AndroidManifest.xml").is_file():
        raise SystemExit(f"Not an Apktool decoded APK: {root}")
    smali = patch_smali(root)
    patch_manifest(root)
    print(f"Patched verified Settings ID {TARGET} in {smali}")
    print(f"Registered non-exported {CLASS} in AndroidManifest.xml")

if __name__ == "__main__":
    main()
