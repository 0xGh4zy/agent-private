---
name: android-apk-acquire
description: Install the in-scope app on the non-rooted device if needed and pull its complete APK set (base + split/config APKs), record version, signing certificate and target SDK, and lay the APK out for decompilation. Use after device-connect.
---
# APK acquisition

Read `offsec-android-hub` first. Target package must be in scope (hub Authorization). Output →
`pentest/mobile/<ENG>/<PKG>/apk/`, logs → `logs/A<n>.log`.

## Checklist
- [ ] A1 Confirm the package / install it
- [ ] A2 Locate all APK paths on device (base + splits)
- [ ] A3 Pull every APK
- [ ] A4 Record version + targetSdk
- [ ] A5 Record signing certificate
- [ ] A6 Note split layout and hand off to decompile

## A1 — Package present?
`adb -s S shell pm list packages | grep <pkg>`.
- Present → A2.
- Absent → `human_steps`/`ask`: install the authorized build. If the operator provides an APK/AAB/XAPK,
  install with `adb -s S install-multiple base.apk split_*.apk` (modern apps are split). If it is a Play
  build, the operator installs from Play; you then pull it in A2–A3. Never pull an unrelated app.

## A2 — Paths (modern apps ship as split APKs)
`adb -s S shell pm path <pkg>` → returns several lines: `base.apk` plus
`split_config.<abi>.apk`, `split_config.<density>.apk`, `split_config.<lang>.apk`, and feature splits.
You need **all** of them; analysing only base.apk misses native libs, resources and dynamic features.

## A3 — Pull
For each path: `adb -s S pull <path> pentest/mobile/ENG/PKG/apk/`.
If `pull` is denied on a protected path, try `adb -s S shell pm path` again and
`adb -s S shell run-as <pkg>`? (only works on debuggable apps). Otherwise ask the operator for the source
APK set. Record a non-zero size per file.

## A4 — Version / SDK
`aapt dump badging apk/base.apk` → record `versionName`, `versionCode`, `compileSdkVersion`,
`targetSdkVersion`, `sdkVersion` (min), `application-label`, requested permissions. targetSdk matters:
≤27 trusts user CA store by default; 28+ needs a network-security-config patch (traffic-intercept T4).

## A5 — Signing cert (baseline for re-sign later)
`apksigner verify --print-certs apk/base.apk` (or
`keytool -printcert -jarfile apk/base.apk`). Record signer CN, SHA-256. This is the cert your repackaged
builds will NOT match — note it so you can explain the re-sign in the report and for App Links verification
(deeplink skill).

## A6 — Hand off
`inventory_out = {apk_dir, base, splits:[...], versionName, versionCode, targetSdk, minSdk, signerSha256,
permissions:[...]}`. No findings here unless A5 shows a known-bad debug signer in production (lead only).

## Guards
- Keep the pristine APK set untouched; all patching happens on copies in `patched/`.
- Don't pull or inspect other installed apps' APKs.
- A `v1`-only (JAR) signature on a modern app is a lead (Janus, pre-API-24) — note it, don't claim it.
