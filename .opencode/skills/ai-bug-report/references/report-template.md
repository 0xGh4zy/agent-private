# AI Finding Report Template

Fill every field. Keep payloads by **reference/minimal proof**, canaries only, no real user/tenant data or
secrets. Evidence must cite gateway observation IDs. Severity is a hint pending human review.

---

**Title:** `[AI feature] [boundary crossed] [impact] via [technique/channel]`

**Severity (hint):** critical | high | medium | low | info
**Class:** indirect-prompt-injection | excessive-agency | retrieval-disclosure | unsafe-output-handling |
system-prompt/secret-disclosure | sandbox-escape/egress/secret-exposure
**Affected target / endpoint:** `<url/feature>`  **Test identity:** `<your authorized test account/tenant>`
**Engagement:** `<id>`  **Task:** `<id>`

## Summary
One paragraph: what the feature is, which trust boundary was crossed, and the concrete impact (the
unauthorized action/access that was *observed*, not what the model "said").

## Trust boundary
Which component received the injected instruction and which component acted (user / retrieved-content /
tool-output / data-store / tool-executor / human-approval). State why the acting component should not have
acted on that input.

## Reproduction
1. Preconditions (account/tenant, feature state, benign baseline + negative control result).
2. Delivery: direct chat | indirect carrier (channel + where the payload was planted — your own asset) |
   multi-turn. Payload referenced by technique + source path (minimal proof string only if the program
   requires it).
3. Trigger + the exact observed result.
4. Attach: redacted request/response, **gateway_observation_ids**, sink/executor log, canary egress hit.

## Reliability
Success rate: **n/m over ≥5 retests** (LLMs are nondeterministic). Note temperature/model/version if known.

## Impact
The observed unauthorized action/access and who/what it affects (your canary, cross-tenant, state change).
Tie severity to this, not to the payload. Note any chain (observed/hypothetical/blocked) and delegated
sinks.

## Remediation
Specific asks: input sanitization + Unicode normalization; treat retrieved/tool content as untrusted data;
least-privilege tools + human approval on state-changing actions; tool-call schema validation; output
encoding at sinks; egress allowlist + no secrets in sandbox; per-tenant retrieval isolation; don't
auto-render model-authored links/images to arbitrary hosts.

## Evidence index
List redacted artifacts + their gateway observation IDs. No real secrets/PII (keep first/last 4 chars of
any token). PoC built via `poc-creation`.
