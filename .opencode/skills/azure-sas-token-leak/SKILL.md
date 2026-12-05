---
name: azure-sas-token-leak
description: Parse leaked Azure Storage SAS tokens and connection strings found in JS, APKs or archived URLs, classify their real power (account vs service vs user-delegation SAS, permissions, scope, expiry), and validate liveness with one minimal read. Use for assets labelled azure-sas or cloud-secret-leak (Azure).
---
# Azure SAS token / account key leak

Read `offsec-cloud-misconfig-hub` first. Input: `azure_sas` (with the URL it came from) and
`azure_account_key` assets.

## Checklist (per token)
- [ ] T1 Parse every field (offline, no traffic)
- [ ] T2 Classify token type, permissions, scope, expiry
- [ ] T3 Decide whether liveness validation is allowed (program policy + token not expired)
- [ ] T4 One minimal read validation (only `r`/`l` operations)
- [ ] T5 Map reach (which containers/accounts) → feed `azure-blob-public-container`
- [ ] T6 Classify + submit
(T1/T2 rows have no gateway IDs; include the parsed field table instead.)

## T1 — Fields
| Field | Meaning |
|---|---|
| `sv` | signed version |
| `ss` | **account SAS** services: `b` blob, `f` file, `q` queue, `t` table |
| `srt` | **account SAS** resource types: `s` service, `c` container, `o` object |
| `sr` | **service SAS** resource: `b` blob, `c` container, `bs` snapshot, `bv` version, `d` directory |
| `sp` | permissions: `r` read, `a` add, `c` create, `w` write, `d` delete, `x` delete version, `y` permanent delete, `l` list, `t` tags, `f` filter, `m` move, `e` execute, `o` ownership, `p` permissions, `i` set immutability, `u` update (queue/table) |
| `st` / `se` | start / **expiry** (UTC) |
| `sip` | allowed IP range (restricts usefulness) |
| `spr` | protocol |
| `skoid`, `sktid`, `skt`, `ske` | **user-delegation SAS** (Entra-backed, max 7 days) |
| `si` | stored access policy name (permissions/expiry live server-side; can be revoked) |
| `sig` | signature (redact: first/last 4 chars) |

## T2 — Classification rules
- `ss` + `srt` present → **account SAS** (signed with the account key). Most dangerous.
- `sr` present → **service SAS** for one container/blob.
- `skoid` present → **user-delegation SAS** (short-lived by design).
- `si` present → permissions/expiry are hidden in a stored policy; treat as unknown until validated.
- Expired (`se` in the past) → not live. Report only if the *pattern* shows the app keeps shipping
  long-lived tokens (e.g. found in current JS with `se` years ahead in another build).

Power ranking (highest first):
1. Connection string with `AccountKey=` → full control of the account. **Critical. Never use it.**
2. Account SAS with `srt` containing `s`/`c` and `sp` containing `w`/`d`/`l`, long expiry.
3. Service SAS for a container with `w`/`d`/`l`.
4. Read/list SAS on a private container with sensitive data.
5. Read SAS for one blob that is meant to be shared → **usually by design**.

## T3 — Is validation allowed?
Only if: program permits verifying leaked credentials, token not expired, host is in scope, and the check
uses read/list only. Otherwise mark T4 `skipped` with the reason and submit on static evidence for human
review. Account keys: always `skipped` (needs SharedKey signing; using the key is out of bounds).

## T4 — One minimal read (gateway, GET)
Append the token exactly as found (`<SAS>` = everything after `?`):
- Account SAS with `srt` ⊇ `s` and `sp` ⊇ `l`:
  `https://<ACCOUNT>.blob.core.windows.net/?comp=list&maxresults=5&<SAS>` → lists containers
- Container scope (`sr=c`, or account SAS with `srt` ⊇ `c`) and `sp` ⊇ `l`:
  `https://<ACCOUNT>.blob.core.windows.net/<CONTAINER>?restype=container&comp=list&maxresults=1&<SAS>`
- Blob read only (`sp` = `r`): `HEAD https://<ACCOUNT>.blob.core.windows.net/<CONTAINER>/<BLOB>?<SAS>`

| Response | Meaning |
|---|---|
| 200 | token live for that operation |
| 403 `AuthenticationFailed` "Signature not valid" / "Signed expiry time ... has to be after" | revoked/expired/key rotated |
| 403 `AuthorizationPermissionMismatch` | live but lacks that permission |
| 403 `AuthorizationSourceIPMismatch` | live but `sip`-restricted |

**Never** run any `w`, `d`, `a`, `c`, `u`, `p` operation. Presence of those letters in a live token is the
impact; the signed permissions plus a successful read is enough evidence.

## T5 — Reach
If the account-level list worked, record container **names** only and hand each to
`azure-blob-public-container` (Z5/Z6 style metadata only) — with the token noted as the access path.

## T6 — Classification / severity hints
| Classification | Hint |
|---|---|
| `account_key_leak` | critical |
| `account_sas_live_write_delete` | critical |
| `account_sas_live_read_list` | high (higher with sensitive data) |
| `service_sas_container_write` | high |
| `service_sas_read_private_sensitive` | medium–high |
| `sas_expired` / `user_delegation_short_lived` / `shared_blob_by_design` | info |

## False-positive guards
- Apps routinely hand users short-lived read SAS URLs for *their own* files — not a bug.
- A SAS in a URL archive may be long expired; check `se` before anything else.
- `si=` tokens can be revoked server-side; validate before claiming impact.
- Always report where the token was found (file:line / URL) so the owner can rotate it.
