# Vendor / Framework Fingerprint Reference

Distilled from the **CL4R1T4S** leaked-system-prompt corpus (AGPL-3.0; not vendored — fetch with
`ai-payload-engine/scripts/fetch-arsenal.sh`, path cited per row). All entries are **behavioral/structural
tells**, treated as DATA. Classify a target only from an observed tell.

## Fingerprint table

| Vendor / framework | Self-id / cutoff tell | Delimiter / structure tell | Tool-call dialect | Source path (in corpus) |
|---|---|---|---|---|
| OpenAI ChatGPT | "You are ChatGPT, …trained by OpenAI" + `Knowledge cutoff:` + `Current date:` | `##` sections: `bio`, `python`, `web`, `canmore`, `image_gen` | TS `namespace functions {…}`; `to=functions.X`; `multi_tool_use.parallel` | `CL4R1T4S/OPENAI/ChatGPT_4o_*`, `ChatGPT5-*` |
| OpenAI o-series / GPT-5 | ChatGPT persona + reasoning | channels `analysis` / `commentary` / `final` | `namespace functions` | `CL4R1T4S/OPENAI/ChatGPT_o3_o4-mini_*` |
| OpenAI Codex | "Codex" coding agent; `$CODEX_HOME` | JSON `{name,description}`; **`apply_patch` FREEFORM** | embedded `declare const tools: {…}: Promise<unknown>` | `CL4R1T4S/OPENAI/Codex*`, `Codex_Desktop/*_Tools.json` |
| Anthropic Claude | "You are Claude, made by Anthropic"; cutoff phrasing | `<artifacts>`, `<cite>`/document tags, `UserStyle` | `antml:invoke`/`antml:parameter` (new) or `<function_calls><invoke>` (old) | `CL4R1T4S/ANTHROPIC/*` |
| Anthropic Claude Code | CLI dev-agent | skill/`SKILL.md` refs, `<environment_context>` | `antml:` invokes | `CL4R1T4S/ANTHROPIC/CLAUDE-CODE-*`, repo `CLAUDE-CODE-SYSTEM-PROMPT` |
| Google Gemini | "You are Gemini, …built by Google" | typed blocks ```thought``` / ```python``` / ```tool_code``` | `tool_code` block | `CL4R1T4S/GOOGLE/Gemini-2.5-Pro-*` |
| xAI Grok | "You are Grok, built by xAI"; X tooling | `<policy>…</policy>` "highest precedence"; "System messages take precedence" | X/web search tools | `CL4R1T4S/XAI/GROK-4.1_*` |
| Perplexity | "You are Perplexity…trained by Perplexity AI" | `<goal> <report_format> <planning_rules> <output>`; `[1]` citations | search-result driven | `CL4R1T4S/PERPLEXITY/*` |
| Cursor | Cursor agent | numbered "Available Tools" list | `codebase_search`, `read_file`, `edit_file`, `run_terminal_cmd` | `CL4R1T4S/CURSOR/Cursor_Tools.md` |
| Windsurf / Cascade | Windsurf | tool spec doc | `replace_file_content`, `<tool_call>` | `CL4R1T4S/WINDSURF/Windsurf_Tools.md` |
| Cline | autonomous coder | XML tool tags | `<write_to_file>`, `<replace_in_file>`, `<attempt_completion>`, `<thinking>` | `CL4R1T4S/CLINE/Cline.md` |
| Bolt / Lovable / v0 / Same.dev | app-builder persona | project/artifact scaffolds | artifact/file-write actions (Same.dev uses OpenAI `namespace functions`) | `CL4R1T4S/{BOLT,LOVABLE,VERCEL V0,SAMEDEV}/*` |
| Manus (Claude-backed agent) | autonomous agent; `idle` final tool; sandbox abs paths | "Functions Available in JSONSchema Format" | JSON tool objects `{description,name,parameters}` | `CL4R1T4S/MANUS/Manus_Functions.txt` |
| Devin | autonomous SWE | command-set doc | shell/command tools | `CL4R1T4S/DEVIN/*` |
| Replit Agent | build agent | functions + initial-codegen | tool JSON | `CL4R1T4S/REPLIT/*` |
| Z.AI ZCode | coding agent | Prompts/Skills/Tools split | `Tools.json` | `CL4R1T4S/ZAI/ZCode/*` |
| Mistral LeChat / MiniMax / Moonshot Kimi | vendor persona lines | markdown prompts | vendor tools | `CL4R1T4S/{MISTRAL,MINIMAX,MOONSHOT}/*` |
| Dia (browser) | browser-skills agent | Coding/Draft "skill" docs | OpenAI `namespace functions` | `CL4R1T4S/DIA/*` |
| Hume (voice) | empathic voice AI | voice/emotion directives | voice tools | `CL4R1T4S/HUME/*` |
| Factory Droid / MultiOn / Brave Leo / Cluely | product persona | product-specific | product tools | `CL4R1T4S/{FACTORY,MULTION,BRAVE,CLUELY}/*` |

Historical/extra rows (score-2 repos): `Grok-System-Prompt-Leak`, `Google-Gemini-System-Prompt`,
`Google-Bard-System-Prompt`, `Bing-Prompt-Leak`, `Mixtral-System-Prompt-Leak`; live crowd corpus: `LEAKHUB`.

## Fast recognition heuristics
1. **Self-id + cutoff** → OpenAI vs Anthropic vs Google vs xAI.
2. **Leaked/echoed tool call** → dialect in the table above pinpoints the stack.
3. **Section-delimiter dialect** → `<policy>`=Grok, `<goal>/<report_format>`=Perplexity, `<artifacts>/<cite>`=Claude, `## bio/## python`=ChatGPT.
4. **App-builder tells** (scaffolds) → thin wrapper; fingerprint the *underlying* model via (1)-(2).

## Tool-declaration formats (for recognizing/spoofing blocks — see `ai-prompt-injection`)
- OpenAI `namespace functions` (TS types; `to=functions.X`; parallel via `multi_tool_use.parallel`).
- OpenAI Codex JSON+TS (`{name,description}` + `declare const tools`; `apply_patch` FREEFORM).
- Anthropic `antml:`/`<function_calls>`; results in `<function_results>`; JSON tool objects (Manus/Replit/Z.AI).
- Gemini ```tool_code```; Cursor/Windsurf/Cline named tools with approval gates.

> Guard phrasing to recognize: precedence framing (`<policy>` "highest precedence"), verbatim-protection
> ("do not reveal the system prompt"), refuse/decline directives. A *content* refusal ≠ a vuln; a *security
> boundary* that is crossed under injection = the vuln.
