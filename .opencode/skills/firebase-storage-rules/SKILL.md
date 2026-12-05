---
name: firebase-storage-rules
description: Test Firebase Storage / Google Cloud Storage buckets of a Firebase project for anonymous listing and object read, via both the Firebase Storage API (security rules) and the GCS JSON API (IAM). Use for assets labelled firebase-storage.
---
# Firebase Storage — list/read exposure

Read `offsec-cloud-misconfig-hub` first. Input: `firebase_bucket` assets (and derived
`P.appspot.com` / `P.firebasestorage.app`).

## Two separate access layers — test both
1. **Firebase Storage API** (`firebasestorage.googleapis.com`) → governed by Firebase **security rules**.
2. **GCS JSON API** (`storage.googleapis.com`) → governed by **IAM** (`allUsers` bindings).
A bucket locked in one layer can be open in the other.

## Checklist (per bucket)
- [ ] B1 Bucket exists / which name is real
- [ ] B2 Firebase API root list
- [ ] B3 Firebase API prefix lists (folders from code: `users/`, `uploads/`, `images/`, `documents/`, `backups/`)
- [ ] B4 GCS JSON API list (IAM layer)
- [ ] B5 Object metadata read for one sensitive-looking object
- [ ] B6 Authenticated re-test → `human_steps`
- [ ] B7 Upload check → `human_steps`
- [ ] B8 Classify + submit

## URL templates
- Firebase list: `https://firebasestorage.googleapis.com/v0/b/<BUCKET>/o?maxResults=5`
- Firebase prefix: `https://firebasestorage.googleapis.com/v0/b/<BUCKET>/o?prefix=<FOLDER>%2F&delimiter=%2F&maxResults=5`
- Firebase object metadata: `https://firebasestorage.googleapis.com/v0/b/<BUCKET>/o/<URL-ENCODED-PATH>`
- GCS list: `https://storage.googleapis.com/storage/v1/b/<BUCKET>/o?maxResults=5`

## Response table
| Response | Meaning |
|---|---|
| 200 `{"items":[...]}` / `"prefixes"` | listing allowed |
| 200 `{}` or `{"prefixes":[],"items":[]}` | listing allowed, empty at that prefix — try B3 |
| 403 "Permission denied. Could not perform this operation" (Firebase) | rules deny list |
| 401/403 "Anonymous caller does not have storage.objects.list access" (GCS) | IAM denies |
| 404 "The specified bucket does not exist" / `Not Found` | wrong name → try the other derived name |
| 412 / "service account ... missing permissions" | bucket exists but Firebase not linked → note, use GCS layer |

## B5 — Proving read
Pick one object whose **name** suggests sensitivity (`passport`, `id_card`, `invoice`, `.sql`, `.bak`,
`backup`, `export`, `.csv`, `.env`). Request metadata only (template above, no `?alt=media`). Record name,
size, contentType. **Do not download contents** unless a human decides it is required for impact, and then
only one object, redacted.

## B6 — Authenticated (human-gated)
Firebase Storage auth needs `Authorization: Firebase <ID_TOKEN>`. List the exact requests for every prefix
that was denied anonymously. Classic bug: `allow read: if request.auth != null` on `users/{uid}/...`
without `request.auth.uid == uid` → any user reads every user's files.

## B7 — Upload (human-gated)
Describe: `POST https://firebasestorage.googleapis.com/v0/b/<BUCKET>/o?name=poc_0xgh4zy_<random>.txt`
with a text body, then delete. If uploaded files are served from the app's own domain or rendered in-app,
note a possible stored-XSS/content-injection chain → delegate `client-side`.

## Classification / severity hints
| Classification | Hint |
|---|---|
| `list_open_sensitive` (IDs, invoices, backups, user uploads) | high–critical |
| `list_open_public_assets` (logos, app images) | info |
| `iam_allusers_list` (GCS layer) | medium+ depending on content |
| `auth_any_user_reads_all` (human B6) | high |
| `anonymous_upload` (human B7) | medium–high; higher with XSS chain |

## False-positive guards
- URLs with `?alt=media&token=<uuid>` are **download tokens by design** (capability links). Reading an object
  through its token is not a bug; listing or reading **without** the token is.
- Public marketing assets are intended.
- Empty listing at root is not "locked" — B3 must run.
