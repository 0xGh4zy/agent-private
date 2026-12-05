---
name: firebase-rtdb-open-read
description: Test Firebase Realtime Database URLs for unauthenticated read at the root and at app-specific child paths, classify the exposure, and prepare a human-gated write check. Use for assets labelled firebase-rtdb.
---
# Firebase Realtime Database — open read

Read `offsec-cloud-misconfig-hub` first. Input: `firebase_rtdb` assets + `rtdb_paths` from
`cloud-asset-extract`.

## Why this works
RTDB rules cascade top-down: a `.read: true` at any node exposes everything below it. Apps often lock the
root but leave a child (`/users`, `/chats`, `/public`, `/config`) open, so testing only `/.json` misses most bugs.

## Checklist (per database)
- [ ] R1 Resolve the database (name + region)
- [ ] R2 Root read, shallow
- [ ] R3 Child-path reads for every path from extraction + the short common list
- [ ] R4 Impact sample (only if R2/R3 open and keys suggest sensitive data)
- [ ] R5 Authenticated re-test (only if `firebase-auth-misconfig` produced a token)
- [ ] R6 Write check → `human_steps` only
- [ ] R7 Classify + submit

## R1 — Resolve
Request `GET https://<db>.firebaseio.com/.json?shallow=true`

| Response | Meaning | Action |
|---|---|---|
| 200 JSON object / `true` values | root readable | go R4 |
| 200 `null` | root readable, empty (rules open, no data) | still a lead; R3 |
| 401 `"Permission denied"` | root locked | R3 (children may be open) |
| 404 / "Firebase error. Please ensure that you spelled the name of your Firebase correctly" | no such DB | try next derived name; if none, `not_reproduced` |
| "Database lives in a different region. Please change your database URL to https://X.Y.firebasedatabase.app" | regional DB | re-run R2 on that exact URL (request scope for it) |
| 423 / "has been disabled by a database owner" or "deactivated" | DB disabled | `not_reproduced`, note it |

## R2 — Root read
`https://<db-host>/.json?shallow=true` — `shallow=true` returns only top-level keys, never full data.
Take **two** observations (needed for replay evidence). Baseline URL: same path with a different harmless
query, e.g. `https://<db-host>/.json?shallow=true&print=silent`.

## R3 — Child paths
For each path `p` in `rtdb_paths` (from JS/APK) plus:
`users, user, accounts, profiles, admins, chats, messages, orders, payments, transactions, config, settings, public, tokens, devices, notifications, logs`
request `https://<db-host>/<p>.json?shallow=true` (1 req/s, stop list after 20 misses in a row).
Keep the real app paths first — they matter more than the common list.

## R4 — Impact sample (minimal)
Only if keys look sensitive. Pull **one** record:
`https://<db-host>/<p>.json?orderBy="$key"&limitToFirst=1`
Record field **names** and redacted value shapes (`email: a***@***.com`). Never pull more.

## R5 — Authenticated re-test
If `firebase-auth-misconfig` returned a self-issued ID token for this project, RTDB accepts it as a query
param: `https://<db-host>/<p>.json?shallow=true&auth=<ID_TOKEN>`. Compare to the unauthenticated result.
Open-with-token but closed-without = `auth != null` rule → chain finding (impact depends on whether any
user should see *all* records). Redact the token in evidence.

## R6 — Write check (human-gated)
Add to `human_steps`, do not run unless scope allows mutating probes and a body file is provided:
```
PUT https://<db-host>/poc_0xgh4zy_<random>.json   body: {"poc":"authorized test, safe to delete"}
then DELETE the same URL; confirm GET returns null.
```
Never write to an existing path.

## R7 — Classification
| Classification | Severity hint |
|---|---|
| `open_read_sensitive` (PII, tokens, chats, payments) | high–critical |
| `open_read_nonsensitive` (public config, feature flags) | low / info — check for secrets inside |
| `open_read_empty` (`null`) | info; note "rules allow public read" |
| `auth_any_user_reads_all` (R5) | high if cross-user PII |
| `locked` | not_reproduced |

## False-positive guards
- Data meant to be public (leaderboards, app version config) is not a vulnerability by itself — but scan it
  for API keys, webhooks, internal URLs.
- One 401 at root is not "secure": R3 must run.
- `null` ≠ locked; `null` means readable and empty.

Return the hub checklist JSON. Delegate privilege-escalation ideas (writable `role`/`isAdmin`) to `access-auth`.
