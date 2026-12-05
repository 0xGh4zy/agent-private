---
name: firebase-auth-misconfig
description: Assess Firebase Authentication configuration of a project (project config, self sign-up, anonymous auth) to find tokens that unlock auth != null rules in RTDB, Firestore and Storage. Mostly human-gated because sign-up is a POST. Use for assets labelled firebase-auth.
---
# Firebase Auth — self sign-up / anonymous auth

Read `offsec-cloud-misconfig-hub` first. Input: `google_api_key` + `project_id`.

## The idea
Many Firebase backends protect data with `request.auth != null`, assuming only *their* users exist.
If the Identity Toolkit API lets anyone create an account (email/password or anonymous) with the public
API key — even when the app has no sign-up screen — anyone gets a valid token and those rules mean nothing.
Open sign-up **by itself is usually not reportable**; its value is what the token unlocks in skills 2–4.

## Checklist
- [ ] A1 Read project auth config (GET)
- [ ] A2 Check API key restrictions observed in A1
- [ ] A3 Email/password sign-up → `human_steps`
- [ ] A4 Anonymous sign-in → `human_steps`
- [ ] A5 Hand token to RTDB (R5), Firestore (F5), Storage (B6)
- [ ] A6 Classify (only as a chain)

## A1 — Project config (GET, gateway)
`https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key=<API_KEY>`
Record: `projectId`, `authorizedDomains` (unexpected domains → possible OAuth redirect issues → delegate
`access-auth`), and any sign-in provider hints. Errors:
| Response | Meaning |
|---|---|
| 400 `API_KEY_INVALID` / "API key not valid" | wrong/rotated key |
| 403 "Requests from this Android client application ... are blocked" / referer blocked | key is restricted → note as good control; sign-up from outside will likely fail too |
| 403 "Identity Toolkit API has not been used" | Auth not enabled |

## A3 — Email/password sign-up (human-gated: POST)
```
POST https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=<API_KEY>
Content-Type: application/json
{"email":"0xgh4zy+poc<random>@<your-domain>","password":"<random 20 chars>","returnSecureToken":true}
```
Result `idToken` = success; `ADMIN_ONLY_OPERATION` or `OPERATION_NOT_ALLOWED` = sign-up disabled (good).
Use a mailbox you own; delete the account afterwards:
`POST https://identitytoolkit.googleapis.com/v1/accounts:delete?key=<API_KEY>` body `{"idToken":"..."}`.

## A4 — Anonymous (human-gated: POST)
Same endpoint, body `{"returnSecureToken":true}`. `idToken` returned = anonymous auth enabled.
Anonymous tokens also satisfy `request.auth != null`.

## A5 — Hand-off
Put the token reference (never the raw token in evidence) into the hub JSON as
`"auth_token_available": {"project": "...", "type": "email|anonymous"}` and add `delegation_requests` to
re-run R5/F5/B6. RTDB accepts `?auth=<token>` over GET so R5 can run through the gateway; Firestore and
Storage need headers → human steps.

## A6 — Classification
| Classification | Hint |
|---|---|
| `signup_open_no_impact` | info — do not submit alone |
| `signup_open_unlocks_cross_user_data` | high–critical (submit with the RTDB/Firestore/Storage evidence) |
| `anonymous_auth_unlocks_data` | high–critical |
| `authorized_domain_unexpected` | lead for access-auth |

## False-positive guards
- A Google API key in a client app is expected. Restricting it is defence in depth, not a vuln.
- Sign-up open on an app that *has* public registration is intended.
- Never test password brute force, email enumeration spray, or SMS endpoints (cost abuse).
