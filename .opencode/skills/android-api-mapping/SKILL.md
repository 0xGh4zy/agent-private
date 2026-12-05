---
name: android-api-mapping
description: Consolidate backend endpoints discovered from static bundles, decompiled code and intercepted traffic into a deduplicated API inventory with auth context and curl reproductions, then raise scope-checked leads to the api, access-auth and infra families. Use near the end of an Android run.
---
# Backend API mapping & routing

Read `offsec-android-hub` first. Inputs: `inventory_out.endpoints` from secrets-hunt, hybrid-bundle and
traffic-intercept. Mostly offline consolidation. Logs → `logs/P<n>.log`. This is where mobile work rejoins
the web/API hunting families.

## Checklist
- [ ] P1 Merge + dedupe endpoints
- [ ] P2 Classify auth model per endpoint
- [ ] P3 Diff live vs code (hidden/old APIs)
- [ ] P4 Build curl reproductions
- [ ] P5 Scope-check hosts → scope_requests
- [ ] P6 Raise family leads

## P1 — Merge
Combine endpoints from all sources. Normalize method+host+path (strip volatile IDs to `{id}`). Record where
each was seen (static/dynamic/both). Dynamic+static agreement = high confidence.

## P2 — Auth model
Per endpoint note: no auth / API key / bearer JWT / session cookie / custom header. Flag endpoints the app
calls **before login** (candidate unauth surface) and endpoints with an id in path/body (IDOR/BOLA
candidates). JWT present → note alg/claims for access-auth.

## P3 — Live vs code diff (the talk's historical-endpoint idea, mobile version)
Endpoints present in code/bundle but never seen in traffic = hidden/unused/old API versions (`/v1` while the
app uses `/v2`). These are prime bug-bounty targets. List them explicitly as "static-only" leads. Also note
version prefixes: if app uses `/v3`, probe-candidates `/v1`,`/v2` (for the family to test, in scope).

## P4 — curl reproductions
For each endpoint emit a curl with a placeholder for the test-account token:
`curl -s -X <M> 'https://host/path' -H 'Authorization: Bearer $TOKEN' -d '<body>'`. These go in the report
and let the api/access-auth families (and humans) replay fast. Redact real tokens to `$TOKEN`.

## P5 — Scope
Every backend host is third-party until the human confirms it's in the program. Emit `scope_requests`
(host + where found + why it's the target's). Do not probe out-of-scope hosts.

## P6 — Leads (route to families via hunter-lead, after scope confirmed)
| Pattern | Family | label |
|---|---|---|
| id in path/body, auth present | access-auth | idor / bola |
| pre-login endpoint returning data | access-auth / api | authentication-bypass |
| GraphQL endpoint | api | graphql |
| old/hidden API version | api | rest-endpoint-discovery |
| param reflected / SQLi-ish | injection | (via operator) |
| server-side URL param | request-forgery | ssrf |
| Firebase/Azure host | infra | firebase-*/azure-* (cloud pipeline) |

`python -m pentest.framework.cli hunter-lead --engagement ENG --source android-analyst --family <fam> --label <l> --url <in-scope-url> --note "from mobile: <source>"`.

## Guards
- You raise **leads**, not confirmed findings; the owning family + gateway verify them.
- Never invent endpoints; every entry traces to a source (file:line or a captured flow).
- Keep real auth tokens out of leads and the report (`$TOKEN`).
