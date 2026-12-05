---
name: cloud-asset-extract
description: Extract every Firebase, Google Cloud, Azure Storage and AWS identifier or secret from collected JS bundles, inline scripts, APK/decompiled sources and archived URLs, and produce the asset inventory the cloud micro-skills consume.
---
# Cloud Asset Extraction

Read `offsec-cloud-misconfig-hub` first. This skill sends **no traffic**; it reads artifacts already
collected (recon JS, inline `<script>`, decompiled APK, wayback URL lists) and builds an inventory.

## Inputs (full paths, from the operator/recon handoff)
- `ARTIFACTS/js/` — external **and inline** JS, including lazy-loaded chunks and source maps
- `ARTIFACTS/apk/` — apktool/jadx output: `res/values/strings.xml`, `assets/`, `res/raw/`,
  `google-services.json`, `BuildConfig` classes, `lib/*/*.so` strings
- `ARTIFACTS/urls/` — archived URL lists (waymore/gau output)
If a folder is missing, mark its checklist row `skipped` with reason `artifact not provided`.

## Checklist
- [ ] E1 Scan JS (external + inline + chunks + .map sourcesContent)
- [ ] E2 Scan APK resources, assets, google-services.json, BuildConfig, native strings
- [ ] E3 Scan archived URL lists (SAS `sig=` URLs survive in archives for years)
- [ ] E4 Normalise + dedupe; derive implied assets (see "Derivations")
- [ ] E5 Attribute each asset to the target (where found, why it is theirs)
- [ ] E6 Emit inventory, `scope_requests`, and one `hunter-lead` per testable asset

(E1–E3 have no gateway IDs; instead record `files_scanned` count and `matches` count per row. A row with
`files_scanned: 0` is not `done`.)

## Patterns

**Firebase / Google**
| What | Regex |
|---|---|
| Google API key | `AIza[0-9A-Za-z_\-]{35}` |
| RTDB (us-central1) | `https://[a-z0-9\-]+\.firebaseio\.com` |
| RTDB (regional) | `https://[a-z0-9\-]+\.[a-z0-9\-]+\.firebasedatabase\.app` |
| Storage bucket | `[a-z0-9\-]+\.appspot\.com`, `[a-z0-9\-]+\.firebasestorage\.app`, `gs://[a-z0-9._\-]+` |
| Project ID | `projectId["']?\s*[:=]\s*["']([a-z0-9\-]+)`, `"project_id"\s*:\s*"([^"]+)"` |
| App ID | `1:\d{6,}:(android|ios|web):[0-9a-f]{8,}` |
| Firestore collections | `collection\(\s*[^,]*,\s*["']([^"']+)`, `\.collection\(["']([^"']+)`, `doc\([^,]*,\s*["']([^"']+)` |
| RTDB paths | `\.ref\(["']([^"']+)`, `ref\([^,]*,\s*["']([^"']+)`, `child\(["']([^"']+)` |
| GCP service account | `"type"\s*:\s*"service_account"`, `-----BEGIN PRIVATE KEY-----` |

**Azure**
| What | Regex |
|---|---|
| Storage endpoint | `([a-z0-9]{3,24})\.(blob|dfs|file|queue|table)\.core\.windows\.net` |
| Static website | `([a-z0-9]{3,24})\.z\d+\.web\.core\.windows\.net` |
| SAS token | `sv=\d{4}-\d{2}-\d{2}[^"'\s<>]*?sig=[A-Za-z0-9%+/=]+` |
| Connection string | `DefaultEndpointsProtocol=https?;AccountName=[^;]+;AccountKey=[A-Za-z0-9+/=]{80,90}` |
| SAS connection string | `SharedAccessSignature=sv=` |
| Container from URL | first path segment after `.blob.core.windows.net/` |

**AWS** (inventory only for now; skills to come)
`AKIA[0-9A-Z]{16}`, `ASIA[0-9A-Z]{16}`, `[a-z0-9.\-]+\.s3[.\-]([a-z0-9\-]+\.)?amazonaws\.com`,
Cognito identity pool `(us|eu|ap|ca|sa|me|af)-[a-z]+-\d:[0-9a-f\-]{36}`.

## Derivations (E4)
- From a project ID `P` with no RTDB URL seen, add candidates `https://P-default-rtdb.firebaseio.com`
  and `https://P.firebaseio.com` (mark `derived: true`).
- From `P`, add storage candidates `P.appspot.com` and `P.firebasestorage.app`.
- From an Azure blob URL `https://A.blob.core.windows.net/C/...`, record account `A` + container `C`.
- A SAS token is always stored **with** the URL it was attached to (account, container, blob).

## Output
```json
{"inventory": [
  {"type": "firebase_rtdb|firestore_project|firebase_bucket|google_api_key|azure_account|azure_container|azure_sas|azure_account_key|gcp_sa_key|aws_key|aws_bucket|cognito_pool",
   "value": "<redacted for secrets>", "found_in": "<file:line or URL>", "derived": false,
   "context": {"collections": [], "rtdb_paths": [], "project_id": "", "api_key_ref": ""}}
]}
```
Then for each testable asset, register a lead (after its host is in scope):
`python -m pentest.framework.cli hunter-lead --engagement ENG --family infra --label firebase-rtdb --url https://P-default-rtdb.firebaseio.com/ --source specialist --note "from ARTIFACTS/js/main.js:1234"`

Labels: `firebase-rtdb`, `firebase-firestore`, `firebase-storage`, `firebase-auth`, `azure-blob`, `azure-sas`, `cloud-secret-leak`.

## False-positive guards
- Google API keys are designed to be public in Firebase apps; a key alone is **not** a finding.
- Placeholders (`YOUR_API_KEY`, `xxxx`, docs/sample code in `node_modules` paths) → drop.
- Assets clearly belonging to a third-party vendor SDK, not the target → keep as `vendor`, do not test.
