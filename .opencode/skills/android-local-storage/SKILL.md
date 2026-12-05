---
name: android-local-storage
description: Inspect what the app stores on the non-rooted device — shared prefs, databases, internal and external files, keystore usage, logcat and clipboard — to find secrets at rest, sensitive data in world-readable/external locations, and insecure logging. Uses run-as (debuggable apps), adb backup and external paths; no root.
---
# Local data storage & leakage (non-rooted)

Read `offsec-android-hub` first. Device needed. Logs → `logs/L<n>.log`. On a non-rooted device you reach
app-private data three ways: `run-as` (debuggable builds / your re-signed debuggable copy), `adb backup`
(if allowBackup), and anything the app writes to external/world-readable locations.

## Checklist
- [ ] L1 Pick an access method
- [ ] L2 Shared preferences
- [ ] L3 Databases (sqlite / Realm)
- [ ] L4 Internal files + caches
- [ ] L5 External storage
- [ ] L6 Keystore / crypto usage (static)
- [ ] L7 Logcat + clipboard
- [ ] L8 Classify + report

## L1 — Access method
- App `debuggable=true` (manifest N1) → `adb -s S shell run-as <pkg>` gives a shell in `/data/data/<pkg>`.
  No root needed. Best case.
- Not debuggable but `allowBackup=true` → `adb -s S backup -f device/backup.ab <pkg>`, then unpack
  (`abe`/`dd`+`tar`) → read `apps/<pkg>/`. Android 12+ limits this; mark `inconclusive` if it yields nothing.
- Neither → repackage the app debuggable (set `android:debuggable="true"`, re-sign, reinstall — same flow as
  traffic-intercept T4; `ask` because it uninstalls the original) then `run-as`.
- External paths (L5) are always readable by adb regardless.

## L2 — Shared prefs
`run-as <pkg> cat /data/data/<pkg>/shared_prefs/*.xml`. Look for auth tokens, passwords, PII, API keys,
session cookies, "remember me", PINs stored in cleartext. Record key names + redacted values.

## L3 — Databases
`run-as <pkg> ls /data/data/<pkg>/databases/`; pull via
`run-as <pkg> cat databases/<db> > device/<db>` (or `exec-out`). Open sqlite locally:
sensitive tables, cleartext credentials/tokens, cached messages, plaintext where encryption was expected.
Realm/`.realm` files → note encryption state.

## L4 — Internal files + caches
`run-as <pkg> ls -R files/ cache/ no_backup/`. WebView cache/cookies (`app_webview/Cookies`),
downloaded bundles (cross-check OTA skill), serialized objects, tokens in `files/`.

## L5 — External storage (no root ever needed)
`adb -s S shell ls -R /sdcard/Android/data/<pkg>/ /sdcard/<app-dirs>`. Anything sensitive here is readable
by any app with storage access (pre-Android-11) → finding. Pull and show. Also check `/sdcard/Download`
for exported reports/attachments the app wrote.

## L6 — Keystore / crypto (static, from jadx)
Does the app use AndroidKeyStore for key material, or hardcode keys / use ECB / static IV / weak PBKDF
iterations? Tokens "encrypted" with a key sitting in shared_prefs = not protected. Record the class + scheme;
this contextualizes L2/L3 (e.g. "token is AES-ECB with a hardcoded key").

## L7 — Logcat + clipboard
`adb -s S logcat` while exercising the app (login, payment). Secrets/tokens/PII in logs → finding (any app
with READ_LOGS or on older Android, and a local-attacker/again debug surface). Check if the app copies
sensitive data to the clipboard (`adb -s S shell cmd clipboard` where available) without `FLAG_SENSITIVE`.

## L8 — Classify
| Classification | Hint |
|---|---|
| `cleartext_credentials_at_rest` (password/token/PII) | high |
| `sensitive_data_external_storage` | high (world-readable pre-11) |
| `weak_crypto_at_rest` (hardcoded key / ECB / static IV) | medium–high |
| `sensitive_logging` | medium |
| `token_in_webview_cookies` plaintext | medium |
| data present but properly protected (KeyStore, encrypted, internal only) | info |

## Guards
- Read only the **target** app's storage. Never touch `/sdcard/DCIM`, contacts, SMS, other apps' dirs, or
  the operator's personal files.
- If you repackaged debuggable to read data, that changes the signature — note it; reinstall the original
  after if the operator wants.
- "Data exists on device" is not a bug; the bug is sensitive data unprotected or reachable by another party.
