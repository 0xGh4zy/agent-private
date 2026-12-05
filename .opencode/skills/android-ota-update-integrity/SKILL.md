---
name: android-ota-update-integrity
description: Assess over-the-air JS/code update mechanisms (Expo Updates, Microsoft CodePush, custom bundle downloads) and dynamic code loading for missing signature verification and cleartext/MITM-able delivery that lets an attacker run code in the app. Use for apps fingerprinted as Expo/CodePush or that download executable bundles.
---
# OTA update & dynamic code loading integrity

Read `offsec-android-hub` first. Inputs: framework verdict + Expo/CodePush config from decompile/bundle.
Logs → `logs/O<n>.log`. This is the class behind the CoinDesk-style finding: an app pulls a JS bundle at
runtime; if it isn't signature-checked and can be MITM'd, you control the app's code.

## Checklist
- [ ] O1 Identify the update mechanism + endpoint
- [ ] O2 Transport check (TLS / cleartext / pinning)
- [ ] O3 Signature / integrity verification check (static)
- [ ] O4 Dynamic-code-loading inventory
- [ ] O5 MITM delivery test → mostly `human_steps`
- [ ] O6 Classify + report

## O1 — Mechanism + endpoint
- **Expo Updates:** `assets/app.manifest`/`AndroidManifest` meta-data `expo.modules.updates.EXPO_UPDATE_URL`,
  `EXPO_UPDATES_CHECK_ON_LAUNCH`, `expo-updates` in bundle. Record the manifest/update URL.
- **CodePush:** `CodePushDeploymentKey` in strings/meta-data, `codepush` in RN bundle; default server
  `codepush.appcenter.ms` or a self-hosted URL.
- **Custom:** grep jadx/bundle for `DexClassLoader`, `PathClassLoader`, `createPackageContext`,
  `loadUrl` of a downloaded bundle, `.downloadBundle`, `.dex`/`.jar`/`.bundle` fetch. Record the URL.

## O2 — Transport
Is the update URL `https`? Is it covered by cert pinning (NSC pin-set / OkHttp CertificatePinner)? Does the
updater ignore TLS errors? A cleartext or unpinned update channel is the delivery half of the bug.
Record from NSC (manifest N1) + updater code.

## O3 — Signature verification (the deciding factor)
- Expo: is **code signing** configured? Look for `expo.modules.updates.CODE_SIGNING_CERTIFICATE` /
  `codeSigningMetadata`. **Absent → bundles are not verified** → MITM-replaceable (this is the core issue).
- CodePush: is `publicKey` set for bundle signing? Absent → unsigned updates.
- Custom: does the code verify a signature/hash of the downloaded payload against a pinned key **before**
  loading it? Grep for signature/verify/checksum around the loader. No verification → high/critical.
Record the exact class/method and the absence as the evidence.

## O4 — Dynamic code loading
Any `DexClassLoader`/`PathClassLoader` loading a file from cache/external storage/network → if the source is
attacker-reachable (world-writable path, cleartext download), that's code execution. Record source path +
whether it's writable (confirm in local-storage skill).

## O5 — MITM delivery test (human-gated)
Proving execution needs an active MITM of the update channel. Describe it in `human_steps`; run only with
explicit authorization and your own controlled payload:
1. Device proxied through your tool with your CA (traffic-intercept) or DNS-redirect the update host.
2. Return a modified-but-benign bundle (e.g. changes a visible string / shows a harmless alert) — never a
   malicious payload.
3. Observe the app render/execute your bundle → proof of code execution in app context.
If MITM is blocked by pinning you couldn't bypass, mark `blocked`; static absence of signing is still a
reportable finding on its own in many programs.

## O6 — Classify
| Classification | Hint |
|---|---|
| `unsigned_ota_mitmable` (no signing + cleartext/unpinned) | critical |
| `unsigned_ota_tls_only` (no signing, but TLS/pinned — needs CA/MITM) | high (note bar depends on threat model) |
| `dynamic_dex_from_writable_source` | critical |
| `signed_ota` | info / not_reproduced |

## Guards
- Only ever deliver a benign proof payload. Never ship real malicious code to the device, even your own.
- Distinguish "no signature verification" (reportable) from "signed but I couldn't verify" — don't overclaim.
- The transport host is usually third-party (Expo/AppCenter) — note scope carefully; MITM testing targets
  your own device + the in-scope app, not the third-party service.
