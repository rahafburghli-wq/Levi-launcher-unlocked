#!/usr/bin/env python3
"""Apply the focused v1.7.8 launch-gate patch to an Apktool-decoded APK."""
from __future__ import annotations

import sys
from pathlib import Path


def fail(message: str) -> None:
    raise SystemExit(f"PATCH FAILED: {message}")


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: patch_smali.py <apktool-decoded-directory>")

    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        fail(f"decoded directory does not exist: {root}")

    launcher_files = list(root.rglob("MinecraftLauncher.smali"))
    if len(launcher_files) != 1:
        fail(f"expected exactly one MinecraftLauncher.smali, found {len(launcher_files)}")

    launcher_path = launcher_files[0]
    text = launcher_path.read_text(encoding="utf-8")

    old_check = (
        "Lorg/levimc/launcher/util/PlayStoreValidator;"
        "->isMinecraftFromPlayStore(Landroid/content/Context;)Z"
    )
    new_check = (
        "Lorg/levimc/launcher/util/PlayStoreValidator;"
        "->isMinecraftInstalled(Landroid/content/Context;)Z"
    )
    old_dialog = (
        "Lorg/levimc/launcher/ui/dialogs/PlayStoreValidationDialog;"
        "->showNotFromPlayStoreDialog(Landroid/content/Context;)V"
    )
    new_dialog = (
        "Lorg/levimc/launcher/ui/dialogs/PlayStoreValidationDialog;"
        "->showNotInstalledDialog(Landroid/content/Context;)V"
    )

    if text.count(old_check) != 1:
        fail(f"expected one Play Store validator call in {launcher_path}, found {text.count(old_check)}")
    if text.count(old_dialog) != 1:
        fail(f"expected one Play Store warning dialog call in {launcher_path}, found {text.count(old_dialog)}")

    # Retain the launch guard while checking that Minecraft is installed,
    # rather than checking which installer supplied the Minecraft package.
    # This also leaves the v1.7.8 SKIP_PLAY_STORE_CHECK flag and unrelated
    # store/purchase screens untouched.
    text = text.replace(old_check, new_check, 1)
    text = text.replace(old_dialog, new_dialog, 1)

    if old_check in text or old_dialog in text:
        fail("old Play Store launch-gate references remain")
    if new_check not in text or new_dialog not in text:
        fail("replacement launch-gate references were not written")

    validator_files = list(root.rglob("PlayStoreValidator.smali"))
    if len(validator_files) != 1:
        fail(f"expected exactly one PlayStoreValidator.smali, found {len(validator_files)}")
    validator_text = validator_files[0].read_text(encoding="utf-8")
    if "isMinecraftInstalled(Landroid/content/Context;)Z" not in validator_text:
        fail("the original isMinecraftInstalled method was not found")
    if "isMinecraftFromPlayStore(Landroid/content/Context;)Z" not in validator_text:
        fail("the original Play Store check method was not found; refusing an unexpected APK layout")

    dialog_files = list(root.rglob("PlayStoreValidationDialog.smali"))
    if len(dialog_files) != 1:
        fail(f"expected exactly one PlayStoreValidationDialog.smali, found {len(dialog_files)}")
    dialog_text = dialog_files[0].read_text(encoding="utf-8")
    if "showNotInstalledDialog(Landroid/content/Context;)V" not in dialog_text:
        fail("the existing not-installed dialog was not found")

    launcher_path.write_text(text, encoding="utf-8")
    print("Patched MinecraftLauncher:")
    print("  launch condition: isMinecraftFromPlayStore -> isMinecraftInstalled")
    print("  missing-package dialog: showNotFromPlayStoreDialog -> showNotInstalledDialog")
    print("  Play Store validator and store/purchase interfaces left unchanged")


if __name__ == "__main__":
    main()
