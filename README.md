# LeviLauncher Android 1.7.8 — All files access build

This repository produces a standalone custom APK from the exact official LeviLauncher Android v1.7.8 APK. The app version metadata remains **1.7.8**.

## Included changes

- Minecraft must still be installed (com.mojang.minecraftpe).
- The launch gate checks that Minecraft is installed, not whether Google Play installed it.
- The separate store and purchase interfaces are not modified.
- The Minecraft activity verifies its own launcher-provided storage directory with a temporary write/read/delete test.
- The Android manifest declares MANAGE_EXTERNAL_STORAGE. This makes the Android **All files access** switch available for LeviLauncher under Special app access. The user must still explicitly enable it in Android Settings.
- Apollon's permission request can open the LeviLauncher-specific All files access settings page after this APK is installed.
- The official 1.7.8 content-import rollback is retained.

## Source input

Official v1.7.8 APK: LeviLauncher-v1.7.8-release.apk.

SHA-256 verified against the official GitHub release asset:

d73f95e3bf06e6c97e508a1de4780f8776ee816af5610a7b40a13013aaa593d0

The provided v1.7.8 source archive is commit 50d3eb447d63e9665eb04de89e894fd39049664f.

## Build and delivery

GitHub Actions downloads and hash-verifies the official APK, decodes its manifest and DEX with Apktool, applies scripts/patch_smali.py, rebuilds, zipaligns and signs the APK, verifies the APK signature, and verifies that versionName is still 1.7.8 and MANAGE_EXTERNAL_STORAGE is present.

The APK is uploaded only as a GitHub Actions workflow artifact for direct download. This workflow does not create a GitHub Release or change the app version number.

## Signing note

The official signing private key is not provided, so the rebuilt APK is signed with a fresh temporary key. Android may require uninstalling an earlier differently signed custom APK before installing this build. Back up launcher data before uninstalling.
