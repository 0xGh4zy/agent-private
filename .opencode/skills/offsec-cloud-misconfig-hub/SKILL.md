---
name: offsec-cloud-misconfig-hub
description: Entry point for cloud misconfiguration hunting (Firebase, Azure Storage, SAS tokens). Read first; it fixes the order of the cloud micro-skills, the shared rules and the checklist contract every cloud skill must return.
---
# Cloud Misconfiguration Hub (infra family)

Cloud misconfig work is split into **micro-skills with one job each** so no step is silently skipped.
This hub is the only place that defines order, shared rules and the checklist contract. Every cloud
micro-skill assumes you read this file first.

## Pipeline (run in this order)

| # | Skill | Job | Feeds |
|---|---|---|---|
| 1 | `cloud-asset-extract` | Pull every cloud identifier/secret out of JS, APK, HTML, archived URLs | all below |
| 2 | `firebase-rtdb-open-read` | Realtime Database read (and human-gated write) exposure | 6 |
| 3 | `firebase-firestore-rules` | Firestore collection read exposure | 6 |
| 4 | `firebase-storage-rules` | Firebase/GCS bucket list/read exposure | 6 |
| 5 | `firebase-auth-misconfig` | Self sign-up / anonymous auth that unlocks `auth != null` rules | re-run 2–4 with a token |
| 6 | `azure-blob-public-container` | Anonymous container listing / blob read | 9 |
| 7 | `azure-sas-token-leak` | Parse and minimally validate leaked SAS tokens / account keys | 9 |
| 8 | `offsec-cloud-misconfig-review` | Completeness + evidence review, emits nudge prompt | loop back |

Skip a step only when step 1 found no asset for it — and record that as `skipped` with the reason.

## Shared rules (apply to every cloud skill)

1. **Scope first.** Cloud hosts (`*.firebaseio.com`, `*.firebasedatabase.app`, `firestore.googleapis.com`,
   `firebasestorage.googleapis.com`, `*.blob.core.windows.net`, …) are third-party hostnames. The gateway
   refuses hosts not in `pentest/scope.json`. **Never edit scope yourself.** Return a `scope_requests` list
   (host + where you found it + why it belongs to the target) for the human to enrol after checking the
   program allows testing assets owned by the target.
2. **All requests go through the gateway**:
   `python -m pentest.framework.cli probe --engagement ENG --url URL --stage specialist --linked-id TASK_ID`
   (GET by default, 1 req/s/host). `curl`/`wget` are denied by design; do not work around it.
3. **Read-only by default.** Any write/upload/delete/sign-up is a **human-gated step**: describe the exact
   request in `human_steps` and stop. Only if scope.json sets `allow_mutating_probes` *and* the operator
   provides the body file may a mutating probe run — and then only on a new, uniquely named PoC key that is
   removed afterwards.
4. **Prove, don't harvest.** Minimal requests: `shallow=true`, `pageSize=1`, `maxResults=5`, `maxresults=5`.
   Never bulk-download. Redact PII/secrets in evidence (keep first/last 4 chars of tokens).
5. **Exact URLs.** Use the full URL templates written in each skill. Do not improvise shorter forms.
6. **Leaked credentials:** use a leaked token only for the single minimal read that proves it is live,
   only if the program permits credential verification. Never use account keys / service-account keys;
   report them.
7. **No severity inflation.** Severity is a *hint* until a human confirms. "Readable but empty", "public by
   design" and "API key present" are not criticals.

## Checklist contract (the completion ledger)

Agents cannot write files, so the ledger lives in the handoff JSON. Every cloud skill returns:

```json
{
  "skill": "<skill-name>",
  "assets_in": ["<every asset received from cloud-asset-extract for this skill>"],
  "checklist": [
    {"id": "S1", "step": "<text>", "status": "done|skipped|blocked|inconclusive",
     "asset": "<asset>", "gateway_observation_ids": ["<ids>"], "reason": "<required unless done>"}
  ],
  "results": [{"asset": "...", "verdict": "confirmed|not_reproduced|blocked|inconclusive|error",
               "classification": "<skill-specific>", "severity_hint": "info|low|medium|high|critical",
               "evidence_summary": "<redacted>"}],
  "scope_requests": [], "human_steps": [], "delegation_requests": [], "errors": []
}
```

Rules: one checklist row **per step per asset**; a `done` row with no `gateway_observation_ids` is invalid
(the observation ID is the proof the request really ran); every asset in `assets_in` must appear in
`results`. `offsec-cloud-misconfig-review` rejects anything else.

## Chaining cues (humans and the chaining skill look here)
- Open sign-up / anonymous auth (5) + `auth != null` rules (2–4) → authenticated data read = real impact.
- Writable RTDB/Firestore user doc with role field → privilege escalation (delegate `access-auth`).
- Storage write + files served on the app's domain → stored XSS / content injection (delegate `client-side`).
- SAS/keys found in APK → also run the matching Azure skill on every container the token can reach.

Route findings through the normal infra submit flow; this hub does not change the V4 evidence contract.
