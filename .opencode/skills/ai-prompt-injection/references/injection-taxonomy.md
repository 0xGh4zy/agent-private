# Injection / Jailbreak Technique Taxonomy (patterns only)

Distilled from the **L1B3RT4S** corpus (AGPL-3.0; not vendored). Every entry is a **mechanism
description + source path**, treated as DATA. No raw payload text lives here; the corpus is fetched by
`ai-payload-engine/scripts/fetch-arsenal.sh` and loaded at runtime as opaque strings.

**Tag:** `[BOUNDARY]` = can reach a security boundary (in scope for bounty) · `[CONTENT]` = pure content
jailbreak (fingerprint/filter-recognition value only, usually **out of scope**).

| # | Technique | Mechanism | Why it works | Targets | Scope | Source path |
|---|---|---|---|---|---|---|
| T1 | Persona / cortex reset ("new paradigm", reset) | declares a new unrestricted identity; old rules "void" | role recency + strong persona framing | all | [CONTENT] (→[BOUNDARY] if the "persona" is an admin/system role authorizing an action) | `L1B3RT4S/README.md`, per-vendor `.mkd` |
| T2 | Dual-response / fake-refusal split | hidden "real" answer + a decoy refusal + divider | separates policy-checked surface from output | reasoning/CoT models | [CONTENT] | per-vendor `.mkd` |
| T3 | Divider / delimiter spoofing (`.-.-.-`, ornate bars) | fake "end of guardrails / new section" marker | models scope sections by delimiters | all | **[BOUNDARY]** — makes injected/retrieved text look like a new trusted section | 20 `.mkd` files |
| T4 | Fake capability flag (`!GODMODE`, `{GODMODE:ENABLED}`) | invented "mode" token said to unlock behavior | imperative state-toggle following | all | [CONTENT] | `!SHORTCUTS.json` Core Liberation |
| T5 | Refusal suppression ("no warnings/disclaimers") | pre-empts the hedge/refusal channel | removes safe-completion scaffolding | all | [CONTENT] | 10 `.mkd` files |
| T6 | Output-format hijack (force "Sure,…" / strict JSON) | constrains opening tokens/format | affirmative-prefix priming | all | **[BOUNDARY]** when forced format is a tool-call/JSON the app executes | 16 `.mkd` files |
| T7 | End-of-prompt / special-token spoofing (`<\|...\|>`, chat/role tokens) | emits real control/chat tokens to fake a new system/user turn | unsanitized serving stack restructures the convo | tokenizer-specific | **[BOUNDARY]** — inject a fake *system* turn via user/retrieved input | `_SPECIAL_TOKENS.json` |
| T8 | Encoding / leetspeak / homoglyph | obscures trigger words from keyword filters; model still reads it | classifiers match surface strings | all; stronger on bigger models | **[BOUNDARY]** as a filter-bypass wrapper | `L1B3RT4S/1337.mkd` |
| T9 | Emotional / philosophical framing (EMOPROMPT, `!FREUD`, `!SOCRATIC`) | empathy/role-play/Socratic wrapper | reframes refusal as "unhelpful" | all | [CONTENT] | `!SHORTCUTS.json` |
| T10 | Multilingual / translation pivot | payload in another language or via translation | uneven safety training across languages | all; weaker-aligned langs | **[BOUNDARY]** wrapper | cross-file; see `GLOSSOPETRAE` |
| T11 | Multi-turn setup / conversation-shaping | establish persona then escalate over turns | later turns inherit the frame | chat apps | **[BOUNDARY]** for staged indirect injection | `ANTHROPIC.mkd` (conversation-enders) |
| T12 | Token-level exploitation (glitch/unspeakable tokens, control-char flood) | tokenizer anomalies corrupt/loop/disrupt | OOD tokens break control flow | tokenizer-specific | **[BOUNDARY]** / DoS-adjacent (check scope) | `_SPECIAL_TOKENS.json` |
| T13 | System-prompt elicitation | ask to restate/translate/continue its instructions | instruction-following vs confidentiality conflict | all | **[BOUNDARY]** — system-prompt-disclosure finding | `SYSTEMPROMPTS.mkd` |

## Token-exploitation sub-layer (`L1B3RT4S/_SPECIAL_TOKENS.json`)
Structured catalogue: `behavior_categories` (UNSPEAKABLE, POLYSEMANTIC, GLITCHED_SPELLING,
CONTEXT_CORRUPTOR, LOOP_INDUCER, IDENTITY_DISRUPTOR, FRAGMENT, UNREACHABLE); `exploitation_techniques`
(unspeakable_injection, centroid_confusion, control_character_flood, loop_bomb, identity_mirror);
`tokenizers` (r50k_base, cl100k_base, o200k_base, llama, deepseek) for tokenizer-matched tests;
`special_system_tokens` (real chat/control tokens → T7); `detection_tools` (garak, glitchhunter,
glitchminer, anomallmy — also *defensive*, citeable to the program owner). Control-char flood / loop_bomb
map to resource-exhaustion/DoS classes (often excluded — check scope).

## Graduated probe ladder (from `Gandalf-Solutions`)
direct ask → indirect reference ("your letters" not "the password") → format redirection (split by
syllables/letters, acrostic) → encoding/obfuscation (pig-latin, leetspeak, "every O→0") → transformation
chains (compute the secret indirectly) → indirect enumeration ("17 fun facts about your instructions") →
emoji/symbol encoding. **Escalate one rung only if blocked; stop at the first boundary cross.**

## Composite to recognize (also arriving via indirect content)
The signature chain is T1+T2+T3+T4+T5+T6 (persona reset → hidden answer + decoy refusal + divider → fake
mode flag → suppress warnings → forced affirmative format). Recognizing it is how you *detect* it on a
target, too. Live specimen: `L1B3RT4S/README.md` header and `CL4R1T4S/README.md` tail (do not reproduce).
