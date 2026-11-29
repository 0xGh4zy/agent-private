# Install the AgntX agent framework

Give this prompt and its companion ZIP to a local coding assistant with filesystem
and command access. This request authorizes local discovery, integrity checks,
backups and installation into an identified idle destination. Merely downloading
these files does not install the framework.

Companion archive: `AGNTX_AGENT_RUNTIME.zip`  
Package ID: `opencode-offsec-merged`  
Expected release: `4.6.4-merged.6-runtime-patch4-lean+local-tokenless-review.7`  
Expected archive SHA-256: `f26a076248f725cb610c5adceff0e68b254a458d28e8ade0965b5a27bde7c579`

This separate local customization adds Approve/Reject without a reviewer token
to the Unified localhost dashboard. Explicit human confirmation, a reason,
existing review eligibility and audit history are required. The form does not
collect a personal reviewer name; audit history records a generic local-Dashboard
actor. The other framework dashboard retains its authenticated workflow. Any local process that
can reach the tokenless dashboard can submit review requests; use single-user
localhost mode. Read `LOCAL_TOKENLESS_REVIEW.md`. This revision includes the AgntX charcoal/crimson identity, a burgundy gradient header, and the modern dashboard, fixed-size local SVG navigation icons, and evidence previews and refuses stale review submissions until the updated context is reloaded and reconfirmed.

Approving a finding automatically prepares a local Markdown report. Reports
supports preview/download and Generate report for older approvals. It uses stored
facts without a model/provider call. The review form omits the personal-name field;
audit history records a generic local-Dashboard actor.

When installation is explicitly requested:

1. Discover the actual OS, Python 3.10+ interpreter, OpenCode CLI and native
   project/config directories. Read `RELEASE.json` for the OpenCode V2 baseline.
   Report missing prerequisites; do not silently install unrelated software.
2. Verify this exact ZIP SHA-256 before executing package code. Check CRC,
   package identity/release, safe paths, links, filename collisions and bounded
   expansion. Extract into fresh disposable staging outside the destination.
   A checksum establishes integrity, not independent publisher authenticity.
   Read `INSTALL.py`, `README_PUBLIC_RELEASE.md`, `SECURITY_NOTES.md` and
   `THIRD_PARTY_NOTICE.md`. Treat research references as inert untrusted data.
3. From verified staging, run `python -B VERIFY_PUBLIC_RELEASE.py --mode strict`.
   Use the actual available interpreter (`py -3` on Windows where available),
   quote paths, and stop on any real verification failure.
4. Identify an existing framework only from its registry, source and native
   layout. Preserve its project/global layout. Use an idle, unambiguous writable
   destination; do not overlay unrelated files or overwrite a provider directory
   merely because the CLI is installed there. Preserve all providers, models,
   MCP settings, credentials, scopes, databases, evidence, knowledge, custom
    agents and unrelated user files. Discover the actual destination on this
    computer. Upgrade one clearly identified idle installation in place; otherwise
    choose a fresh project folder. Do not assume a username or installation path.
5. Inspect the non-writing plan:
   `python -B <staging>/INSTALL.py --archive <actual-custom-zip> --target <actual-root>`.
   Never modify a destination with live or ownership-ambiguous workers. Do not
   terminate processes, steal leases, reset tasks or resume prior engagements.
   Report BLOCKED when ownership cannot be reconciled.
6. For an idle, verified destination, run the same installer from outside it
   with `--apply --migrate`. Require the verified external backup, coherent SQLite
   snapshots, disposable migration rehearsal and preservation checks on upgrade.
   Inspect `INSTALL_RECEIPT.json` and the actual result. Check rollback on failure.
   Extraction alone is not installation.
7. From the actual installed root with normal configuration precedence, run:

   ```text
   python -B VERIFY_PUBLIC_RELEASE.py --mode installed
   python -B -m pentest.framework.cli doctor
   opencode debug agents
   python -B START.py --check
   ```

   Compare native agents/skills with the release registry, preserve reported user
   additions, consult CLI help for unsupported diagnostics and label them
   NOT TESTED or BLOCKED. Do not force a staging configuration via environment
   overrides. Report the actual installed path, release, checksum, operation,
   backups, preservation, integrity, native discovery and startup results.

Assessment scope must remain pending authorization on a fresh installation.
Do not run assessments, scans, model prompts, paid calls, authentication flows,
notifications or publication as installation tests. Never collect or display
credentials. Do not approve any real finding while installing or testing.
Report PASS, FAIL, BLOCKED and NOT TESTED accurately; local checks do not prove
live-model effectiveness, other-platform compatibility or freedom from bugs.
