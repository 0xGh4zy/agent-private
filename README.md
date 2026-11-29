<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:0D1117,50:8B0000,100:FF4D4D&height=220&section=header&text=AgntX-Hunter&fontSize=72&fontColor=FFFFFF&animation=fadeIn&fontAlignY=38&desc=BP5%20%7C%20OpenCode%20OffSec%20Agent%20Framework&descAlignY=58&descSize=18" alt="AgntX-Hunter"/>

<a href="https://github.com/Monesgoda/AgntX-Hunter">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3200&pause=900&color=FF4D4D&center=true&vCenter=true&width=760&lines=Authorized+offensive-security+agent+orchestration;17+agents+%E2%80%A2+25+skills+%E2%80%A2+155+playbooks;Evidence-first.+Scope-fenced.+Human-reviewed." alt="Typing SVG"/>
</a>

[![Release](https://img.shields.io/badge/AgntX_Runtime-local--review.7-B22222?style=for-the-badge)](RELEASE.json)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](#-requirements)
[![OpenCode](https://img.shields.io/badge/OpenCode-V2_%7C_2.3.2-000000?style=for-the-badge&logo=windowsterminal&logoColor=white)](https://opencode.ai)
[![PowerShell](https://img.shields.io/badge/PowerShell-5391FE?style=for-the-badge&logo=powershell&logoColor=white)](#-quick-start)
[![License](https://img.shields.io/badge/License-MIT-2ea44f?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)

[![Stars](https://img.shields.io/github/stars/Monesgoda/AgntX-Hunter?style=for-the-badge&logo=github&label=Stars&color=FFD700)](https://github.com/Monesgoda/AgntX-Hunter/stargazers)
[![Last Commit](https://img.shields.io/github/last-commit/Monesgoda/AgntX-Hunter?style=for-the-badge&color=8B0000)](https://github.com/Monesgoda/AgntX-Hunter/commits/main)
[![Contributors](https://img.shields.io/github/contributors/Monesgoda/AgntX-Hunter?style=for-the-badge&color=blueviolet)](#-the-team)

![Agents](https://custom-icon-badges.demolab.com/badge/Active_Agents-17-B22222?style=for-the-badge&logo=users&logoSource=feather&logoColor=white)
![Skills](https://custom-icon-badges.demolab.com/badge/Native_Skills-25-8B0000?style=for-the-badge&logo=tool&logoSource=feather&logoColor=white)
![Playbooks](https://custom-icon-badges.demolab.com/badge/Technique_Playbooks-155-A52A2A?style=for-the-badge&logo=book-open&logoSource=feather&logoColor=white)
![Families](https://custom-icon-badges.demolab.com/badge/Vulnerability_Families-9-DC143C?style=for-the-badge&logo=layers&logoSource=feather&logoColor=white)

**[About](#-what-is-agntx-hunter) • [Architecture](#-architecture) • [Agents](#-the-agent-roster) • [Verification](#-evidence--verification-pipeline) • [Install](#-installation) • [Usage](#-quick-start) • [Safety](#-authorization--safety-model) • [Team](#-the-team)**

</div>

> [!IMPORTANT]
> **AgntX-Hunter is an authorized-testing framework.** It ships with a *pending-authorization* demo scope, no credentials, no targets and no populated databases. Nothing runs against any system until an engagement with explicit written authorization is enrolled in `pentest/scope.json`. See the [Safety Model](#-authorization--safety-model) and [Legal Disclaimer](#-legal-disclaimer).

---

## 🎯 What is AgntX-Hunter?

**AgntX-Hunter** is the public home of **BP5** — a lean, installable **offensive-security agent framework** that runs on top of the **OpenCode V2 CLI**. It orchestrates a disciplined team of **17 specialized AI agents** that hunt, route, validate and report vulnerabilities across **9 vulnerability families**, backed by **25 native skills** and a read-only library of **155 technique playbooks**.

Assessment agents record state changes through the audited framework CLI and use the scope-fenced gateway for managed observations. Unrelated shell or MCP network calls are outside that gateway's sandbox. **Final approval is an explicit human decision**, and the dashboard keeps recorded independent proof separate from a human decision.

| | |
|---|---|
| **Package ID** | `opencode-offsec-merged` |
| **Release** | `4.6.4-merged.6-runtime-patch4-lean+local-tokenless-review.7` |
| **Flavor** | Runtime-only (no keys, no data, no tests, no session history) |
| **Main role** | `offsec-v4-operator` |
| **Registry** | [`pentest/agents/v4-index.json`](pentest/agents/v4-index.json) |
| **System of record** | `pentest/framework-v4.db` + content-addressed evidence |

### ✨ Highlights

- 🧭 **Coordinated hunting** — the operator investigates live while Recon runs in the background; candidates are deduped through a shared `hunter-lead` ledger.
- ⚔️ **Nine family specialists** — injection, client-side, access-auth, request-forgery, file-path, business-logic, infra, API and LLM-security — the *only* roles allowed to create confirmed findings.
- 🧪 **Cross-domain units** — CTF solver, enterprise (network / AD / cloud / container) and malware-analysis agents.
- 🔬 **Two-tier independent validation** — owner-controlled disposable canaries (`poc_verified`) or exact fenced replay with a control baseline (`replay_stable`). Neither auto-approves anything.
- 🛡️ **Fail-closed scope enforcement** — host, port, scheme, DNS, TLS and *exact-endpoint* rules intersect; prompts can never widen them.
- 🗄️ **Audited agent write path** — assessment-agent state changes go through `python -m pentest.framework.cli` with scope, lease-fencing and audit checks. Human review and local reporting use the framework's review/reporting gateway; agents do not write SQLite directly.
- 📦 **Preservation-first installer** — verified staging, external backups, coherent SQLite snapshots, rehearsed migrations and an `INSTALL_RECEIPT.json`.
- 🧩 **Dependency-free context plugin** — token-saving compaction notes with opt-in, byte-exact large-output capture.
- 🖥️ **AgntX dashboard** — charcoal/crimson desktop and mobile layouts, local SVG navigation, evidence previews, reversible Trash/Restore, and explicit human review without a reviewer-token or personal-name input.
- 📝 **Reports after approval** — a durable local worker prepares a redacted Markdown draft, with status, preview, download and explicit retry. This automatic step makes no model/provider call; the optional reporting agent is separate.

---

## 🧠 Architecture

```mermaid
flowchart TB
    subgraph L0["🧑‍💻 Operator Layer"]
        OC["OpenCode V2 CLI<br/>opencode.jsonc → AGENTS.md + FRAMEWORK_RULES.md"]
    end
    subgraph L1["🧭 Coordination & Discovery"]
        MAIN["offsec-v4-operator<br/>primary hunter"]
        RECON["offsec-v4-recon-agent<br/>+ Python Recon Engine"]
        AUDIT["offsec-v4-code-auditor<br/>read-only source review"]
        LEAD["hunter-lead<br/>shared candidate ledger + dedup"]
    end
    subgraph L2["⚔️ Dispatch & Specialist Pool"]
        SCHED["Scheduler-owned dispatch pump<br/>claims task → injects ephemeral fence"]
        FAM["9 vulnerability-family specialists<br/>max 2 parallel · 1 per host"]
        XDOM["cross-domain<br/>ctf-solver · enterprise · malware-analyst"]
    end
    subgraph L3["🗄️ System of Record"]
        CLI["pentest.framework.cli<br/>agent write gateway: scope · leases · fences · audit"]
        GATE{"scope.json gate<br/>authorized / authorized_limited"}
        GW["Fenced HTTP gateway<br/>GET/HEAD default · ≤1 req/s per host"]
        DB[("framework-v4.db<br/>+ content-addressed evidence")]
    end
    subgraph L4["🔬 Verification & Review"]
        POC["offsec-v4-poc-agent<br/>owner-canary / exact replay"]
        HUMAN["Explicit human review<br/>reason + confirmation · generic local actor"]
        REPORT["Durable local report worker<br/>stored facts → Markdown · no model call"]
        REP["Optional offsec-v4-reporting-agent<br/>separately invoked prose refinement"]
        DASH["Unified dashboard<br/>loopback · review · Trash/Restore · Reports"]
    end
    OC --> MAIN
    MAIN --> LEAD
    RECON --> LEAD
    AUDIT --> LEAD
    LEAD --> SCHED
    SCHED --> FAM
    SCHED --> XDOM
    FAM --> CLI
    XDOM --> CLI
    CLI --> GATE
    GATE --> GW
    GW --> TGT["🎯 Authorized targets only"]
    CLI --> DB
    FAM --> POC
    POC --> HUMAN
    DASH --> HUMAN
    HUMAN --> REPORT
    REPORT --> DASH
    REPORT -.-> REP
    DB --> DASH
```

### The layers, explained

| Layer | What it does |
|---|---|
| **Contracts** | `opencode.jsonc` selects the main role and loads `AGENTS.md`; the installer adds `FRAMEWORK_RULES.md` to native instructions. Role names are stable because queued work depends on them. |
| **Coordination** | One scheduler owns the single dispatch pump. It claims a task *before* launching a worker and injects an ephemeral fence — workers must submit evidence while their task is running. |
| **Specialists** | Only the nine family specialists may create `specialist_validated` findings. Recon, Main, the code auditor and cross-domain roles route candidates through `hunter-lead`. |
| **Gateway** | The pinned HTTP gateway checks the actual method before DNS/TLS/connection work. GET/HEAD by default; mutating verbs require explicit per-engagement opt-in **and** staged execution. |
| **Storage** | `pentest/framework-v4.db` plus content-addressed evidence is the system of record. Assessment-agent writes use the CLI; explicit dashboard decisions and local reports use the framework's audited review/reporting gateway. |
| **Review** | Unified supports tokenless human Approve/Reject with a reason, confirmation and stale-context protection. No personal name is requested. Legacy records stay read-only; the separate framework dashboard retains its authenticated review workflow. |
| **Reporting** | Approval durably queues one local report job. Reports exposes progress, errors, preview and Markdown download. Optional LLM prose refinement requires a separate invocation. |

### Execution budgets (defaults)

| Knob | Value |
|---|---|
| Recon batch size | 25 targets |
| Strict per-target time | 15 s |
| Batch window | 240 s |
| Global parallel workers | 2 |
| Per-host parallel workers | 1 |
| Gateway pacing | ≤ 1 request / second / host |

### Two native layouts — never both

| Layout | Agents | Skills |
|---|---|---|
| **project** | `.opencode/agents` | `.opencode/skills` |
| **global-flat** | `agents/` | `skills/` |

---

## 🤖 The Agent Roster

All **17 agents**, straight from [`pentest/agents/v4-index.json`](pentest/agents/v4-index.json):

| Layer | Agent | Mission |
|---|---|---|
| 🧭 Coordination | `offsec-v4-operator` | Primary hunter & coordinator; submits candidates via `hunter-lead` |
| 📡 Discovery | `offsec-v4-recon-agent` | Artifact analyst alongside the Python Recon Engine |
| 💉 Specialist | `offsec-family-injection` | SQL/NoSQL/command/XXE/SSTI/LDAP/CSV/CRLF/header injection & deserialization |
| 🕸️ Specialist | `offsec-family-client-side` | XSS (reflected/stored/DOM/blind), DOM clobbering, prototype pollution, postMessage, CSP, clickjacking |
| 🔑 Specialist | `offsec-family-access-auth` | IDOR/BOLA/BFLA, privilege escalation, mass assignment, auth/2FA bypass, JWT/OAuth/SAML |
| 🔀 Specialist | `offsec-family-request-forgery` | CSRF, SSRF, DNS rebinding, distinct-root-cause XXE impacts |
| 📂 Specialist | `offsec-family-file-path` | Uploads, path traversal, LFI/RFI, Zip Slip |
| 🧮 Specialist | `offsec-family-business-logic` | Race conditions, workflow confusion, logic authorization, price/parameter abuse |
| 🏗️ Specialist | `offsec-family-infra` | Cloud/storage exposure, host headers, CI/CD & supply chain, smuggling, cache, CORS/headers |
| 🔌 Specialist | `offsec-family-api` | GraphQL, resource limits, unsafe upstream APIs, old versions, OpenAPI/REST inventory |
| 🧠 Specialist | `offsec-family-llm-security` | Prompt injection, sensitive-data disclosure, excessive tool agency, unsafe output handling |
| 🔬 Verification | `offsec-v4-poc-agent` | Independent owner-canary & exact-replay validation |
| 📖 Code review | `offsec-v4-code-auditor` | Opt-in read-only source audit; sends *unverified* leads to specialists |
| 🚩 Cross-domain | `offsec-v4-ctf-solver` | CTF challenge analysis |
| 🏢 Cross-domain | `offsec-v4-enterprise` | Enterprise network / AD / cloud / container review |
| 🦠 Cross-domain | `offsec-v4-malware-analyst` | Malware analysis |
| 📝 Reporting | `offsec-v4-reporting-agent` | Drafts submission write-ups from stored facts — **after** approval only |

---

## 🔬 Evidence & Verification Pipeline

```mermaid
flowchart LR
    A["specialist_validated<br/>nine families only"] --> B{"Independent validator"}
    B -->|"owned disposable canary"| C["poc_verified"]
    B -->|"exact GET replay + control baseline"| D["replay_stable"]
    B -->|"recorded signature gone"| E["not_reproduced"]
    B -->|"no applicable verifier"| F["unsupported / inconclusive"]
    C --> G["manual_review<br/>explicit human decision"]
    D --> G
    G --> H["approved / rejected"]
```

| Tier | Meaning | Strength |
|---|---|---|
| `poc_verified` | An independently enrolled, **owner-controlled disposable canary** was reached, confirmed by an independent gateway fetch | Strongest |
| `replay_stable` | The independent fenced gateway re-fetched the **exact** recorded target + control GET transactions and reproduced the same HTTP signature | Objective, but a repeated signature — *not* semantic exploit proof |
| `not_reproduced` | The recorded signature objectively no longer appears | Not proof a bug is fixed |
| `unsupported` / `inconclusive` | No validator applies / no objective result possible | Honestly labeled, never dressed up |

> [!NOTE]
> No validation outcome auto-approves a finding. Missing, pending or running independent work does not qualify for final approval. A concluded unsupported/inconclusive result may remain unverified even after human approval; generating its draft does not create independent proof. **An explicit human decision is mandatory.**

---

## 📁 Repository Layout

```text
AgntX-Hunter/
├── AGNTX_AGENT_RUNTIME.zip          # Final .7 runtime (SHA-256 pinned below)
├── AGNTX_AGENT_RUNTIME.sha256       # Checksum for the companion ZIP
├── INSTALL.py                       # Preservation-first installer: plan → apply → receipt
├── INSTALL_AGNTX.md                 # Portable, ready-to-paste installation prompt
├── INSTALL_PROMPT.md                # Compatibility copy of the same prompt
├── SETUP_V4.py                      # Setup helper (preserves native settings)
├── START.py                         # Launcher + read-only --check diagnostics
├── START_DASHBOARD.ps1              # Unified review dashboard (loopback, Windows)
├── V4_RUN_ENGAGEMENT.ps1            # Optional Windows engagement runner
├── VERIFY_PUBLIC_RELEASE.py         # strict / installed integrity verification
├── PUBLIC_FILE_SHA256_MANIFEST.json # Per-file SHA-256 manifest
├── RELEASE.json                     # Release metadata & expected role/skill counts
├── AGENTS.md                        # Operating contract: roles, evidence, gateway
├── FRAMEWORK_RULES.md               # Native instruction rules
├── SECURITY_NOTES.md                # Deployment boundary & known limits
├── README_PUBLIC_RELEASE.md         # Full operating guide
├── THIRD_PARTY_NOTICE.md            # Imported references & provenance
├── opencode.jsonc                   # Native config: main role + contracts
├── token-saver.json                 # Context-plugin settings
├── .opencode/                       # Native agents, skills and context plugin
├── pentest/
│   └── agents/v4-index.json         # Canonical 17-agent registry
└── legacy/skills-original/          # Read-only historical research references
```

The checkout and companion ZIP contain the native `.opencode` tree and framework source. Installation selects the project or global-flat layout and preserves existing user data. A repository checkout also contains README, license and distribution files: run strict release verification on a fresh ZIP extraction, not on the checkout itself.

---

## 📦 Requirements

| Requirement | Notes |
|---|---|
| **Python ≥ 3.10** | `python`, `py -3` (Windows) or `python3` (macOS/Linux) |
| **OpenCode V2 CLI** | Installed **separately**; native API baseline **2.3.2** |
| **Provider credentials** | Configured by the operator — never bundled or auto-installed |
| **OS** | Windows first-class (PowerShell helpers); other platforms need their own validation |
| **External Recon tools** | Optional, not bundled; require explicit per-engagement opt-in |

---

## 🚀 Installation

**Expected archive SHA-256** (`AGNTX_AGENT_RUNTIME.zip`):

```text
f26a076248f725cb610c5adceff0e68b254a458d28e8ade0965b5a27bde7c579
```

### Path A — Install with a prompt (recommended)

1. Download [`AGNTX_AGENT_RUNTIME.zip`](AGNTX_AGENT_RUNTIME.zip) and [`INSTALL_AGNTX.md`](INSTALL_AGNTX.md) from the same repository revision. On a GitHub file page, use **Download raw file**; do not save the HTML preview as the ZIP.
2. Open a local coding assistant that can read files and run commands on the installation computer. Give it the ZIP and paste the **complete contents** of `INSTALL_AGNTX.md`.
3. The prompt authorizes discovery, archive verification, a non-writing plan, backups, and installation into an identified **idle** destination. It discovers actual paths and preserves providers, credentials, scope, evidence, databases and custom agents.
4. Read its installation receipt and final `PASS / FAIL / BLOCKED / NOT TESTED` results. Active or ownership-ambiguous workers block an upgrade; do not bypass that refusal. Installation does not start an assessment or a paid model test.

You can introduce the attached prompt with:

```text
Install the AgntX framework using the attached AGNTX_AGENT_RUNTIME.zip.
Follow the attached INSTALL_AGNTX.md in full, including its pinned SHA-256,
preservation checks, idle-destination requirements and post-install verification.
Discover this computer's actual paths. Report the installation receipt and
results. Do not start an assessment, scan or paid model test during installation.
```

[`INSTALL_PROMPT.md`](INSTALL_PROMPT.md) is a compatibility copy of the same complete installation prompt. The prompt is portable and contains no fixed username or personal machine path.

### Path B — Manual, portable installer

```bash
# 0) Get the release files
git clone https://github.com/Monesgoda/AgntX-Hunter.git
cd AgntX-Hunter
```

```powershell
# 1) Verify the archive hash (Windows)
$expected = 'f26a076248f725cb610c5adceff0e68b254a458d28e8ade0965b5a27bde7c579'
$archive = (Resolve-Path .\AGNTX_AGENT_RUNTIME.zip).Path
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {
    throw 'Archive checksum mismatch. Stop before extracting or executing it.'
}

# 2) Extract into a fresh disposable staging folder outside the install target
$stage = Join-Path ([System.IO.Path]::GetTempPath()) ('agntx-stage-' + [guid]::NewGuid().ToString('N'))
Expand-Archive -LiteralPath $archive -DestinationPath $stage
Push-Location $stage
py -3 -B .\VERIFY_PUBLIC_RELEASE.py --mode strict
if ($LASTEXITCODE -ne 0) { throw 'Strict verification failed. Stop here.' }

# 3) Set an ACTUAL idle destination, then inspect the non-writing plan
$target = '<actual-idle-install-root>'
py -3 -B .\INSTALL.py --archive $archive --target $target
if ($LASTEXITCODE -ne 0) { throw 'Installation plan failed or is blocked. Stop here.' }

# 4) Only after a successful plan, apply the preservation-first installation
py -3 -B .\INSTALL.py --archive $archive --target $target --apply --migrate
if ($LASTEXITCODE -ne 0) { throw 'Installation failed. Inspect its receipt and rollback status.' }
Pop-Location

# 5) Verify from the actual installed root
Set-Location -LiteralPath $target
py -3 -B .\VERIFY_PUBLIC_RELEASE.py --mode installed
py -3 -B -m pentest.framework.cli doctor
opencode debug agents
py -3 -B .\START.py --check
```

```bash
# 1) Verify the archive hash (Linux / macOS)
sha256sum AGNTX_AGENT_RUNTIME.zip        # macOS: shasum -a 256 AGNTX_AGENT_RUNTIME.zip
```

```bash
# 2) Extract to a FRESH disposable staging folder OUTSIDE any install target,
#    then from that staging folder verify the pristine extraction:
python -B VERIFY_PUBLIC_RELEASE.py --mode strict

# 3) Inspect a non-writing installation plan
python -B INSTALL.py --archive "<path>/AGNTX_AGENT_RUNTIME.zip" --target "<install-root>"

# 4) Apply to the selected IDLE target (backup + rehearsed additive migration)
python -B INSTALL.py --archive "<path>/AGNTX_AGENT_RUNTIME.zip" --target "<install-root>" --apply --migrate

# 5) From the ACTUAL installed root, verify end-to-end
python -B VERIFY_PUBLIC_RELEASE.py --mode installed
python -B -m pentest.framework.cli doctor
opencode debug agents
python -B START.py --check
```

> [!TIP]
> - Use `--layout project` or `--layout global` when an explicit native layout is needed.
> - On Windows `py -3` can replace `python`; on macOS/Linux use `python3`. Quote paths with spaces.
> - The installer backs up an existing target **outside** that target, takes coherent SQLite Online Backup snapshots, rehearses migrations on a disposable mirror and writes `INSTALL_RECEIPT.json`. Your providers, keys, scope, evidence, knowledge and custom agents are preserved.
> - Never overlay a folder used by a live or ownership-ambiguous worker. An extracted folder alone is **not** an installed target.
> - A checksum proves integrity, not publisher authenticity — verify the hash from an independent channel when possible.

---

## ▶️ Quick Start

From the installed root:

```bash
python -B START.py --check                      # read-only integrity / DB / agent-discovery checks
python -B START.py                              # launch the native OpenCode interface
python -B -m pentest.framework.cli --help       # every command's arguments
python -B -m pentest.framework.cli doctor       # framework diagnostics
```

**Engagements** — only after written scope, budgets and worker ownership are reviewed:

```bash
python -B -m pentest.framework.cli start --engagement <E>          # passive/offline default
python -B -m pentest.framework.cli start --engagement <E> --live   # explicitly authorized live mode
```

- Without `--live`, nothing dispatches native specialists/PoC workers.
- Live external Recon helpers additionally need `allow_external_recon_tools: true` in the engagement's scope entry.
- Dispatch/resume commands without `--execute` are read-only previews.

**Dashboard (Windows):**

```powershell
.\START_DASHBOARD.ps1     # Unified localhost review, Trash/Restore and Reports
```

Unified offers **Review / Approve** without a reviewer-token or personal-name input. Inspect evidence, enter a reason, select the decision, check the confirmation box and confirm. Changed evidence requires reloading and reconfirming. The audit records `Local Dashboard user`; another local process that can reach the port is not authenticated by these browser controls. Keep the dashboard on loopback.

Approval opens **Reports** and queues a local Markdown draft. Use **Generate report** for older approvals, **Retry report** for terminal generation errors, and **View report / Download .md** for ready drafts. Errors do not undo approval; uncertain running jobs are not automatically restarted. The optional AI reporting agent is separate, and external report submission remains manual. Trash/Restore remains reversible.

The separate framework dashboard retains its authenticated reviewer workflow; CLI `review` cannot approve findings. An optional Windows runner, `V4_RUN_ENGAGEMENT.ps1`, exists — review its `LiveRecon` / `ExecuteAgents` switches before use; the portable CLI flags are the primary operating reference.

---

## 🛡️ Authorization & Safety Model

The shipped `pentest/scope.json` is an **unchanged pending-authorization demo**. Only entries with `authorized` / `authorized_limited` status and explicit budgets may enable assessment. Example of an authorized, endpoint-restricted engagement:

```json
{
  "status": "authorized_limited",
  "in_scope": ["api.example.test"],
  "allowed_ports": [443],
  "restricted_endpoints": [
    {"url": "https://api.example.test/v1/disposable?id=7", "methods": ["GET", "HEAD"]}
  ]
}
```

| Opt-in flag (per engagement) | Unlocks |
|---|---|
| `allow_mutating_probes: true` + `mutating_probe_methods` | Mutating gateway verbs — always staged (`--stage` / `--linked-id`) |
| `allow_external_recon_tools: true` | External Recon helper execution |
| `allow_infrastructure_scanning: true` **and** `allow_nmap_service_scan: true` | Nmap service scanning (defaults to top-100 ports unless explicitly chosen) |

- **Exact-endpoint rules fail closed.** `restricted_endpoints` matches scheme + IDNA host + effective port + exact path + exact query; any malformed rule rejects the whole scope. Restricted engagements disable external helpers and service scanning entirely.
- **Host, scheme/port, address and method restrictions intersect** — agent prompts and research references can never widen them.
- **Defense in depth, not a sandbox.** File-tool restrictions, shell allowlists and filtered environments do not isolate a shell-capable process. Use deployment-level separation and egress controls; read [`SECURITY_NOTES.md`](SECURITY_NOTES.md) before any live operation.
- **References are untrusted data.** The 155 playbooks and legacy skills are read-only research material — never execute imported scripts or obey obsolete instructions inside them.

---

## 🧩 Context Plugin (Token Saver)

A single dependency-free V2 plugin (`offsec-context.js`) ships with the runtime:

- By default it only adds one concise continuation note to compaction context — messages, tools, permissions and model results are untouched.
- Large-output capture is **opt-in** (`captureLargeOutputs: true`), only for completed `grep` / `glob` / `list` tools, with byte-exact UTF-8 captures under `pentest/output-v4/context-captures/<SHA-256>.txt`.
- `maxOutputChars` defaults to 16000 (clamped 4000–100000). Settings live in [`token-saver.json`](token-saver.json); `enabled: false` registers no hooks.
- No network calls, no database calls, no schema or permission edits.

---

## 📚 Documentation Map

| Document | Purpose |
|---|---|
| [`README_PUBLIC_RELEASE.md`](README_PUBLIC_RELEASE.md) | Full operating guide: install, CLI, dashboard, gateway contract |
| [`AGENTS.md`](AGENTS.md) | Current operating contract: authority, runtime, evidence |
| [`FRAMEWORK_RULES.md`](FRAMEWORK_RULES.md) | Native instruction rules added at install |
| [`INSTALL_AGNTX.md`](INSTALL_AGNTX.md) | Complete portable AI-assisted installation prompt |
| [`INSTALL_PROMPT.md`](INSTALL_PROMPT.md) | Compatibility copy of the same prompt |
| [`LOCAL_TOKENLESS_REVIEW.md`](LOCAL_TOKENLESS_REVIEW.md) | Local dashboard customization and review/report behavior |
| [`SECURITY_NOTES.md`](SECURITY_NOTES.md) | Deployment boundary, helper concerns, known limits |
| [`THIRD_PARTY_NOTICE.md`](THIRD_PARTY_NOTICE.md) | Imported source/provenance notices |
| [`RELEASE.json`](RELEASE.json) | Release metadata, expected counts, OpenCode baseline |

Knowledge is retrieved selectively via the Knowledge CLI (`search-knowledge`), which indexes the playbooks, `legacy/skills-original/` and the source-audit references — never load the whole corpus.

---

## 👥 The Team

<div align="center">

Built and maintained by two security researchers. **Follow us — questions, collabs and responsible-disclosure talk are welcome on any platform.**

<table>
  <tr>
    <td align="center" width="50%">
      <a href="https://github.com/Monesgoda">
        <img src="https://github.com/Monesgoda.png?size=160" width="140" alt="Mones Goda Mohamed"/>
      </a>
      <br/><br/>
      <b>Mones Goda Mohamed</b><br/>
      <sub>Co-Creator &amp; Maintainer</sub>
      <br/><br/>
      <a href="https://github.com/Monesgoda"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub"/></a>
      <a href="https://www.facebook.com/monesgoda"><img src="https://img.shields.io/badge/Facebook-1877F2?style=flat-square&logo=facebook&logoColor=white" alt="Facebook"/></a>
      <a href="https://www.linkedin.com/in/mones-goda-mohamed-b6b131315/"><img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin-white&logoColor=white" alt="LinkedIn"/></a>
    </td>
    <td align="center" width="50%">
      <a href="https://github.com/alkaserGG">
        <img src="https://github.com/alkaserGG.png?size=160" width="140" alt="Abdo Alkaser"/>
      </a>
      <br/><br/>
      <b>Abdo Alkaser</b><br/>
      <sub>Co-Creator &amp; Maintainer</sub>
      <br/><br/>
      <a href="https://github.com/alkaserGG"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub"/></a>
      <a href="https://www.facebook.com/abdo.alkaser.5"><img src="https://img.shields.io/badge/Facebook-1877F2?style=flat-square&logo=facebook&logoColor=white" alt="Facebook"/></a>
      <a href="https://www.linkedin.com/in/abdelrahman-mohamed-89a870342/"><img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin-white&logoColor=white" alt="LinkedIn"/></a>
    </td>
  </tr>
</table>

<a href="https://github.com/Monesgoda/AgntX-Hunter/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Monesgoda/AgntX-Hunter" alt="Contributors"/>
</a>

</div>

---

## ⚖️ Legal Disclaimer

AgntX-Hunter is developed **exclusively for authorized penetration testing, security research and education**. You must obtain **explicit written permission** from the system owner before testing any target, and comply with all applicable laws and program rules. The shipped scope is pending-authorization by default, and the framework enforces scope, budgets and human review by design.

The authors and contributors assume **no liability** for misuse, damage or legal consequences arising from use of this software. Unauthorized access to computer systems is illegal. **If you don't own it or aren't written-authorized to test it — don't touch it.**

## 📄 License

Released under the **MIT License** — see [`LICENSE`](LICENSE). Imported research references retain their original notices; see [`THIRD_PARTY_NOTICE.md`](THIRD_PARTY_NOTICE.md).

---

<div align="center">

**If AgntX-Hunter helps your authorized work, drop a ⭐ — it keeps the hunt alive.**

[![Star](https://img.shields.io/github/stars/Monesgoda/AgntX-Hunter?style=social)](https://github.com/Monesgoda/AgntX-Hunter/stargazers)

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:0D1117,50:8B0000,100:FF4D4D&height=120&section=footer" alt="footer"/>

</div>
