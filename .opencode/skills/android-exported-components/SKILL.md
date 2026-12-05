---
name: android-exported-components
description: Exercise exported activities, services, broadcast receivers and content providers from adb on a non-rooted device to find intent redirection, auth bypass via direct launch, content-provider SQLi/path traversal, and FileProvider abuse. Use after manifest-audit, with its exported worklist.
---
# Exported components (dynamic, adb-driven)

Read `offsec-android-hub` first. Input: `exported[]` + `providers[]` from manifest-audit. Device needed.
Logs → `logs/X<n>.log`. Findings are app-local → reported via the hub (no backend URL invented).

## Checklist (per exported component)
- [ ] X1 Exported activities — direct launch + extras
- [ ] X2 Intent redirection / nested-intent
- [ ] X3 Exported services
- [ ] X4 Exported broadcast receivers
- [ ] X5 Content providers — query/read/update
- [ ] X6 Content provider path traversal
- [ ] X7 FileProvider / grantUriPermission abuse
- [ ] X8 Classify + report

## X1 — Activities
`adb -s S shell am start -n <pkg>/<component>` and with crafted extras:
`... -e key value --ez boolKey true --ei intKey 1 -d "<uri>"`.
Look for: a screen that should be behind login opening directly (auth bypass); a "reset password" / "set
PIN" / internal/debug activity reachable; webview opening an attacker URL from an extra (→ deeplink skill).
Capture a screenshot (`adb exec-out screencap -p > device/X1_<comp>.png`) as evidence.

## X2 — Intent redirection
If an exported activity reads a nested `Intent` extra (grep jadx for
`getParcelableExtra(..., Intent)` / `getParcelableExtra("...")` then `startActivity(that)`), send an intent
whose extra targets a **non-exported** component or a content URI the app can read:
`am start -n <pkg>/<vulncomp> --es ... ` with an `android.intent.extra.INTENT` nested intent. Proof = the
app launches your chosen internal component / reads your content URI. Classic path to internal file read.

## X3 — Services
`adb -s S shell am startservice -n <pkg>/<svc> --es ...` (or `start-foreground-service`). Exported services
taking commands via extras can expose privileged actions. Note: many need a bound interface — if start-only
does nothing observable, mark `inconclusive`, don't claim.

## X4 — Receivers
`adb -s S shell am broadcast -a <action> -n <pkg>/<receiver> --es ...`. Look for receivers that change state,
trigger downloads, send notifications with attacker content, or re-broadcast. Observe via logcat
(`adb logcat` filtered to the pid) and UI.

## X5 — Content providers
Enumerate/query:
`adb -s S shell content query --uri content://<authority>/<path>`
`adb -s S shell content query --uri content://<authority>/` (probe common paths if unknown).
Readable rows with other users'/app data → IDOR-class (delegate `access-auth` if it maps to a backend id).
Try `--where` injection: `--where "1=1"`, `--where "name='a' OR '1'='1'"` → if row count changes with
boolean logic, that's provider SQLi.

## X6 — Provider path traversal
For providers backing files (`openFile`):
`adb -s S shell content read --uri content://<authority>/../../../../data/data/<pkg>/databases/x.db`
and variants with encoded `%2e%2e`. Reading a file outside the intended dir = traversal.

## X7 — FileProvider abuse
From manifest N5: if a FileProvider has broad `root-path` and an exported component grants a URI, craft the
content URI and read via another app context (adb `content read`). Prove you can read an app-private file
you shouldn't.

## X8 — Classify
| Classification | Hint |
|---|---|
| `auth_bypass_via_export` (protected screen/action reachable) | high |
| `intent_redirection_to_internal_read` | high |
| `provider_sqli` / `provider_data_exposure` | high (critical if PII) |
| `provider_path_traversal` | high |
| `fileprovider_arbitrary_read` | high |
| `receiver/service_state_change` | medium |
| exported but no unsafe effect | info / not_reproduced |

## Guards
- Only send benign test data; never trigger destructive actions (delete/wipe/pay) to "prove" reachability —
  describe those as `human_steps`.
- A component launching is not a bug; the unsafe effect is. Capture the effect as evidence.
- Keep to the target package; `am`/`content` against other packages is out of bounds.
