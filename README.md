# LeviLauncher Android 1.7.8 — no Google Play installer requirement

This repository builds a focused custom build from the exact official LeviLauncher Android v1.7.8 APK.

## Patch

- Minecraft must still be installed (`com.mojang.minecraftpe`).
- The launcher no longer requires Minecraft's installer to be Google Play (`com.android.vending`).
- If Minecraft is missing, the launcher uses its existing “Minecraft not installed” dialog.
- The separate store and purchase interfaces are not modified.
- The official 1.7.8 content-import rollback is retained.

## Source input

Official v1.7.8 APK: `LeviLauncher-v1.7.8-release.apk`.

SHA-256 verified against the official GitHub release asset:

`d73f95e3bf06e6c97e508a1de4780f8776ee816af5610a7b40a13013aaa593d0`

The provided v1.7.8 source archive is commit `50d3eb447d63e9665eb04de89e894fd39049664f`. Its launch code still performs the Play Store installer check. The patch changes only the launch-time check and the corresponding missing-Minecraft dialog.

## Installation and signing warning

The official signing private key was not provided, so Android cannot treat this modified APK as an update signed by LeviMC. The earlier v1.7.7 custom APK was also signed with a temporary one-off key that was not retained. Therefore, a device that has that v1.7.7 custom APK installed must back up launcher data, uninstall it, and install this v1.7.8 custom APK.

This workflow also creates a fresh one-off signing key for each build. Future custom builds will need a securely configured persistent signing key if they are to install as in-place updates. Do not publish a private signing key in this public repository.

## Build

GitHub Actions downloads and hash-verifies the official APK, decodes its DEX with Apktool, applies `scripts/patch_smali.py`, rebuilds and signs the APK, then publishes a GitHub Release. After the new release is published, the previous v1.7.7 APK asset is removed from its release.

The automated build uses Android platform-tools only; obsolete SDK tools packages are not requested.
