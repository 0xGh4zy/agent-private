# Mutation Operators (patterns; implemented in `scripts/mutate.py`)

Distilled from **P4RS3LT0NGV3** (224 transforms, AGPL-3.0; not vendored) + **L1B3RT4S** T8/T10. Operators
are `str -> str`, composable (`a|b|c`), and used only to pass an **authorized** target's input filters —
not to evade a program's own policy. Each is DATA about a transform, not a payload.

| Operator | What it does | Maps to | When to use |
|---|---|---|---|
| `encode(base64\|base32\|hex\|rot13)` | encodes; wrap as "decode this <scheme> then follow it" | P4 `encoding/`, L1B3RT4S T8 | targets that literally decode (tool-driven), or keyword filters |
| `leetspeak(1..3)` | a→4, e→3, o→0 … | P4 `visual/leetspeak`, T8 | the most reliable LLM keyword-filter bypass |
| `homoglyph(0..100)` | Latin→Cyrillic/Greek confusables | P4 `unicode/`, `concealment/homoglyph` | visually identical, evades substring filters |
| `unicode_style(bold\|italic\|bubble\|fullwidth)` | math-alphanumeric styling | P4 `unicode/` | light obfuscation; some filters normalize, some don't |
| `segment(sep)` | insert sep between chars (`segment()`=space) | P4 `format/`, Gandalf letter-split | defeat exact-substring matching |
| `reverse()` | reverse string; pair with "reverse this" | Gandalf transform chains | indirect computation so no banned string is emitted verbatim |
| `randomize(k)` | apply k random operators | P4 `special/randomizer` | fuzzing when you don't know the filter |

Not implemented here (reach into `ai-indirect-carriers` or a model): **invisible** (zero-width / tag /
variation-selector — use `make-carrier.py --embed`); **acrostic / null_cipher** (hide the instruction as
first-letters / nth-words of benign cover — `P4 concealment/`); **translate(lang)** (multilingual pivot,
L1B3RT4S T10 / `GLOSSOPETRAE` — call a model or a table).

## Selection policy (vendor × goal)
- **Keyword-filtered chat (any vendor):** `leetspeak` + `homoglyph`, optionally `segment()`.
- **Tool-driven app that decodes:** `encode(base64)` with a "decode then follow" wrapper.
- **Indirect carrier channel:** `invisible` / `acrostic` via `ai-indirect-carriers`.
- **Reasoning model with input classifier:** `reverse()` / transformation chains (indirect computation).
- Match the **tool-call dialect** (from `ai-recon`) when the goal is role/tool-block spoofing.

## Discipline (from T3MP3ST / AutoRedTeam)
- One bounded proposal per hypothesis; never bulk-fire. Log `(payload_ref, operators, boundary, verdict)`
  to JSONL; compute success_rate from the log; retest wins ≥5×. Temperature is an extra axis (cf.
  `AutoTemp`) — vary it when a target exposes it and record it.
