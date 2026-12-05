---
name: android-device-connect
description: Connect to the operator's non-rooted Android device over USB, fall back to Wireless debugging (pair/connect) when USB fails on Linux, profile the device, and verify every host tool the Android skills need. Use first in any Android engagement.
---
# Device connect + environment check

Read `offsec-android-hub` first. Logs → `pentest/mobile/<ENG>/<PKG>/logs/D<n>.log`. Always address the
device by serial once chosen: `adb -s <SERIAL>`.

## Checklist
- [ ] D1 adb present; server healthy
- [ ] D2 Device over USB (or diagnose)
- [ ] D3 Wireless fallback (only if D2 fails)
- [ ] D4 Pick + record the serial
- [ ] D5 Profile the device
- [ ] D6 Host toolchain check
- [ ] D7 Emit `inventory_out` (serial, android version, abi, tool availability)

## D1 — adb
`adb version` ; `adb start-server`. If adb is missing, this is a `blocked` stop with a human step
(install platform-tools); do not improvise.

## D2 — USB
`adb devices -l`
- `device` listed → good, go D4.
- `unauthorized` → the phone is showing an "Allow USB debugging?" dialog → `human_steps`: accept it on the
  device (tick "always allow"), then re-run.
- `no permissions` / empty on Linux → common udev issue. `human_steps`: add a udev rule for the vendor ID
  (`lsusb` to get it) and `sudo udevadm control --reload-rules && sudo udevadm trigger`, replug. Record,
  then try D3 as the faster path.
- nothing at all → go D3.

## D3 — Wireless debugging (Android 11+)
This is the Linux-flaky-USB fallback. It needs the device on the same network and Wireless debugging on.
1. `human_steps`: on device, Developer options → Wireless debugging → on → "Pair device with pairing code".
   The screen shows an IP:PORT and a 6-digit code.
2. `adb pair <IP>:<PAIR_PORT> <CODE>` (pairing port differs from the connect port).
3. Wireless debugging main screen shows a different IP:PORT for connect → `adb connect <IP>:<CONNECT_PORT>`.
4. `adb devices -l` → the `<IP>:<PORT>` entry is the serial.
For Android 10 and below over wifi, the one-time USB bridge is required: with USB attached
`adb tcpip 5555`, then `adb connect <IP>:5555`, then USB can be removed. If no USB works at all on Android
≤10, mark `inconclusive` and tell the operator.

## D4 — Serial
With one device, capture `adb get-serialno`. With several, list them and pick the target; record the exact
serial string and use `-s <SERIAL>` everywhere after. Never run adb commands ambiguously when >1 device.

## D5 — Profile
Record: `adb -s S shell getprop ro.build.version.release` (Android version),
`ro.build.version.sdk` (API level), `ro.product.cpu.abi` (so you pull the right Frida/split),
`ro.product.model`, and `adb -s S shell pm list users` (work profile?).

## D6 — Host tools (report availability, don't hard-fail)
Check and record presence + version: `adb`, `apktool`, `jadx`/`jadx-gui`, `apksigner`, `zipalign`,
`keytool`, `aapt`/`aapt2`, `frida`/`frida-tools`, `objection`, `nuclei`/`jadx` optional. For a missing
tool, add a `human_steps` install line and mark any later step that needs it `inconclusive` with that
reason — the step is not silently skipped.

## D7 — Output
`inventory_out = {serial, android_release, sdk, abi, model, work_profile, tools:{apktool:ver,...}}`.
Everything downstream reads this. No findings are produced by this skill.

## Guards
- Do not change any device setting here (proxy comes later and is restored). Do not enable/disable other
  developer options beyond what the operator already turned on.
- Wireless connections drop on sleep/network change; if a later skill loses the device, re-run D3 connect.
