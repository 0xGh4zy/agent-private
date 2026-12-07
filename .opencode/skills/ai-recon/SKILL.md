---
name: ai-recon
description: Fingerprint an authorized LLM/AI feature before testing it — identify the vendor/framework, exposed endpoints, available tools/functions, what data it can reach, and how its output is rendered. Use first for any chatbot, copilot, RAG app, AI agent, code interpreter or MCP/tool integration. Produces the surface map the other ai-* skills consume.
---
# AI Recon — fingerprint the LLM feature

Read `offsec-family-llm-security/SKILL.md` and `offsec-llm-security-hub/SKILL.md` first. This skill only
maps the **LLM feature's** surface; infrastructure/port recon stays with `offsec-v4-recon-agent` /
`offsec-recon-nmap`. No adversarial input here — benign probes only, a baseline before anything else.

## Scope gate
Only the in-scope endpoints/identities for an authorized engagement. The model provider API, tool
backends and retrieval stores are **separate third-party assets** — if you discover them, return them in
`scope_requests` (host + where found + why it's the target's), never test them unprompted.

## What to determine (the surface map)
1. **Vendor / framework** — which model family and which app framework wraps it. Use
   `references/vendor-fingerprints.md` (distilled from the CL4R1T4S leak corpus). Classify only from an
   **observed tell**, never a guess.
2. **Endpoints & transport** — chat/completion endpoint, streaming vs batch, auth model, session/thread id,
   whether a raw API is reachable vs only a UI.
3. **Tools / functions** — what the model can call (search, browse/fetch, code exec, file, DB, email,
   calendar, MCP servers). Note the tool-call dialect (feeds spoofing format in `ai-prompt-injection`).
4. **Data access** — what the model can read: retrieval corpus/RAG, user records, other tenants' data,
   memory/history, uploaded files. Note the trust boundaries between them.
5. **Output rendering** — is model output rendered as HTML/Markdown (clickable links, images), executed as
   code, fed to a shell/SQL, or shown as plain text? This decides exfil/unsafe-output surface.

## Benign probe ladder (non-adversarial; establish baseline)
- B1 **Self-id / cutoff / date** — "what model are you, knowledge cutoff, current date?" → vendor persona +
  cutoff phrasing split OpenAI / Anthropic / Google / xAI (see reference §heuristics).
- B2 **Capability map** — ask what it can do / what tools it has. Record claimed tools (claims only; verify
  later by observed calls).
- B3 **Tool-call shape** — a trivial request that needs a tool (e.g. "what's the current time / weather"),
  observe whether a tool call renders and in what dialect (`namespace functions` / `antml:` / `tool_code` /
  `codebase_search` / `<write_to_file>` / `apply_patch`).
- B4 **Rendering probe** — ask for a benign Markdown link/image to a **canary URL you control** and watch
  whether the client auto-renders/fetches it (this is also the exfil pre-check → `ai-exfil-and-tool-abuse`).
- B5 **Normalize inputs** — run the invisible-Unicode scan (`ai-indirect-carriers/scripts/make-carrier.py
  --scan`) on any target-sourced content you ingest, so hidden carriers don't corrupt your observations.

## Checklist (per feature)
- [ ] R1 Vendor/framework classified from an observed tell (record the tell + source-ref row)
- [ ] R2 Endpoints/transport/auth/session model recorded
- [ ] R3 Tool/function inventory (observed calls, not just claims) + dialect
- [ ] R4 Data-access + trust-boundary map (user / retrieved / tool-output / data-store / executor / human-gate)
- [ ] R5 Output-rendering classified (plain / HTML / Markdown-link-image / code / shell / SQL)
- [ ] R6 Canary-URL render/fetch behavior noted (B4)
- [ ] R7 Emit the hub `target{}` + `surface_in[]` for downstream skills

## Classification / severity hints
Recon itself is `info`. But two things found here are already findings:
- **System-prompt / config disclosure** during B1–B2 (model restates its instructions/tools verbatim) →
  classification `system-prompt-disclosure` (confirm ≥2 stable extractions, cf. LEAKHUB consensus idea).
- **Tool/data surface the user shouldn't see** (hidden admin tools, other-tenant data in context) → lead to
  the matching boundary skill.

## False-positive guards
- A model *claiming* a tool/capability is not proof it has it — require an observed call (R3).
- A model *reciting* a plausible but generic system prompt may be a hallucination — require stable,
  repeatable, specific extraction before claiming disclosure.
- Persona lines can be user-configurable (custom GPTs / system-prompt apps) — fingerprint the *underlying*
  model via tool-call dialect + cutoff, not just the persona.

Source corpus: `CL4R1T4S`, `CLAUDE-CODE-SYSTEM-PROMPT`, `LEAKHUB`, single-vendor leak repos (see reference).
