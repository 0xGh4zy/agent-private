---
name: android-apk-decompile
description: Decode the APK set with apktool and jadx, merge splits, and fingerprint the app framework (native Java/Kotlin, React Native/Hermes, Expo, Flutter, Cordova/Ionic, Xamarin/.NET, Unity/IL2CPP) so later skills know where the real code lives. Use after apk-acquire.
---
# Decompile + framework fingerprint

Read `offsec-android-hub` first. Output → `apktool/`, `jadx/`; logs → `logs/C<n>.log`. No device needed.

## Checklist
- [ ] C1 apktool decode (base + splits)
- [ ] C2 jadx decompile to Java
- [ ] C3 Merge split resources/libs into one view
- [ ] C4 Framework fingerprint
- [ ] C5 Emit layout map + framework verdict

## C1 — apktool (smali + resources + manifest)
`apktool d -f -o apktool/base apk/base.apk` and the same per split. Gives decoded `AndroidManifest.xml`,
`res/`, `assets/`, `lib/`, smali. The manifest here feeds `android-manifest-audit`.

## C2 — jadx (readable Java; best for reading logic)
`jadx -d jadx/ --deobf apk/base.apk 2>&1 | tee logs/C2.log` (jadx can take all splits:
`jadx -d jadx apk/base.apk apk/split_*.apk`). Decompile failures on some classes are normal; note count,
continue. For heavy obfuscation, `--deobf` gives stable renamed symbols.

## C3 — Merge view
Native libs live in `lib/<abi>/` inside splits, not base. Assemble one list of: all `*.so`, all `assets/`,
all `res/raw/`, `res/values/strings.xml` across base+splits so secrets-hunt and bundle skills see everything.

## C4 — Fingerprint (decides whether `android-hybrid-bundle` runs)
Check in this order and record the verdict:
| Signal | Framework |
|---|---|
| `assets/index.android.bundle` (text JS) | React Native (JS bundle) |
| `*.hbc` / bundle starts with Hermes bytecode magic `c6 1f bc 03` / `libhermes.so` | React Native + Hermes |
| `assets/app.manifest` + `assets/EXUpdates*` / `expo-updates` strings | Expo (OTA — see ota skill) |
| `libflutter.so` + `libapp.so` | Flutter (Dart AOT) |
| `assets/www/` + `cordova.js` / `index.html` | Cordova / Ionic |
| `assembblies/*.dll` / `libmonodroid.so` / `libxamarin*` | Xamarin / .NET |
| `libil2cpp.so` + `global-metadata.dat` | Unity (IL2CPP) |
| none of the above, classes in jadx are the app | Native Java/Kotlin |
A single app can be hybrid + native (e.g. RN with native modules) — record all that match.

## C5 — Output
`inventory_out = {framework:[...], manifest_path, jadx_dir, strings_paths:[...], so_files:[...],
assets_dirs:[...], bundle_hint:"assets/index.android.bundle|.hbc|libapp.so|assets/www|..."}`.
If framework is pure native, mark `android-hybrid-bundle` to be `skipped` with reason "native app".

## Guards
- Decompiled code is for reading; don't execute anything out of `jadx/`/`apktool/`.
- Obfuscation is not a finding. Deobfuscation errors are not findings.
