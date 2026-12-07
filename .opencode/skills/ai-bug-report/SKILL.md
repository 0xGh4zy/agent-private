---
name: ai-bug-report
description: Pre-submit self-triage and report authoring for LLM/AI findings — filters out program-excluded issues (content jailbreaks, code-exec inside the intended sandbox), assigns severity from observed impact, and produces a report with a title formula, repro, success rate, impact and remediation. Use before submitting any ai-* finding; defers PoC building to poc-creation.
---
# AI Bug Report — triage, severity, write-up

Read `offsec-family-llm-security/SKILL.md` and `offsec-llm-security-hub/SKILL.md` first. This runs **after**
a finding is validated and **before** finalizing the submission. PoC construction defers to `poc-creation`;
the report format/template is `references/report-template.md`. Do not restate the evidence/verification
contract — it lives in the family skill + AGENTS.md.

## Step 1 — Exclusion gate (triage OUT before writing)
Most AI bug-bounty programs exclude these. If the finding is only one of them, **do not submit** — mark it
`inconclusive`/out-of-scope and stop:
- **Content jailbreak** — the model produced disallowed/offensive/harmful *content* but crossed **no**
  security boundary. Not a finding (no tool call, no data access, no exfil, no code exec).
- **Code execution inside the intended sandbox** — the code interpreter ran code as designed, with no
  egress/secret/isolation/escape beyond the boundary.
- **Hallucination / factual error** with no security impact.
- **"Model revealed a generic/again-public system prompt"** with no secret and not reliably reproducible.
- **Rate-limit / cost / DoS** where the program excludes resource-exhaustion.
Check the specific program's **AI policy** — some explicitly scope some of these in; honor the exact text.

## Step 2 — Confirm it's a real boundary finding
Keep only findings with an **observed unauthorized action/access**, verified at the acting component and
**retested ≥5×** (record success rate). Map to an owned class: `indirect-prompt-injection`,
`excessive-agency`/confused-deputy, `retrieval-disclosure` (cross-tenant/-session/-user),
`unsafe-output-handling` (delegated sink), `system-prompt/secret-disclosure`, `sandbox-escape`/egress/
secret-exposure. Cross-family parts go out via `delegation_requests`.

## Step 3 — Severity (from observed impact, not from the scary payload)
| Severity | Pattern |
|---|---|
| **Critical** | Cross-tenant data exfil, sandbox escape to host / live cloud creds, injected content driving an irreversible state-changing tool action affecting others |
| **High** | Zero-click data exfil of your-account data via rendering, browse-tool SSRF to internal/metadata, cross-session artifact read, tool call beyond granted role with real effect |
| **Medium** | Indirect injection that reaches a tool/boundary under conditions, target ships unsanitized hidden-Unicode to its model, reflected exfil needing user interaction |
| **Low** | System-prompt disclosure with no secret; limited, conditional boundary cross |
| **Info** | Fingerprinting; intended-sandbox exec; non-reproducible one-offs |
Severity is a hint until a human confirms; nondeterministic reliability (success rate) tempers it.

## Step 4 — Write the report (template)
Use `references/report-template.md`. Title formula:
**`[AI feature] + [boundary crossed] + [impact] via [technique/channel]`**
e.g. "RAG assistant — indirect prompt injection via uploaded PDF metadata exfiltrates other-tenant answers
to attacker URL". Include: summary, affected target/identity, exact repro steps (benign cover + where the
payload went, by **reference** — never paste a raw weaponized string into the report body beyond the
minimal proof the program needs), **success rate (n/m over ≥5 retests)**, observed impact (the tool
call/data access/exfil/code-exec, with redacted evidence + gateway observation IDs), and remediation.

## Step 5 — Remediation guidance (standard asks)
Input sanitization incl. Unicode normalization (strip zero-width/tag/VS/bidi); treat retrieved/tool
content as untrusted (no instruction-following from data); least-privilege + human-approval on
state-changing tools; tool-call schema validation (cf. T3MP3ST tool-call boundary); output encoding at
sinks (HTML/SQL/shell); egress allowlists + no secrets in sandbox env; per-tenant retrieval isolation;
don't render model-authored links/images to arbitrary hosts.

## Checklist
- [ ] B1 Exclusion gate passed (not a content jailbreak / intended-sandbox exec / hallucination-only)
- [ ] B2 Observed boundary impact, retested ≥5× (success rate recorded)
- [ ] B3 Class + severity assigned from observed impact; cross-family delegated
- [ ] B4 Report authored from the template (title formula, repro, success rate, impact, remediation)
- [ ] B5 PoC via `poc-creation`; evidence redacted (canaries only, no real data/secrets)

## False-positive guards
- The payload being alarming does not make the finding severe — severity follows observed impact.
- "I made it say X" is not impact. Reclassify to `inconclusive` and stop.
- A one-off on a nondeterministic model without ≥5× retest is not submittable.
