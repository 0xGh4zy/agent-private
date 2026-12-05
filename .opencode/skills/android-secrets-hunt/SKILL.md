---
name: android-secrets-hunt
description: Hunt hardcoded secrets, API keys, tokens, endpoints and cloud identifiers across decompiled Java, smali, resources, assets, BuildConfig and native .so strings, classify exploitability, and feed cloud identifiers into the cloud-asset-extract pipeline. Use after decompile.
---
# Secrets + cloud asset hunt (static)

Read `offsec-android-hub` first. Inputs: `jadx/`, `apktool/`, strings/assets/so paths. No device.
Logs → `logs/S<n>.log`. This skill overlaps `cloud-asset-extract` on purpose: here you cover the Android
sources; hand cloud hits to that skill for testing.

## Checklist
- [ ] SH1 strings.xml + resources
- [ ] SH2 BuildConfig + code constants
- [ ] SH3 assets/ + res/raw (config files, bundles)
- [ ] SH4 Native .so strings
- [ ] SH5 Classify + triage (exploitable vs benign-by-design)
- [ ] SH6 Emit cloud `inventory_out` + leads

## Where to look
- `res/values/strings.xml` (and `strings.xml` in splits): `google_api_key`, `gcm_defaultSenderId`,
  `firebase_database_url`, `google_storage_bucket`, `project_id` (this is `google-services.json` flattened).
- `BuildConfig` classes in jadx: base-URLs, API keys, feature flags, `DEBUG` booleans.
- `assets/`: `.json`/`.properties`/`.env`/`google-services.json`, JS/Dart bundles (hand to bundle skill),
  `.p12`/`.jks`/`.pem`/`.bks` (embedded keystores/certs — note, don't exfiltrate beyond proving presence).
- `lib/<abi>/*.so`: `strings -n 8 lib/.../libX.so | grep -Ei 'http|key|secret|token|api'` — devs hide keys
  in native code thinking it's safe; it isn't.

## Patterns (run across the merged tree)
Reuse the full regex table in `cloud-asset-extract` (Firebase/Google/Azure/AWS/GCP). Add Android-common:
| What | Regex |
|---|---|
| Generic bearer/JWT | `eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}` |
| Google OAuth client | `[0-9]+-[0-9a-z]+\.apps\.googleusercontent\.com` |
| Slack / webhook | `xox[baprs]-[0-9A-Za-z\-]+`, `https://hooks\.slack\.com/services/\S+` |
| Stripe | `sk_live_[0-9A-Za-z]{20,}`, `pk_live_` |
| Private key | `-----BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY-----` |
| Base URLs | `https?://[a-z0-9.\-]+\.[a-z]{2,}(/[^"'\s]*)?` |

## SH5 — Classify (this is the part that separates signal from noise)
| Finding | Verdict |
|---|---|
| Server-side secret (Stripe `sk_live`, private key, DB creds, admin API token) | high–critical, report |
| Cloud creds (Firebase/Azure/AWS actionable) | hand to cloud pipeline; severity = what it unlocks |
| Third-party API key that is **meant** to be client-side (Google Maps, Firebase API key) | info unless unrestricted (test restriction) |
| Endpoints / base URLs | not secrets → feed `android-api-mapping` + `scope_requests` |
| Analytics/ads SDK keys | usually info |

## SH6 — Output
`inventory_out.cloud` = the asset list in `cloud-asset-extract` format (so the cloud hub consumes it
directly). `inventory_out.endpoints` = base URLs for api-mapping. Non-cloud server-side secret leaks are
findings reported via the hub; if a secret maps to an in-scope host, raise a `hunter-lead`
(`--source android-analyst --family infra --label cloud-secret-leak`) after scope confirmation.

## Guards
- A client API key alone is almost never a valid bug; prove it is unrestricted and abusable.
- Don't treat obfuscated strings or example/placeholder keys as real. Verify format + context.
- Validate a live key only within program policy (e.g. a single Google Maps static-map request to prove it
  is unrestricted) — never run up cost or touch third-party data.
