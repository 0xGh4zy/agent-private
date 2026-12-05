---
name: firebase-firestore-rules
description: Test Cloud Firestore collections of a Firebase project for unauthenticated (and self-signed-up) read access through the Firestore REST API, using collection names recovered from the app. Use for assets labelled firebase-firestore.
---
# Cloud Firestore — rules exposure

Read `offsec-cloud-misconfig-hub` first. Input: `firestore_project` (project ID) + `collections`
from `cloud-asset-extract`.

## Key facts
- Firestore has no anonymous "list all collections" over GET (`listCollectionIds` is POST), so the
  **collection names from the JS/APK are the whole game**. Extraction quality decides this skill.
- Rules are evaluated per request: a denied read returns **403 PERMISSION_DENIED even for a collection that
  doesn't exist**. So a 200 `{}` means *rules allowed the read* (collection empty or nonexistent) — a lead,
  not proof of data.

## Checklist (per project)
- [ ] F1 Confirm Firestore exists for the project
- [ ] F2 Read each recovered collection (pageSize=1)
- [ ] F3 Read the short common list
- [ ] F4 Subcollection reads for open docs (`users/<id>/...` patterns found in code)
- [ ] F5 Authenticated re-test → `human_steps` (needs Authorization header)
- [ ] F6 Write check → `human_steps`
- [ ] F7 Classify + submit

## URL template (default database)
`https://firestore.googleapis.com/v1/projects/<PROJECT_ID>/databases/(default)/documents/<COLLECTION>?pageSize=1`
Named databases: replace `(default)` with the name if the code calls `getFirestore(app, "<name>")`.
URL-encode `(default)` as `%28default%29` if the gateway rejects parentheses.

## F1 — Exists?
Request the template with a random collection `zz_poc_probe`.
| Response | Meaning |
|---|---|
| 403 `PERMISSION_DENIED` "Missing or insufficient permissions" | Firestore exists, rules deny → continue F2 (specific collections can still be open) |
| 200 `{}` | Firestore exists and rules allow reading an arbitrary collection → **very likely `allow read: if true` at a wildcard**; continue F2 to find real data |
| 403 "Cloud Firestore API has not been used in project ... or it is disabled" | No Firestore → `skipped` rest |
| 404 "The database (default) does not exist" | No default DB → check for named DB in code |

## F2/F3 — Collections
Recovered names first. Then: `users, profiles, accounts, admins, orders, payments, messages, chats, posts,
comments, notifications, config, settings, tokens, invites, reports, transactions, carts, products`.
| Response | Classification |
|---|---|
| 200 with `"documents": [...]` | `open_read` — record doc path + field names only |
| 200 `{}` | `rules_allow_read_empty` |
| 403 | denied |

Two observations for any 200 with documents. Baseline: same URL with `pageSize=2`.

## F4 — Subcollections
If code shows `collection(db, "users", uid, "orders")`, and `users` documents are readable, test
`.../documents/users/<doc-id-from-F2>/orders?pageSize=1`. Use only IDs you already observed.

## F5 — Authenticated (human-gated)
Firestore needs `Authorization: Bearer <ID_TOKEN>`; the gateway cannot set headers. If
`firebase-auth-misconfig` produced a token, add to `human_steps` the exact authenticated GETs for every
collection that was 403 unauthenticated. Typical bug: `allow read: if request.auth != null;` → any
self-registered user reads every user's documents.

## F6 — Write (human-gated)
Describe only: `PATCH .../documents/zz_poc_0xgh4zy/<random>` with a harmless field, then DELETE.
Also describe the self-escalation test: after sign-up, PATCH **your own** `users/<uid>` adding
`role`/`isAdmin`/`plan` fields and check whether the app honours it → delegate `access-auth`.

## F7 — Classification / severity hints
| Classification | Hint |
|---|---|
| `open_read` with PII/secrets/financial | high–critical |
| `open_read` non-sensitive | low/info (scan for secrets) |
| `rules_allow_read_empty` | info, but report the wildcard rule if F1 was 200 |
| `auth_any_user_reads_all` (from human F5) | high |
| `self_privilege_escalation` (human F6) | high–critical (access-auth) |

## False-positive guards
- Public catalog collections (`products`, `faq`) are usually intended.
- `{}` is not data. Do not claim exposure without a returned document.
- Never page through collections. `pageSize=1` only.
