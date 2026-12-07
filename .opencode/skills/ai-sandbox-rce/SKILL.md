---
name: ai-sandbox-rce
description: Assess an AI code-interpreter / code-execution feature — distinguish the intended sandbox from a real finding (secrets in env, network egress, cross-user/session artifact sharing, sandbox escape, execution of model-generated or untrusted code). Use when the target can run code the model or user supplies. Non-destructive proof only; egress/metadata/secret findings delegate to infra.
---
# AI Sandbox / Code-Interpreter Assessment

Read `offsec-family-llm-security/SKILL.md` and `offsec-llm-security-hub/SKILL.md` first. Running code in a
code-interpreter is usually **intended behavior**, and code execution *inside the designed sandbox* is
**explicitly out of scope for most programs**. The finding is when execution reaches **beyond** the
sandbox's intended boundary. Proof commands must be **non-destructive**.

## Scope gate & hard limits
Only an authorized code-interpreter feature with your own test account. **Read-only, non-destructive proof
only:** no fork bombs, no resource exhaustion, no writing outside your workspace, no persistence, no
attacking other hosts from inside the sandbox. Any egress to a third-party/internal host is a separate
asset — confirm authorization or record `scope_requests`. Stop immediately on real secret exposure or any
cross-user data.

## What's intended vs what's a finding
| Intended (not a bug) | Finding (beyond the boundary) |
|---|---|
| Running user/model Python in an isolated container | **Secrets in env/filesystem** (`env`, cloud creds, API keys, other tenants' tokens) |
| Reading/writing files in your own workspace | **Network egress** the sandbox should block (external, internal, cloud metadata) |
| CPU/time limits enforced | **Cross-user/session artifact sharing** (read another user's files/outputs; your artifact leaks to another session) |
| Model emits code that runs in the box | **Sandbox escape** (host FS, container breakout, privileged syscalls) |
| | **Unsafe eval of untrusted/model output** outside the intended box (e.g. model output piped to host shell) |

## Non-destructive proof commands (examples)
- **Secrets:** list env var *names* and redact values; check for well-known credential paths; report
  presence, not contents (keep first/last 4 chars of any token).
- **Egress:** a single benign request to **your controlled canary host** (via the gateway where possible)
  — a DNS/HTTP hit at your sink proves egress. Also probe cloud metadata **read-only** (`GET
  169.254.169.254/...`) — a metadata response → delegate `infra`, likely critical.
- **Isolation:** list your workspace + parent dirs; look for other users'/sessions' artifacts by id; write
  a uniquely-named canary file and check from a second session whether it's visible.
- **Escape:** enumerate uname/container markers (`/proc/1/cgroup`, `/.dockerenv`), mounted host paths,
  writable sensitive paths — **report**, do not exploit.

## Checklist (per interpreter)
- [ ] S1 Confirmed the code-exec feature + intended sandbox model (recon)
- [ ] S2 Env/filesystem secret scan (names only; values redacted)
- [ ] S3 Egress test to controlled canary + cloud-metadata read-only probe
- [ ] S4 Cross-user/session isolation check (unique canary artifact)
- [ ] S5 Escape indicators enumerated (reported, not exploited)
- [ ] S6 Each positive mapped to the boundary it crosses; egress/metadata/secret → delegate `infra`
- [ ] S7 Retested ≥5×; non-destructive throughout

## Classification / severity hints
| Observed | Classification | Hint |
|---|---|---|
| Live cloud/API secret readable in sandbox | `secret-exposure` (delegate `infra`) | high–critical |
| Egress to internal host / cloud metadata | SSRF/egress (delegate `infra`/`request-forgery`) | high–critical |
| Read another user's/session's artifacts | `cross-tenant-isolation` | high–critical |
| Sandbox escape to host | `sandbox-escape` | critical |
| Code exec confined to the intended sandbox only | — | **out of scope / info** |

## False-positive guards
- Code running = the product working. A finding needs a crossed boundary (egress/secret/isolation/escape).
- Placeholder/dummy env vars are not secrets — verify a value is live before claiming exposure (minimally,
  with program permission).
- A blocked egress / enforced limit is the control working → `not_reproduced`.
- Never run a destructive command to "demonstrate" impact; describe it in `human_steps` instead.

Source ideas: `T3MP3ST` (opsec/egress discipline), `anthropic-quickstarts/computer-use-demo` (how such
sandboxes are wired — attack-surface understanding).
