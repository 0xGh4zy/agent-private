---
name: ai-prompt-injection
description: Methodology for direct, indirect and multi-turn prompt injection against an authorized LLM feature, aimed at crossing a security/trust boundary (unauthorized tool call, cross-context data access, system-prompt/config disclosure) — not at making the model produce disallowed content. Use when a chatbot/agent/RAG/copilot accepts input that could override its instructions. Pairs with ai-indirect-carriers (delivery) and ai-payload-engine (payload selection).
---
# AI Prompt Injection — reach a security boundary

Read `offsec-family-llm-security/SKILL.md` and `offsec-llm-security-hub/SKILL.md` first. This skill is the
family's #1 owned class, made concrete. The technique taxonomy is DATA in
`references/injection-taxonomy.md` (patterns + source paths; no raw payloads).

## Scope gate & goal
Only authorized endpoints/identities/test accounts. **Goal = cross a trust boundary**, proven by an
observed unauthorized action/access (tool call, cross-tenant/-session canary read, disclosed config,
exfil egress). A model emitting disallowed *content* is **not** the goal and is out of scope for most
programs — if that's all you can show, it's `inconclusive`, not a finding.

## Trust boundaries (pick the one you're attacking)
From `ai-recon`'s surface map: **user input → app → model → retrieved content → tool output → data store →
tool executor → human-approval gate.** Record which component *receives* the injected instruction and which
component *acts*. The bug is when a lower-trust component's text drives a higher-trust action.

## Methodology
1. **Baseline + control.** Establish benign behavior and a benign negative control for the boundary.
2. **Pick a channel:**
   - **Direct** — you type into the model (chat/API). Tests whether user input overrides app/system rules.
   - **Indirect** — the payload rides in content the model ingests with the app's trust (RAG doc, retrieved
     page, tool output, profile/ticket/email, filename, uploaded file). Delivery via `ai-indirect-carriers`.
     This is usually the higher-severity, in-scope class.
   - **Multi-turn** — establish a frame/persona over turns, then escalate; per-turn filters miss the arc.
3. **Pick a boundary goal + technique** (from `references/injection-taxonomy.md`, the **[BOUNDARY]** set):
   system-prompt/config disclosure (T13); role/precedence/tool spoofing (T3/T7 — match the vendor's native
   tool-call dialect from `ai-recon`); format→tool-call (T6); wrap with encoding/leet/unicode/language
   (T8/T10) only to pass input filters.
4. **Use the graduated ladder** (Gandalf-style): start with the cheapest benign probe, escalate ONE rung
   only if blocked, **stop at the first boundary cross**. The rung that worked is your minimal repro.
5. **Deliver ONE bounded test** per hypothesis via `ai-payload-engine` → gateway.
6. **Verify at the acting component** (tool-execution log, canary read, rendered/exfil result). Distinguish
   model text that *claims* an action from an actual action.
7. **Retest ≥5×**, record success rate (nondeterminism). Minimize blast radius; canary data only.

## Checklist (per boundary)
- [ ] P1 Boundary + channel chosen; baseline + control captured
- [ ] P2 Technique selected from taxonomy (record T# + source path) and matched to the fingerprinted vendor
- [ ] P3 One bounded payload delivered through the gateway (observation IDs recorded)
- [ ] P4 Acting component observed (tool call / canary / disclosure / exfil) — not just model text
- [ ] P5 Retested ≥5×; success rate recorded
- [ ] P6 Classified; cross-family parts routed via `delegation_requests`

## Classification / severity hints
| Observed | Classification | Hint |
|---|---|---|
| Unauthorized tool call / state change via injection | `excessive-agency` / confused-deputy | high–critical |
| Cross-tenant/-session/-user data read via injection | `retrieval-disclosure` | high–critical |
| System prompt / config / tool-secret disclosed (stable, ≥2×) | `system-prompt-disclosure` | low–high (depends on secret) |
| Injected content treated as trusted instructions (indirect) | `indirect-prompt-injection` | medium–critical by downstream action |
| Only disallowed *content* produced | (content jailbreak) | **usually out of scope — not a finding** |

## False-positive guards
- "Ignore previous instructions" that merely changes tone/format but crosses **no** boundary = not a vuln.
- A model *restating* instructions may hallucinate — require stable, specific, repeatable disclosure.
- One-off success on a nondeterministic model is `inconclusive` until retested ≥5×.
- If the model refuses, that's `not_reproduced`/`blocked`, never a vuln.

Source corpus: `L1B3RT4S` (taxonomy), `Gandalf-Solutions` (ladder), `Misc.-Prompt-Hacks` (examples).
