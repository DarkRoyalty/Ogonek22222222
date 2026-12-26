#!/usr/bin/env python3
"""Append YAGODKA rows to VK 10.2's native SettingsListFragment list.

The patch is pinned to the audited VK 10.2 (62837) method contract. It preserves
the native adapter, row holder, click dispatcher, and every existing VK item.
"""
from pathlib import Path
import argparse
import re
import shutil
import xml.etree.ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
FRAGMENT = "Lcom/vkontakte/android/fragments/SettingsListFragment;"
TARGET_METHOD = "mr(II)V"
ROUTE_CALL = "invoke-virtual {p0, p2, v7}, Lme/grishka/appkit/fragments/BaseRecyclerFragment;->sr(Ljava/util/List;Z)V"
ACTION_CLASS = "dev.yagodka.host.YagodkaSettingsAction"
MARKER = "YAGODKA_NATIVE_SETTINGS_ROWS_BEGIN"

ACTION_SMALI = r""".class public final Ldev/yagodka/host/YagodkaSettingsAction;
.super Ljava/lang/Object;
.implements Lxsna/klz;

.field private final a:Landroid/content/Context;
.field private final b:I

.method public constructor <init>(Landroid/content/Context;I)V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Ldev/yagodka/host/YagodkaSettingsAction;->a:Landroid/content/Context;
    iput p2, p0, Ldev/yagodka/host/YagodkaSettingsAction;->b:I
    return-void
.end method

.method public final invoke()Ljava/lang/Object;
    .locals 4
    new-instance v0, Landroid/content/Intent;
    invoke-direct {v0}, Landroid/content/Intent;-><init>()V
    iget v1, p0, Ldev/yagodka/host/YagodkaSettingsAction;->b:I
    if-eqz v1, :settings
    const/4 v2, 0x1
    if-eq v1, v2, :voice
    const/4 v2, 0x2
    if-eq v1, v2, :theme
    const/4 v2, 0x3
    if-eq v1, v2, :appearance
    const/4 v2, 0x4
    if-eq v1, v2, :messages
    const/4 v2, 0x5
    if-eq v1, v2, :navigation
    const/4 v2, 0x6
    if-eq v1, v2, :feed
    const/4 v2, 0x7
    if-eq v1, v2, :privacy
    const/16 v2, 0x8
    if-eq v1, v2, :network
    const/16 v2, 0x9
    if-eq v1, v2, :backup
    const/16 v2, 0xa
    if-eq v1, v2, :updates
    const/16 v2, 0xb
    if-eq v1, v2, :storage
    const-string v2, "accessibility"
    goto :category
    :appearance
    const-string v2, "appearance"
    goto :category
    :messages
    const-string v2, "messages"
    goto :category
    :navigation
    const-string v2, "navigation"
    goto :category
    :feed
    const-string v2, "feed"
    goto :category
    :privacy
    const-string v2, "privacy"
    goto :category
    :network
    const-string v2, "network"
    goto :category
    :backup
    const-string v2, "backup"
    goto :category
    :updates
    const-string v2, "updates"
    goto :category
    :storage
    const-string v2, "storage"
    :category
    const-string v3, "dev.yagodka.ui.YagodkaSettingsActivity"
    const-string v1, "dev.yagodka.ui.extra.CATEGORY_ID"
    invoke-virtual {v0, v1, v2}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    goto :launch
    :settings
    const-string v3, "dev.yagodka.ui.YagodkaSettingsActivity"
    goto :launch
    :voice
    const-string v3, "com.vknofeelings.yagodka.voice.VoiceStudioActivity"
    goto :launch
    :theme
    const-string v3, "dev.yagodka.ui.YagodkaThemeActivity"
    :launch
    const-string v1, "com.vkontakte.android"
    invoke-virtual {v0, v1, v3}, Landroid/content/Intent;->setClassName(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    iget-object v1, p0, Ldev/yagodka/host/YagodkaSettingsAction;->a:Landroid/content/Context;
    invoke-virtual {v1, v0}, Landroid/content/Context;->startActivity(Landroid/content/Intent;)V
    sget-object v0, Lkotlin/Unit;->INSTANCE:Lkotlin/Unit;
    return-object v0
.end method
"""

VECTORS = {
    "yagodka_settings": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFF4DB8"
        android:pathData="M12,1.8 L14.45,8.95 L21.6,11.4 L14.45,13.85 L12,21 L9.55,13.85 L2.4,11.4 L9.55,8.95 Z"/>
    <path android:fillColor="#FFB03AE0"
        android:pathData="M19,16.2 L20,18.9 L22.7,19.9 L20,20.9 L19,23.6 L18,20.9 L15.3,19.9 L18,18.9 Z"/>
</vector>
""",
    "yagodka_voice": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFB03AE0"
        android:pathData="M12,2 C10.34,2 9,3.34 9,5 L9,12 C9,13.66 10.34,15 12,15 C13.66,15 15,13.66 15,12 L15,5 C15,3.34 13.66,2 12,2 Z"/>
    <path android:fillColor="#FFB03AE0"
        android:pathData="M6,11 L8,11 C8,13.21 9.79,15 12,15 C14.21,15 16,13.21 16,11 L18,11 C18,14.31 15.31,17 12,17 C8.69,17 6,14.31 6,11 Z"/>
    <path android:fillColor="#FFB03AE0"
        android:pathData="M11,17 L13,17 L13,20 L16,20 L16,22 L8,22 L8,20 L11,20 Z"/>
</vector>
""",
    "yagodka_theme": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FF7A2BD9"
        android:pathData="M12,2 C6.48,2 2,6.03 2,11 C2,16.52 6.48,21 12,21 L14.2,21 C15.75,21 16.8,19.72 16.8,18.3 C16.8,17.4 16.35,16.7 15.8,16.1 C15.42,15.68 15.2,15.3 15.2,14.8 C15.2,13.7 16.1,12.8 17.2,12.8 L19,12.8 C20.66,12.8 22,11.46 22,9.8 C22,5.5 17.52,2 12,2 Z"/>
    <path android:fillColor="#FFFF4DB8" android:pathData="M7.2,10.2 A1.5,1.5 0,1 0,7.2 7.2 A1.5,1.5 0,1 0,7.2 10.2 Z"/>
    <path android:fillColor="#FFFF4DB8" android:pathData="M11.5,7.4 A1.5,1.5 0,1 0,11.5 4.4 A1.5,1.5 0,1 0,11.5 7.4 Z"/>
    <path android:fillColor="#FFFF4DB8" android:pathData="M16,8.4 A1.5,1.5 0,1 0,16 5.4 A1.5,1.5 0,1 0,16 8.4 Z"/>
</vector>
""",
}

def copy_module_resources(decoded: Path, module_res: Path) -> None:
    if not module_res.is_dir():
        raise SystemExit(f"Required module resources are missing: {module_res}")
    for source in module_res.rglob("*"):
        if not source.is_file():
            continue
        relative = source.relative_to(module_res)
        destination = decoded / "res" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            if destination.read_bytes() != source.read_bytes():
                raise SystemExit(f"Refusing to overwrite host resource with different content: {relative}")
        else:
            shutil.copy2(source, destination)

def add_drawable_resources(decoded: Path) -> dict[str, int]:
    public_path = decoded / "res/values/public.xml"
    if not public_path.is_file():
        raise SystemExit("Decoded host is missing res/values/public.xml")
    tree = ET.parse(public_path)
    root = tree.getroot()
    used = set()
    names = {}
    for item in root.findall("public"):
        if item.get("type") == "drawable":
            try:
                used.add(int(item.get("id", "0"), 16))
            except ValueError:
                pass
            if item.get("name"):
                names[item.get("name")] = int(item.get("id", "0"), 16)

    drawable_dir = decoded / "res/drawable"
    drawable_dir.mkdir(parents=True, exist_ok=True)
    result = {}
    for name, xml in VECTORS.items():
        path = drawable_dir / f"{name}.xml"
        if path.exists() and path.read_text(encoding="utf-8") != xml:
            raise SystemExit(f"Refusing to overwrite an existing drawable: {path}")
        path.write_text(xml, encoding="utf-8")
        if name in names:
            resource_id = names[name]
        else:
            resource_id = 0x7F080001
            while resource_id in used:
                resource_id += 1
            if resource_id > 0x7F08FFFF:
                raise SystemExit("No free drawable resource IDs remain")
            used.add(resource_id)
            ET.SubElement(root, "public", {
                "type": "drawable",
                "name": name,
                "id": f"0x{resource_id:08x}",
            })
        result[name] = resource_id

    ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
    tree.write(public_path, encoding="utf-8", xml_declaration=True)
    return result

def add_manifest(decoded: Path) -> None:
    path = decoded / "AndroidManifest.xml"
    tree = ET.parse(path)
    manifest = tree.getroot()
    app = manifest.find("application")
    if app is None:
        raise SystemExit("Host manifest has no application element")

    permission_name = "android.permission.RECORD_AUDIO"
    if not any(x.get(ANDROID + "name") == permission_name for x in manifest.findall("uses-permission")):
        permission = ET.Element("uses-permission")
        permission.set(ANDROID + "name", permission_name)
        app_index = list(manifest).index(app)
        manifest.insert(app_index, permission)

    activities = {
        "dev.yagodka.ui.YagodkaSettingsActivity": ("Настройки YAGODKA", "@style/YagodkaSettingsTheme"),
        "dev.yagodka.ui.YagodkaThemeActivity": ("Тема оформления", "@style/YagodkaSettingsTheme"),
        "com.vknofeelings.yagodka.voice.VoiceStudioActivity": ("Voice Studio", "@style/YagodkaVoiceStudioTheme"),
    }
    existing = {
        x.get(ANDROID + "name"): x
        for x in app.findall("activity")
    }
    for name, (label, theme) in activities.items():
        activity = existing.get(name)
        if activity is None:
            activity = ET.SubElement(app, "activity")
            activity.set(ANDROID + "name", name)
        activity.set(ANDROID + "exported", "false")
        activity.set(ANDROID + "label", label)
        activity.set(ANDROID + "theme", theme)

    authority = "com.vkontakte.android.yagodka.voice.files"
    provider = next(
        (x for x in app.findall("provider")
         if x.get(ANDROID + "name") == "androidx.core.content.FileProvider"),
        None,
    )
    if provider is None:
        provider = ET.SubElement(app, "provider")
        provider.set(ANDROID + "name", "androidx.core.content.FileProvider")
        provider.set(ANDROID + "authorities", authority)
    else:
        authorities = [x for x in provider.get(ANDROID + "authorities", "").split(";") if x]
        if authority not in authorities:
            authorities.append(authority)
        provider.set(ANDROID + "authorities", ";".join(authorities))
    provider.set(ANDROID + "exported", "false")
    provider.set(ANDROID + "grantUriPermissions", "true")
    metadata = next(
        (x for x in provider.findall("meta-data")
         if x.get(ANDROID + "name") == "android.support.FILE_PROVIDER_PATHS"),
        None,
    )
    if metadata is None:
        metadata = ET.SubElement(provider, "meta-data")
        metadata.set(ANDROID + "name", "android.support.FILE_PROVIDER_PATHS")
    metadata.set(ANDROID + "resource", "@xml/yagodka_voice_file_paths")

    ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
    tree.write(path, encoding="utf-8", xml_declaration=True)

def add_callback_smali(decoded: Path) -> Path:
    directories = [p for p in decoded.glob("smali_classes*") if p.is_dir()]
    indices = []
    for path in directories:
        match = re.fullmatch(r"smali_classes([0-9]+)", path.name)
        if match:
            indices.append(int(match.group(1)))
    next_index = max(indices, default=1) + 1
    smali_dir = decoded / f"smali_classes{next_index}/dev/yagodka/host"
    smali_dir.mkdir(parents=True, exist_ok=True)
    target = smali_dir / "YagodkaSettingsAction.smali"
    if target.exists() and target.read_text(encoding="utf-8") != ACTION_SMALI:
        raise SystemExit(f"Refusing to overwrite existing callback class: {target}")
    target.write_text(ACTION_SMALI, encoding="utf-8")
    return target

def row_block(title: str, action: int, icon: int) -> str:
    return f"""    new-instance v0, Lcom/vkontakte/android/fragments/SettingsListFragment$a;
    new-instance v1, Lxsna/dz31$h;
    const-string v2, "{title}"
    invoke-direct {{v1, v2}}, Lxsna/dz31$h;-><init>(Ljava/lang/CharSequence;)V
    new-instance v3, Ldev/yagodka/host/YagodkaSettingsAction;
    invoke-virtual {{p0}}, Landroidx/fragment/app/Fragment;->requireContext()Landroid/content/Context;
    move-result-object v4
    const/16 v5, 0x{action:x}
    invoke-direct {{v3, v4, v5}}, Ldev/yagodka/host/YagodkaSettingsAction;-><init>(Landroid/content/Context;I)V
    const v6, 0x{icon:08x}
    invoke-direct {{v0, v6, v1, v3}}, Lcom/vkontakte/android/fragments/SettingsListFragment$a;-><init>(ILxsna/dz31;Lxsna/klz;)V
    const/4 v6, 0x1
    invoke-static {{v6, v0}}, Lxsna/ars0$a;->a(ILjava/lang/Object;)Lxsna/ars0$a;
    move-result-object v0
    invoke-virtual {{p2, v0}}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
"""

def patch_fragment(decoded: Path, icons: dict[str, int]) -> tuple[Path, int]:
    candidates = list(decoded.glob("smali*/com/vkontakte/android/fragments/SettingsListFragment.smali"))
    if len(candidates) != 1:
        raise SystemExit(f"Expected exactly one SettingsListFragment.smali, found {len(candidates)}")
    path = candidates[0]
    source = path.read_text(encoding="utf-8")
    if MARKER in source:
        return path, source[:source.index(MARKER)].count("\n") + 1

    method_pattern = re.compile(r"(?ms)^\.method\s+[^\n]*\bmr\(II\)V\s*\n.*?^\.end method")
    methods = list(method_pattern.finditer(source))
    if len(methods) != 1:
        raise SystemExit(f"Expected exactly one SettingsListFragment.mr(II)V, found {len(methods)}")
    match = methods[0]
    method = match.group(0)
    if ".locals 11" not in method:
        raise SystemExit("SettingsListFragment.mr(II)V register layout changed; refusing patch")
    if method.count(ROUTE_CALL) != 1:
        raise SystemExit("Expected one native BaseRecyclerFragment.sr(...) submission in mr(II)V")
    if "Lxsna/ars0$a;->a(ILjava/lang/Object;)Lxsna/ars0$a;" not in method:
        raise SystemExit("Native clickable row factory changed; refusing patch")
    if "Lcom/vkontakte/android/fragments/SettingsListFragment$a;-><init>(ILxsna/dz31;Lxsna/klz;)V" not in method:
        raise SystemExit("Native SettingsListFragment row model callback constructor changed; refusing patch")

    insertion = (
        "    # YAGODKA_NATIVE_SETTINGS_ROWS_BEGIN\n"
        + row_block("Настройки YAGODKA", 0, icons["yagodka_settings"])
        + row_block("Voice Studio", 1, icons["yagodka_voice"])
        + row_block("Тема оформления", 2, icons["yagodka_theme"])
        + row_block("Внешний вид", 3, icons["yagodka_theme"])
        + row_block("Сообщения", 4, icons["yagodka_settings"])
        + row_block("Навигация", 5, icons["yagodka_settings"])
        + row_block("Лента", 6, icons["yagodka_settings"])
        + row_block("Приватность", 7, icons["yagodka_settings"])
        + row_block("Сеть", 8, icons["yagodka_settings"])
        + row_block("Резервные копии", 9, icons["yagodka_settings"])
        + row_block("Обновления", 10, icons["yagodka_settings"])
        + row_block("Хранилище", 11, icons["yagodka_settings"])
        + row_block("Специальные возможности", 12, icons["yagodka_settings"])
        + "    # YAGODKA_NATIVE_SETTINGS_ROWS_END\n"
    )
    method_line = source[:match.start()].count("\n") + 1
    patched_method = method.replace(ROUTE_CALL, insertion + ROUTE_CALL)
    source = source[:match.start()] + patched_method + source[match.end():]
    path.write_text(source, encoding="utf-8")
    return path, method_line

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--decoded", type=Path, required=True)
    parser.add_argument("--ui-res", type=Path, required=True)
    parser.add_argument("--voice-res", type=Path, required=True)
    args = parser.parse_args()
    root = args.decoded.resolve()
    if not (root / "AndroidManifest.xml").is_file():
        raise SystemExit(f"Not an Apktool decoded APK: {root}")

    copy_module_resources(root, args.ui_res.resolve())
    copy_module_resources(root, args.voice_res.resolve())
    icons = add_drawable_resources(root)
    add_manifest(root)
    callback = add_callback_smali(root)
    fragment, method_line = patch_fragment(root, icons)

    print("Native VK SettingsListFragment patch applied.")
    print(f"Fragment: {fragment.relative_to(root)}")
    print(f"Method: mr(II)V (starts at Smali line {method_line}); rows appended before native sr(List, boolean).")
    print(f"Rows: YAGODKA root, Voice Studio, theme and 10 Akane-shaped categories (native view type 1 / VkCell row).")
    print(f"Callback: {callback.relative_to(root)} implements xsna.klz.invoke() and opens only same-package YAGODKA Activities.")
    print("Manifest: YAGODKA Settings, Theme, Voice Studio, RECORD_AUDIO, FileProvider.")
    print("No SYSTEM_ALERT_WINDOW permission or overlay service is added.")

if __name__ == "__main__":
    main()
