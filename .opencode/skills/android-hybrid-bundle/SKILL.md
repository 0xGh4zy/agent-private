---
name: android-hybrid-bundle
description: Extract and decode the application code of non-native Android apps — React Native JS (plain and Hermes bytecode), Expo bundles, Flutter Dart snapshots, Cordova/Ionic web assets, Xamarin/.NET assemblies and Unity IL2CPP — so endpoints, secrets and logic can be analysed. Use when decompile fingerprinted a hybrid framework.
---
# Hybrid bundle analysis

Read `offsec-android-hub` first. Runs only if `android-apk-decompile` found a non-native framework. Output →
`bundle/`; no device. Logs → `logs/H<n>.log`. Extracted JS feeds the JS-analysis mindset from the talk
(endpoints, secrets, gadgets).

## Checklist
- [ ] H1 Identify bundle(s) precisely
- [ ] H2 Decode to source
- [ ] H3 Endpoint + route extraction
- [ ] H4 Secret extraction (→ secrets-hunt / cloud)
- [ ] H5 Logic/sink review
- [ ] H6 Emit inventory + leads

## By framework

### React Native — plain JS
`assets/index.android.bundle` is JS (often minified). Beautify (`js-beautify`) into `bundle/rn.js`.
Treat exactly like web JS: pull `fetch`/`axios` base URLs, route strings, `__DEV__` blocks, API keys.

### React Native — Hermes bytecode
Bundle is `.hbc` or `index.android.bundle` starting with Hermes magic. Plain JS won't be there. Use
`hermes-dec` / `hbctool` (matching the Hermes version; record version from `libhermes.so`) to disassemble to
readable pseudo-JS into `bundle/hermes/`. If the exact tool/version isn't available, mark H2 `inconclusive`
with the reason and still `strings` the `.hbc` for URLs/keys (partial but useful).

### Expo
`assets/` has an Expo bundle + `app.manifest`/`app.config`. Decode the JS as RN above. The **update URL**
and signing config matter for `android-ota-update-integrity` — record `expo.updates.url`,
`codeSigningCertificate` presence, `EXUpdatesCheckOnLaunch`.

### Flutter (Dart AOT)
Logic is compiled into `libapp.so` (ARM). Not readable like JS. Do: `strings -n 6 lib/*/libapp.so` for URLs/
keys; note Flutter uses its own TLS (BoringSSL) so proxying needs the reFlutter/patched-engine approach
(flag to traffic-intercept). Deep logic RE is out of scope for the bot — mark as `inconclusive` beyond
string/endpoint extraction and hand to a human.

### Cordova / Ionic
Web app under `assets/www/`. Beautify JS, read `config.xml` (allowlist / `<access origin>`), check
`cordova-plugin-*` for native bridges. Same JS-analysis as a website; CSP in `index.html` matters.

### Xamarin / .NET
`assemblies/*.dll` (may be LZ4-compressed `assemblies.blob`). Decompress if needed, then decompile with
ilspycmd/monodis into `bundle/dotnet/`. Pull endpoints/secrets from IL.

### Unity (IL2CPP)
`libil2cpp.so` + `assets/bin/Data/Managed/Metadata/global-metadata.dat`. Use Il2CppDumper to recover method
names/strings into `bundle/unity/`. Usually only relevant for game backends; string/endpoint extraction is
the practical goal.

## H3/H4/H5
- H3 endpoints → `inventory_out.endpoints` → `android-api-mapping`.
- H4 secrets/cloud ids → `cloud-asset-extract` format → cloud pipeline.
- H5 sinks: `eval`, dynamic `require`, WebView bridges, deep-link routers, auth/token handling, insecure
  storage calls (AsyncStorage, SharedPreferences via RN) → leads to the matching skill.

## Guards
- Minified/obfuscated bundles are normal; partial recovery is fine — record what you couldn't decode as
  `inconclusive`, never as "clean".
- Don't claim a vuln from a bundle string alone; it's a lead until confirmed dynamically or against the
  in-scope backend.
