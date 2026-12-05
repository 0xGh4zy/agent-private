---
name: offsec-android-hub
description: Entry point for Android app hunting on a NON-rooted physical device over USB or wireless adb. Read first; defines pipeline order, workspace layout, device safety rules, logging convention and the checklist contract every Android skill returns.
---
# Android Hub (offsec-v4-android-analyst)

Android work is split into micro-skills with one job each. This hub is the only place that defines order,
shared rules and the checklist contract. Every Android skill assumes you read this file first.

## Environment assumptions
- Physical device, **not rooted**. Access = `adb` shell user (uid 2000) + whatever the app itself exposes.
- Connected by USB debugging, or by Wireless debugging when USB is flaky on Linux.
- No `su`, no `/data/data` access except through `run-as` on a debuggable build (see `android-local-storage`).
- Interception and instrumentation happen by **repackaging the target APK** (network config patch or
  Frida gadget), never by rooting.

## Pipeline

| # | Skill | Job | Needs device |
|---|---|---|---|
| 1 | `android-device-connect` | Connect (USB → wireless fallback), profile device, check host tools | yes |
| 2 | `android-apk-acquire` | Get the real APK set (base + splits), install, record version/signer | yes |
| 3 | `android-apk-decompile` | apktool + jadx, detect framework (native/RN/Expo/Flutter/Cordova/Xamarin/Unity) | no |
| 4 | `android-manifest-audit` | Attack surface: exported components, deep links, backup, debuggable, NSC | no |
| 5 | `android-secrets-hunt` | Hardcoded keys/tokens/cloud assets → feeds `cloud-asset-extract` | no |
| 6 | `android-hybrid-bundle` | Pull and decode JS/Dart/.NET/IL2CPP code for non-native apps | no |
| 7 | `android-exported-components` | Exercise activities/services/receivers/providers via adb | yes |
| 8 | `android-deeplink-webview` | Deep links, App Links, WebView loadUrl/JS bridge/token leaks | yes |
| 9 | `android-ota-update-integrity` | Expo/CodePush/custom code download + dynamic code loading | partly |
| 10 | `android-traffic-intercept` | Proxy + CA + repackaging to see backend traffic | yes |
| 11 | `android-local-storage` | What the app stores and leaks (prefs, DBs, external, logcat) | yes |
| 12 | `android-api-mapping` | Backend endpoint inventory → leads for api/access-auth/infra | no |
| 13 | `offsec-android-review` | Completion + evidence + device-cleanup gate, nudge prompt | no |

Skip 6 only when step 3 says the app is pure native Java/Kotlin. Skip nothing else silently: record
`skipped` with a concrete reason.

## Authorization
- The **package name** must be in the program's scope (the human operator confirms it; recommended: list it
  under the engagement entry as `"android_packages": ["com.target.app"]`). The analyst never adds it.
- Backend hosts seen in the app are **not** automatically in scope: return them in `scope_requests`.
- Use **test accounts only**. Never log in with a real person's account.

## Device safety rules (the device is the operator's own phone)
1. Touch only the target package (and its patched copy). Never uninstall, clear, disable or modify any
   other package.
2. Allowed global change: `settings put global http_proxy` only, and **record the original value first and
   restore it** at the end of every session (`android-traffic-intercept` T9).
3. Uninstalling the original target (needed before installing a re-signed build) deletes its data → it is
   an `ask` action; state why before running it.
4. Never: `fastboot`, `adb sideload`, `adb root`, `disable-verity`, factory reset, wiping storage, reading
   the operator's personal files (`/sdcard/DCIM`, `/sdcard/Documents`, messages, contacts). Pull only
   app-related paths.
5. Don't install third-party APKs except: the target, its patched builds, and tools the operator approved.
6. Mutating backend actions (create/update/delete through the app or curl) follow the normal framework rules:
   only against your own test data.

## Workspace (tool output only, gitignored)
```
pentest/mobile/<ENG>/<PKG>/
  apk/        original APK set (base.apk + split_*.apk)
  apktool/    apktool decode
  jadx/       jadx sources
  bundle/     extracted RN/Hermes/Flutter/Cordova/.NET/IL2CPP code
  patched/    repackaged builds + signing keystore
  device/     files pulled from the device, screenshots
  logs/       one log per checklist step
```
Agents keep `write: false`/`edit: false`: you never hand-write files. Only command output lands here.

## Logging convention (proof a step really ran)
Every command in a checklist step is run as:
`<command> 2>&1 | tee -a pentest/mobile/<ENG>/<PKG>/logs/<STEP-ID>.log`
A step whose log is missing or **0 bytes** is not done. Always use `adb -s <SERIAL>` (serial from step 1)
and **full paths** for tools and files: if a tool "isn't found", re-check the path; never silently skip or
replace the tool with improvised code.

## Checklist contract
```json
{
  "skill": "<skill-name>", "package": "com.target.app", "serial": "<adb serial>",
  "checklist": [
    {"id": "M1", "step": "<text>", "status": "done|skipped|blocked|inconclusive",
     "log_files": ["pentest/mobile/ENG/PKG/logs/M1.log"],
     "gateway_observation_ids": [], "reason": "<required unless done>"}
  ],
  "results": [{"id": "<finding id>", "classification": "<skill-specific>",
               "verdict": "confirmed|not_reproduced|blocked|inconclusive|error",
               "severity_hint": "info|low|medium|high|critical",
               "location": "<file:line / component / URL>", "evidence_summary": "<redacted>",
               "repro": ["<exact adb/curl steps>"]}],
  "inventory_out": {}, "scope_requests": [], "human_steps": [],
  "delegation_requests": [], "device_state": {"proxy_restored": true}, "errors": []
}
```
App-local findings (exported components, deep links, storage) have no in-scope URL: return them here for
human review and reporting. **Never invent a URL** to push them through `hunter-lead`. Backend findings go
through `hunter-lead --source android-analyst` to the owning family, where the gateway verifies them.

## Chaining cues
- Deep link → WebView `loadUrl` without allowlist + auth header/JS bridge → token theft / account takeover.
- Exported activity accepting an `Intent` extra → intent redirection → non-exported FileProvider with
  `root-path` → arbitrary file read.
- Custom-scheme OAuth redirect without PKCE → code interception (access-auth).
- Secrets/cloud assets from the APK → run the cloud pipeline (`offsec-cloud-misconfig-hub`).
- Mobile-only or older API versions found in code → IDOR/BOLA candidates (access-auth / api).
- Unsigned OTA update + cleartext transport → remote code execution in the app context.
