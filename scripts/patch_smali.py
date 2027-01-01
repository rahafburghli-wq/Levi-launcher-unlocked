#!/usr/bin/env python3
"""Patch LeviLauncher 1.7.8 launch gate, storage verification and All files access declaration."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def fail(message: str) -> None:
    raise SystemExit(f"PATCH FAILED: {message}")


def patch_manifest(root: Path) -> None:
    manifest_path = root / "AndroidManifest.xml"
    if not manifest_path.is_file():
        fail("decoded AndroidManifest.xml not found; decode with Apktool resource decoding enabled")

    text = manifest_path.read_text(encoding="utf-8")
    permission = "android.permission.MANAGE_EXTERNAL_STORAGE"
    if permission not in text:
        opening = re.search(r"<manifest\b[^>]*>", text)
        if opening is None:
            fail("could not find the manifest root element")
        addition = (
            "\n    <uses-permission android:name="
            f'"{permission}" />'
        )
        text = text[:opening.end()] + addition + text[opening.end():]
    elif re.search(
        r"<uses-permission\b(?=[^>]*android:name=['\"]"
        + re.escape(permission)
        + r"['\"])(?=[^>]*tools:node=['\"]remove['\"])[^>]*/?>",
        text,
    ):
        fail("MANAGE_EXTERNAL_STORAGE is still marked for removal in the manifest")

    try:
        root_element = ET.fromstring(text)
    except ET.ParseError as exc:
        fail(f"manifest became invalid XML: {exc}")

    android_ns = "{http://schemas.android.com/apk/res/android}"
    permissions = [
        node for node in root_element.findall("uses-permission")
        if node.attrib.get(android_ns + "name") == permission
    ]
    if len(permissions) != 1:
        fail(f"expected exactly one MANAGE_EXTERNAL_STORAGE declaration, found {len(permissions)}")

    manifest_path.write_text(text, encoding="utf-8")


def patch_launch_gate(root: Path) -> None:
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

    text = text.replace(old_check, new_check, 1)
    text = text.replace(old_dialog, new_dialog, 1)

    validator_files = list(root.rglob("PlayStoreValidator.smali"))
    if len(validator_files) != 1:
        fail(f"expected exactly one PlayStoreValidator.smali, found {len(validator_files)}")
    validator_text = validator_files[0].read_text(encoding="utf-8")
    if "isMinecraftInstalled(Landroid/content/Context;)Z" not in validator_text:
        fail("the original isMinecraftInstalled method was not found")

    dialog_files = list(root.rglob("PlayStoreValidationDialog.smali"))
    if len(dialog_files) != 1:
        fail(f"expected exactly one PlayStoreValidationDialog.smali, found {len(dialog_files)}")
    dialog_text = dialog_files[0].read_text(encoding="utf-8")
    if "showNotInstalledDialog(Landroid/content/Context;)V" not in dialog_text:
        fail("the existing not-installed dialog was not found")

    launcher_path.write_text(text, encoding="utf-8")


def patch_storage_verifier(root: Path) -> None:
    candidates = [
        path for path in root.rglob("MainActivity.smali")
        if path.as_posix().endswith("/com/mojang/minecraftpe/MainActivity.smali")
    ]
    if len(candidates) != 1:
        fail(f"expected exactly one Minecraft MainActivity.smali, found {len(candidates)}")

    path = candidates[0]
    text = path.read_text(encoding="utf-8")
    if "mHasStoragePermission:Z" not in text:
        fail("Minecraft storage-permission state field was not found")

    method_pattern = re.compile(
        r"(?ms)^(\.method [^\n]*hasWriteExternalStoragePermission\(\)Z)\n.*?^\.end method$"
    )
    matches = list(method_pattern.finditer(text))
    if len(matches) != 1:
        fail(
            "expected exactly one hasWriteExternalStoragePermission() method "
            f"in {path}, found {len(matches)}"
        )

    replacement = r""".method public hasWriteExternalStoragePermission()Z
    .locals 6

    const/4 v0, 0x0
    const/4 v2, 0x0

    :try_start_levi_storage_verify
    const/4 v1, 0x0
    invoke-virtual {p0, v1}, Lcom/mojang/minecraftpe/MainActivity;->getExternalFilesDir(Ljava/lang/String;)Ljava/io/File;
    move-result-object v1
    if-eqz v1, :try_end_levi_storage_verify

    invoke-virtual {v1}, Ljava/io/File;->isDirectory()Z
    move-result v3
    if-nez v3, :levi_storage_dir_ready

    invoke-virtual {v1}, Ljava/io/File;->mkdirs()Z
    move-result v3
    if-eqz v3, :try_end_levi_storage_verify

    :levi_storage_dir_ready
    new-instance v2, Ljava/io/File;
    const-string v3, ".levi_storage_verify"
    invoke-direct {v2, v1, v3}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    new-instance v3, Ljava/io/FileOutputStream;
    invoke-direct {v3, v2}, Ljava/io/FileOutputStream;-><init>(Ljava/io/File;)V
    const/16 v4, 0x4c
    invoke-virtual {v3, v4}, Ljava/io/FileOutputStream;->write(I)V
    invoke-virtual {v3}, Ljava/io/FileOutputStream;->close()V

    new-instance v3, Ljava/io/FileInputStream;
    invoke-direct {v3, v2}, Ljava/io/FileInputStream;-><init>(Ljava/io/File;)V
    invoke-virtual {v3}, Ljava/io/FileInputStream;->read()I
    move-result v4
    invoke-virtual {v3}, Ljava/io/FileInputStream;->close()V

    const/16 v5, 0x4c
    if-ne v4, v5, :levi_storage_delete_test
    const/4 v0, 0x1

    :levi_storage_delete_test
    invoke-virtual {v2}, Ljava/io/File;->delete()Z

    :try_end_levi_storage_verify
    .catch Ljava/lang/Exception; {:try_start_levi_storage_verify .. :try_end_levi_storage_verify} :levi_storage_verify_catch

    goto :levi_storage_verify_finish

    :levi_storage_verify_catch
    move-exception v1
    const/4 v0, 0x0

    :levi_storage_verify_finish
    sput-boolean v0, Lcom/mojang/minecraftpe/MainActivity;->mHasStoragePermission:Z
    return v0
.end method"""

    text = text[:matches[0].start()] + replacement + text[matches[0].end():]
    if "FileOutputStream;->write(I)V" not in replacement or "FileInputStream;->read()I" not in replacement:
        fail("storage verification read/write test is incomplete")
    path.write_text(text, encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: patch_smali.py <apktool-decoded-directory>")

    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        fail(f"decoded directory does not exist: {root}")

    patch_manifest(root)
    patch_launch_gate(root)
    patch_storage_verifier(root)

    print("Patched LeviLauncher Android 1.7.8:")
    print("  MANAGE_EXTERNAL_STORAGE declared so Android can enable All files access")
    print("  Minecraft launch requires package presence, not Play Store installer provenance")
    print("  Minecraft storage directory uses a temporary write/read/delete verification")
    print("  original app version metadata is left unchanged")


if __name__ == "__main__":
    main()
