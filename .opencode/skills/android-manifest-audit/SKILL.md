---
name: android-manifest-audit
description: Audit the decoded AndroidManifest.xml to map the app's attack surface — exported components, permissions, intent filters/deep links, debuggable, allowBackup, cleartext traffic and network-security-config, FileProvider and task affinity. Produces the target list the active Android skills consume.
---
# Manifest audit (attack surface map)

Read `offsec-android-hub` first. Input: `manifest_path` from decompile. No device. Logs → `logs/N<n>.log`.
This skill mostly **reads and classifies**; it emits leads and the worklist for the active skills.

## Checklist
- [ ] N1 Global flags (debuggable, allowBackup, usesCleartextTraffic, NSC)
- [ ] N2 Permissions (dangerous + custom + protectionLevel)
- [ ] N3 Exported components inventory
- [ ] N4 Intent filters / deep links / App Links
- [ ] N5 Providers (FileProvider, grantUriPermissions, exported providers)
- [ ] N6 Task affinity / launchMode
- [ ] N7 Emit worklist + leads

## N1 — Global
- `android:debuggable="true"` in production → high lead (enables `run-as`, Frida without root, data pull);
  confirm it is the prod build, not your patched copy.
- `android:allowBackup="true"` (or unset on minSdk<31) → `adb backup` may extract app data → medium lead
  (verify in `android-local-storage`).
- `android:usesCleartextTraffic="true"` → HTTP allowed app-wide → feeds traffic-intercept + api-mapping.
- `networkSecurityConfig` → read `res/xml/<name>.xml`: `cleartextTrafficPermitted`, `<trust-anchors>`,
  `<certificates src="user"/>` (trusts user CA — easier MITM), and `<pin-set>` (cert pinning → bypass work
  in traffic-intercept). Record exactly.

## N2 — Permissions
List `uses-permission`. Flag dangerous combos (e.g. `WRITE_EXTERNAL_STORAGE` + sensitive data,
`REQUEST_INSTALL_PACKAGES`, `SYSTEM_ALERT_WINDOW` → overlay, `QUERY_ALL_PACKAGES`). For each custom
`permission` the app declares, record `protectionLevel`: a `normal`/unset protectionLevel guarding an
exported component is effectively no protection.

## N3 — Exported components (the core surface)
For every `activity`, `activity-alias`, `service`, `receiver`, `provider`, record `exported`:
- `android:exported="true"`, **or** `exported` unset **with** an `intent-filter` (implicitly exported on
  older targets), **or** the component is a provider with no permission.
- Note any `android:permission` guarding it and that permission's protectionLevel (from N2).
Output a table: component, type, exported, guarding permission, protectionLevel. This is the worklist for
`android-exported-components`.

## N4 — Intent filters / deep links
For each `intent-filter` list action/category/data. Classify `data` schemes:
- Custom scheme (`myapp://`) with `BROWSABLE` → web-reachable deep link.
- `http`/`https` with `android:autoVerify="true"` → App Link (verified; check `assetlinks.json` in
  deeplink skill). Without autoVerify → hijackable by other apps.
Record host/scheme/path(Prefix|Pattern). This is the worklist for `android-deeplink-webview`.

## N5 — Providers
- Exported `ContentProvider` with no/`normal` permission → direct query/traversal target.
- `FileProvider` → read its `res/xml/<paths>.xml`; `<root-path>`/`<external-path>` with broad roots +
  `grantUriPermissions` is a file-read/SSRF-ish lead if an exported component forwards a content URI.
Record authorities and path configs.

## N6 — Task affinity / launchMode
`taskAffinity` set to another package, or `singleTask`/`singleInstance` on an exported activity →
StrandHogg-style task hijack lead. Note, don't claim.

## N7 — Output
`inventory_out = {global:{debuggable,allowBackup,cleartext,nsc:{...}}, exported:[...], deeplinks:[...],
providers:[...], leads:[...]}`.
App-local findings here are **reported via the hub** (no backend URL). Backend hints (hosts in NSC) →
`scope_requests`.

## Guards
- Exported alone is not a vulnerability — it must do something unsafe with attacker input (proven in the
  active skills). Record exported components as leads, not findings.
- A permission-guarded component with a `signature` protectionLevel is only reachable by same-signer apps —
  not a cross-app surface. Note the distinction.
