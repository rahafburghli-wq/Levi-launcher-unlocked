# LeviLauncher Android 1.7.7 — no Google Play installer requirement

This repository builds a focused custom build from the exact official LeviLauncher Android v1.7.7 APK.

## Patch

- Minecraft must still be installed (`com.mojang.minecraftpe`).
- The launcher no longer requires Minecraft's installer to be Google Play (`com.android.vending`).
- If Minecraft is missing, the launcher uses its existing “Minecraft not installed” dialog.
- The separate store and purchase interfaces are not modified.

## Source input

Official v1.7.7 APK: `LeviLauncher-v1.7.7-release.apk`.

SHA-256 verified against the official GitHub release asset:

`74119496d595c29af4f132615b52748e4fe7ae4e61aef165c41c50fc4437444c`

## Installation warning

The workflow signs the patched APK with a new build key because the original signing private key is not available in the supplied files. Android will not install it as an update over the official signed copy. Back up launcher data first, uninstall the official LeviLauncher, then install the patched APK. The workflow currently creates a one-off signing key for the release.

## Build

GitHub Actions downloads and hash-verifies the official APK, decodes its DEX with Apktool, applies `scripts/patch_smali.py`, rebuilds and signs the APK, then publishes a GitHub Release.

The automated build uses Android platform-tools only; obsolete SDK tools package is not requested.
