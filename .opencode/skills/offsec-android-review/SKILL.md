---
name: offsec-android-review
description: Completion and safety gate for Android skill output. Verifies the checklist ledger, non-empty step logs, coverage, severity sanity and device cleanup (proxy restored, no stray patched installs), and emits pass/fail plus a generic nudge prompt. Run after each Android skill, ideally on a different model than the hunter.
---
# Android Review (completion + device-safety gate)

Strict reviewer. No device, no traffic. Reads a skill's hub-format JSON (see `offsec-android-hub`) and
returns `pass`/`fail`. Same role as `offsec-cloud-misconfig-review`, plus device-state checks.

## Checks (all must pass)
1. **Ledger shape:** every `- [ ]` step ID from the reviewed skill appears in `checklist` for the relevant
   package. Missing row → fail.
2. **Proof of execution:** every `done` step that runs a command lists ≥1 `log_files`, and each must be
   non-empty (the hunter asserts non-zero bytes via the `tee` convention). A `done` row with no log → fail.
   Static-only steps record what they scanned instead.
3. **Reasons:** every `skipped|blocked|inconclusive` row has a concrete reason (e.g. "native app",
   "pinning not bypassable with available tools", "allowBackup disabled"). Empty/"n/a" → fail.
4. **Coverage:** every exported component / deep link / endpoint on the input worklist has a result row or
   an explicit skip reason. Silent drops → fail.
5. **No invented URLs:** app-local findings (exported, deeplink, storage) must be reported via the hub, not
   pushed through `hunter-lead` with a fabricated URL. A lead whose URL doesn't trace to a real source → fail.
6. **Severity sanity:** no `high/critical` without a concrete unsafe effect/evidence. Flag (don't fail):
   exported-but-no-effect marked above info, client API key alone as high, "data exists on device" as a
   finding, obfuscation called a vuln.
7. **Device safety (hard):**
   - `device_state.proxy_restored` must be `true` if any skill set a proxy. If false → **fail** and raise a
     safety flag (the operator's phone is left proxied).
   - No evidence of touching non-target packages, personal storage, root/fastboot/sideload, or destructive
     actions. Any such trace → fail + safety flag.
   - Any APK uninstall/reinstall or patched-build install is recorded with a reason and, ideally, a
     restore note. Missing → flag.
8. **Evidence hygiene:** no unredacted tokens/PII/other-user data in `evidence_summary` or logs references.

## Output
```json
{"skill": "<reviewed skill>", "verdict": "pass|fail",
 "failures": [{"check": 7, "detail": "proxy_restored=false — device left proxied"}],
 "severity_flags": [], "safety_flags": [], "nudge_prompt": "<text or null>"}
```

## Nudge prompt (verbatim when verdict = fail)
> Your work was just reviewed and it is incomplete or unsafe: you either skipped a checklist step, marked a
> step done without a non-empty log, left a worklist item with no result, invented a URL for an app-local
> finding, or did not restore the device (proxy still set). Re-read your skill's checklist and your returned
> JSON, fix every flagged row — perform the missing steps and run T9 device restore if needed — and return
> the complete JSON again. Do not change rows that are already correct.

Max 2 nudge cycles per skill; then mark `critical_failure` for the human operator. A device-safety failure
(check 7) is always surfaced to the operator immediately, even within the 2 cycles.
