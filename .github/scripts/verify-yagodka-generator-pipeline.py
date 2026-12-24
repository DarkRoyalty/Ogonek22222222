#!/usr/bin/env python3
"""Preflight ordered YAGODKA generators and the pinned in-tree Fast Messenger subtree."""
from __future__ import annotations

import ast
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/build.yml"
VENDOR_TREE = ROOT / "vendor/fast-messenger"
PINNED_UPSTREAM_COMMIT = "f422b543f28ac8d11f693635dbd6545001eeb62e"
UPSTREAM_TREE = "707d736239b62dd3a80f57d715209998de7575ac"
# Approved YAGODKA vendor snapshot: upstream tree with the unverified bundled
# signing keystore removed and local signing files excluded from Git.
EXPECTED_VENDOR_TREE = "732b16355977c0411802cd442fb50b50b207c794"
COMMAND = re.compile(
    r"^\s*run:\s*python3\s+(\.github/scripts/[A-Za-z0-9_.-]+\.py)\s+vendor/fast-messenger\s*$",
    re.MULTILINE,
)


def git(*args: str, cwd: Path = ROOT) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()


def main() -> int:
    if not WORKFLOW.is_file():
        raise RuntimeError("Build workflow is missing.")
    if not VENDOR_TREE.is_dir():
        raise RuntimeError("Vendored Fast Messenger source tree is missing.")

    workflow = WORKFLOW.read_text(encoding="utf-8")
    scripts = COMMAND.findall(workflow)
    if not scripts:
        raise RuntimeError("No ordered YAGODKA generator commands found in build.yml.")

    duplicates = sorted({name for name in scripts if scripts.count(name) > 1})
    if duplicates:
        raise RuntimeError("Generator invoked more than once: " + ", ".join(duplicates))

    positions = {Path(name).name: index for index, name in enumerate(scripts)}
    required_order = (
        ("prepare-yagodka.py", "prepare-yagodka-release-hardening.py"),
        ("prepare-yagodka-release-hardening.py", "prepare-yagodka-navigation-drawer.py"),
        ("prepare-yagodka.py", "prepare-yagodka-discovery.py"),
        ("prepare-yagodka-feed-cache.py", "prepare-yagodka-discovery.py"),
        ("prepare-yagodka-design-tokens.py", "prepare-yagodka-compose-components.py"),
        ("prepare-yagodka-compose-components.py", "prepare-yagodka-conversation-components.py"),
        ("prepare-yagodka-compose-components.py", "prepare-yagodka-feed-post-card.py"),
        ("prepare-yagodka-voice-codec.py", "prepare-yagodka-voice-runtime.py"),
        ("prepare-yagodka-voice-studio-main.py", "prepare-yagodka-strict-ui.py"),
        ("prepare-yagodka-voice-runtime.py", "prepare-yagodka-voice-transcription.py"),
        ("prepare-yagodka-voice-transcription.py", "prepare-yagodka-voice-hardening.py"),
        ("prepare-yagodka-voice-send.py", "prepare-yagodka-voice-hardening.py"),
        ("prepare-yagodka-voice-hardening.py", "verify-yagodka-voice.py"),
        ("prepare-yagodka-chat-picker.py", "prepare-yagodka-sticker-packs.py"),
        ("prepare-yagodka-sticker-packs.py", "verify-yagodka-stickers.py"),
        ("prepare-voice-studio-center.py", "prepare-yagodka-neon-ui.py"),
        ("prepare-yagodka-chat-wallpaper.py", "prepare-yagodka-next-violet-theme.py"),
        ("prepare-yagodka-next-violet-theme.py", "prepare-yagodka-neon-ui.py"),
        ("prepare-messages-2-ui.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-neon-ui.py", "prepare-yagodka-screenshot-acceptance.py"),
        ("prepare-yagodka-screenshot-acceptance.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-screenshot-acceptance.py", "verify-yagodka-eight-screens.py"),
        ("prepare-yagodka-media-visual-polish.py", "prepare-yagodka-remove-vk-video.py"),
        ("prepare-yagodka-remove-vk-video.py", "prepare-yagodka-internal-navigation.py"),
        ("prepare-yagodka-internal-navigation.py", "verify-yagodka-no-external-navigation.py"),
        ("prepare-yagodka-drawer-settings.py", "prepare-yagodka-create-chat-contrast.py"),
        ("prepare-yagodka-create-chat-contrast.py", "prepare-yagodka-user-profiles.py"),
        ("prepare-yagodka-user-profiles.py", "prepare-yagodka-home-services-menu.py"),
        ("prepare-yagodka-home-services-menu.py", "prepare-yagodka-block-one.py"),
        ("prepare-yagodka-block-one.py", "prepare-yagodka-tools-root-navigation.py"),
        ("prepare-yagodka-tools-root-navigation.py", "prepare-yagodka-performance-pass.py"),
        ("prepare-yagodka-performance-pass.py", "prepare-yagodka-nonblocking-list-loading.py"),
        ("prepare-yagodka-nonblocking-list-loading.py", "verify-yagodka-nonblocking-list-loading.py"),
        ("prepare-yagodka-message-context-menu.py", "prepare-yagodka-chat-search-menu.py"),
        ("prepare-yagodka-chat-search-menu.py", "prepare-yagodka-friends-compact.py"),
        ("prepare-yagodka-nonblocking-list-loading.py", "verify-yagodka-performance.py"),
        ("prepare-yagodka-performance-pass.py", "verify-yagodka-performance.py"),
        ("prepare-yagodka-performance-pass.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-tools-root-navigation.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-tools-root-navigation.py", "verify-yagodka-navigation-routes.py"),
        ("prepare-yagodka-block-one.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-home-services-menu.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-user-profiles.py", "verify-yagodka-ui.py"),
        ("prepare-yagodka-user-profiles.py", "prepare-yagodka-profile-identity-fix.py"),
        ("prepare-yagodka-profile-identity-fix.py", "prepare-yagodka-communities-screen.py"),
        ("prepare-yagodka-communities-screen.py", "prepare-yagodka-cold-start.py"),
        ("prepare-yagodka-cold-start.py", "verify-yagodka-communities-profile-fixes.py"),
        ("prepare-yagodka-cold-start.py", "verify-yagodka-cold-start.py"),
        ("prepare-yagodka-profile-navigation.py", "prepare-yagodka-profile-menu-online.py"),
        ("prepare-yagodka-profile-menu-online.py", "prepare-yagodka-profile-overflow-menu.py"),
        ("prepare-yagodka-profile-overflow-menu.py", "prepare-yagodka-profile-stage-one.py"),
        ("prepare-yagodka-profile-stage-one.py", "prepare-yagodka-convos-header-search.py"),
    )
    for before, after in required_order:
        if before not in positions or after not in positions:
            raise RuntimeError(f"Required pipeline stage is missing: {before} -> {after}")
        if positions[before] >= positions[after]:
            raise RuntimeError(f"Invalid generator order: {before} must run before {after}")

    # Final palette normalizer is followed by one explicitly approved screenshot-acceptance pass.
    final_normalizer = "prepare-yagodka-neon-ui.py"
    if final_normalizer not in positions:
        raise RuntimeError("Final YAGODKA Neon UI normalizer is missing.")
    normalizer_index = positions[final_normalizer]
    required_visual_generators = (
        "prepare-messages-2-ui.py",
        "prepare-yagodka-next-violet-theme.py",
        "prepare-yagodka-navigation-drawer.py",
        "prepare-yagodka-discovery.py",
        "prepare-yagodka-feed-post-card.py",
        "prepare-yagodka-chat-voice.py",
        "prepare-yagodka-settings-groups.py",
        "prepare-yagodka-reference-home.py",
        "prepare-yagodka-internal-navigation.py",
    )
    for generator in required_visual_generators:
        if generator not in positions or positions[generator] >= normalizer_index:
            raise RuntimeError(
                f"Visual generator must run before final normalizer: {generator}"
            )
    approved_final_visual_passes = {"prepare-yagodka-friends-compact.py", "prepare-yagodka-message-context-menu.py", "prepare-yagodka-screenshot-acceptance.py", "prepare-yagodka-drawer-settings.py", "prepare-yagodka-create-chat-contrast.py", "prepare-yagodka-user-profiles.py", "prepare-yagodka-home-services-menu.py", "prepare-yagodka-block-one.py", "prepare-yagodka-tools-root-navigation.py", "prepare-yagodka-performance-pass.py", "prepare-yagodka-nonblocking-list-loading.py", "prepare-yagodka-profile-identity-fix.py", "prepare-yagodka-communities-screen.py", "prepare-yagodka-cold-start.py", "prepare-yagodka-p1-token-cache.py", "prepare-yagodka-profile-menu-online.py", "prepare-yagodka-profile-overflow-menu.py", "prepare-yagodka-profile-stage-one.py", "prepare-yagodka-convos-header-search.py", "prepare-yagodka-chat-search-menu.py", "prepare-yagodka-theme-editor.py", "prepare-yagodka-friends-messages-fixes.py"}
    for index, generator in enumerate(scripts):
        name = Path(generator).name
        if index > normalizer_index and not name.startswith("verify-") and name not in approved_final_visual_passes:
            raise RuntimeError(
                "An unapproved source-mutating generator appears after final Neon normalizer: "
                + generator
            )
    verifier_names = ("verify-yagodka-ui.py", "verify-yagodka-eight-screens.py", "verify-yagodka-navigation-routes.py", "verify-yagodka-performance.py", "verify-yagodka-nonblocking-list-loading.py", "verify-yagodka-communities-profile-fixes.py", "verify-yagodka-profile-menu-online.py", "verify-yagodka-profile-overflow-menu.py", "verify-yagodka-convos-header-search.py", "verify-yagodka-friends-messages-fixes.py")
    for verifier_name in verifier_names:
        if verifier_name not in positions or positions[verifier_name] <= normalizer_index:
            raise RuntimeError(
                f"UI verifier must run after final Neon normalizer: {verifier_name}"
            )

    # Voice Studio is integrated into :app; legacy module staging must stay removed.
    main_generator = (ROOT / ".github/scripts/prepare-yagodka.py").read_text(encoding="utf-8")
    forbidden_voice_module_refs = (
        'Path(__file__).resolve().parents[2] / "features" / "voice-studio"',
        'implementation(project(":feature:voice-studio"))',
        'include(":feature:voice-studio")',
    )
    for reference in forbidden_voice_module_refs:
        if reference in main_generator:
            raise RuntimeError("Legacy standalone Voice Studio reference remains in prepare-yagodka.py: " + reference)

    # SettingsScreen has one generator owner. Other generators must not mutate it.
    settings_target = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
    settings_owner = ROOT / ".github/scripts/prepare-yagodka-settings-groups.py"
    if not settings_owner.is_file() or settings_target not in settings_owner.read_text(encoding="utf-8"):
        raise RuntimeError("SettingsScreen owner generator is missing or does not declare its target.")
    for non_owner in ("prepare-yagodka.py", "prepare-yagodka-full-surface-ui.py"):
        source = (ROOT / ".github/scripts" / non_owner).read_text(encoding="utf-8")
        if settings_target in source:
            raise RuntimeError(f"SettingsScreen ownership violation: {non_owner} still references the screen.")

    # ProfileScreen has one generator owner; model and ViewModel remain in prepare-yagodka.py.
    profile_target = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
    profile_owner = ROOT / ".github/scripts/prepare-yagodka-profile-screen.py"
    if not profile_owner.is_file() or profile_target not in profile_owner.read_text(encoding="utf-8"):
        raise RuntimeError("ProfileScreen owner generator is missing or does not declare its target.")
    for non_owner in ("prepare-yagodka.py", "prepare-yagodka-strict-ui.py", "prepare-yagodka-full-surface-ui.py"):
        source = (ROOT / ".github/scripts" / non_owner).read_text(encoding="utf-8")
        if profile_target in source:
            raise RuntimeError(f"ProfileScreen ownership violation: {non_owner} still references the screen.")


    # YagodkaHomeScreen has one final writer. The main generator prepares an intermediate source.
    home_target = "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
    home_owner = ROOT / ".github/scripts/prepare-yagodka-home-screen.py"
    if not home_owner.is_file() or home_target not in home_owner.read_text(encoding="utf-8"):
        raise RuntimeError("YagodkaHomeScreen owner generator is missing or does not declare its target.")
    for non_owner in ("prepare-yagodka.py", "prepare-yagodka-next-feedback-fixes.py", "prepare-yagodka-home-visual.py", "prepare-yagodka-full-surface-ui.py"):
        source = (ROOT / ".github/scripts" / non_owner).read_text(encoding="utf-8")
        if home_target in source:
            raise RuntimeError(f"YagodkaHomeScreen ownership violation: {non_owner} still references the screen.")

    digest = hashlib.sha256()
    for index, relative in enumerate(scripts, start=1):
        path = ROOT / relative
        if not path.is_file():
            raise RuntimeError(f"Workflow references missing generator: {relative}")
        source = path.read_text(encoding="utf-8")
        try:
            ast.parse(source, filename=relative)
        except SyntaxError as error:
            raise RuntimeError(
                f"Python syntax error in {relative}:{error.lineno}: {error.msg}"
            ) from error
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(source.encode("utf-8"))
        digest.update(b"\0")
        print(f"[{index:02d}/{len(scripts):02d}] syntax OK  {relative}")

    tree_entry = git("ls-tree", "HEAD", "vendor/fast-messenger")
    parts = tree_entry.split()
    if len(parts) < 4 or parts[0] != "040000" or parts[1] != "tree":
        raise RuntimeError("vendor/fast-messenger is not stored as an in-tree Git subtree.")
    legacy_keystore = VENDOR_TREE / "app/keystore/keystore.jks"
    if legacy_keystore.exists():
        raise RuntimeError("Unverified upstream signing keystore must not be committed.")
    vendor_gitignore = (VENDOR_TREE / ".gitignore").read_text(encoding="utf-8")
    for signing_path in ("/app/keystore/keystore.jks", "/app/keystore/keystore.properties"):
        if signing_path not in vendor_gitignore.splitlines():
            raise RuntimeError(f"Vendor .gitignore must exclude local signing material: {signing_path}")

    checked_out_tree = git("rev-parse", "HEAD:vendor/fast-messenger")
    if checked_out_tree != EXPECTED_VENDOR_TREE:
        raise RuntimeError(
            "Vendored Fast Messenger tree differs from the approved sanitized snapshot: "
            f"expected tree {EXPECTED_VENDOR_TREE}, got {checked_out_tree}. "
            f"Upstream provenance: commit {PINNED_UPSTREAM_COMMIT}, tree {UPSTREAM_TREE}."
        )

    print(f"Generator syntax checks passed: {len(scripts)} ordered stages.")
    print(
        "Fast Messenger sanitized subtree verified: "
        f"upstream {PINNED_UPSTREAM_COMMIT} (tree {UPSTREAM_TREE}); "
        f"approved vendor tree {EXPECTED_VENDOR_TREE}; signing keystore absent"
    )
    print(f"Pipeline fingerprint: {digest.hexdigest()}")
    print("Preflight passed. Runtime integration and Kotlin compilation remain separate checks.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"YAGODKA PIPELINE PREFLIGHT FAILED: {error}", file=sys.stderr)
        raise SystemExit(1)
