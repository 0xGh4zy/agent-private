---
name: azure-blob-public-container
description: Test Azure Storage accounts and containers for anonymous container listing and blob read, distinguishing Container-level, Blob-level and disabled public access from the exact error codes. Use for assets labelled azure-blob.
---
# Azure Blob — public container exposure

Read `offsec-cloud-misconfig-hub` first. Input: `azure_account` + `azure_container` assets.

## Key facts
- Anonymous users **cannot list containers in an account**; you must know or guess container names.
- A container has one of three anonymous levels:
  - **Container** → anonymous list + read (the bug class)
  - **Blob** → anonymous read of known blob URLs, no listing (often intended, e.g. CDN images)
  - **Private** → nothing
- Account setting `allowBlobPublicAccess=false` overrides all of it.
- The error **code in the XML body** is what distinguishes these. Always record it from the observation.

## Checklist (per account)
- [ ] Z1 Account exists
- [ ] Z2 Container list attempt for every recovered container name
- [ ] Z3 Container list attempt for the short common list
- [ ] Z4 Static website container `$web`
- [ ] Z5 Versions/snapshots listing for open containers
- [ ] Z6 Blob read proof (one sensitive-looking blob, HEAD)
- [ ] Z7 Write check → `human_steps`
- [ ] Z8 Classify + submit

## Z1 — Exists
`GET https://<ACCOUNT>.blob.core.windows.net/zzpoc0xgh4zy?restype=container&comp=list&maxresults=1`
| Response | Meaning |
|---|---|
| 404 `ContainerNotFound` | account exists, that container doesn't |
| 403 `PublicAccessNotPermitted` | account exists, public access disabled account-wide → remaining anonymous checks will fail; mark `skipped` with that reason, still run SAS skill if tokens exist |
| DNS failure / no response | account doesn't exist → `not_reproduced` |

## Z2/Z3 — Container listing
`GET https://<ACCOUNT>.blob.core.windows.net/<CONTAINER>?restype=container&comp=list&maxresults=5`
Recovered names first (first path segment of every observed blob URL, names in JS/APK). Then:
`assets, images, img, media, files, uploads, upload, public, static, content, data, docs, documents,
backup, backups, export, exports, logs, reports, invoices, attachments, temp, tmp, dev, test, staging, prod`
(1 req/s; stop after 25 consecutive misses.)

| Response | Classification |
|---|---|
| 200 `<EnumerationResults>` | **Container-level public** → listing open |
| 404 `ResourceNotFound` | container exists but **not listable** (Blob-level or private) — if a known blob URL in it returns 200, it is Blob-level |
| 404 `ContainerNotFound` | no such container |
| 403 `PublicAccessNotPermitted` | account-wide disabled |
| 403 `AuthorizationFailure` / `NoAuthenticationInformation` | private |

Two observations for every 200. Baseline: same URL with `maxresults=1`.

## Z4 — Static website
`https://<ACCOUNT>.blob.core.windows.net/$web?restype=container&comp=list&maxresults=5`
(URL-encode `$` as `%24` if needed). Also note `<ACCOUNT>.z<N>.web.core.windows.net` hosts. Sites often
hold source maps, `.env`, config JSON or backups next to the built app.

## Z5 — Versions / snapshots / deleted
For open containers only:
`...?restype=container&comp=list&maxresults=5&include=versions,snapshots`
Old versions can contain files the owner "deleted". If the service rejects the include anonymously, mark
`inconclusive` (not `done`).

## Z6 — Read proof
From the listing, pick one blob whose name suggests sensitivity (`.bak`, `.sql`, `.zip`, `.csv`, `.xlsx`,
`.env`, `.config`, `backup`, `export`, `invoice`, `passport`, `kyc`, `users`). `HEAD` it via the gateway
(`--method HEAD`) to show it is anonymously readable; record size and Content-Type. Do **not** download
contents unless a human decides it is needed for impact.

## Z7 — Write (human-gated)
Describe only: `PUT https://<ACCOUNT>.blob.core.windows.net/<CONTAINER>/poc_0xgh4zy_<random>.txt` with
`x-ms-blob-type: BlockBlob`, then DELETE. Anonymous write is rare but critical.

## Classification / severity hints
| Classification | Hint |
|---|---|
| `container_list_sensitive` (backups, PII, logs, configs, secrets) | high–critical |
| `container_list_public_assets` (images/CSS/JS intended public) | info — still scan names for backups/maps |
| `blob_level_public` | info (by design) unless predictable sensitive names |
| `old_versions_exposed` | raise one level above the current content |
| `anonymous_write` (human) | critical |

## False-positive guards
- CDN asset containers listing images are normal; the finding is **sensitive** content or listing of
  containers that should be private.
- `ResourceNotFound` ≠ nonexistent. Read the code.
- Never enumerate thousands of names; this is targeted guessing from recovered context.
