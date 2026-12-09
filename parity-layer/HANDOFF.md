# HANDOFF — Parity Layer (v1.0.0, 2026-12-09)

Resumption state for the next session. Non-obvious discoveries first.

## Read this before trusting any metric from this session

Four recon signals turned out to be wrong on first read. Each was caught only
because it was validated before acting. **Re-validate before reporting any count.**

1. "366 memory/session files contain credentials" — the regex matched *prose*
   about fail-closed auth design (`CRON_SECRET gate`, `AGENT_SECRET fail-closed`),
   not actual values. Verified clean: no private keys, no mnemonics, no seed
   phrases, no 87-char base58 keys. The one wallet-looking string in
   `bobtorrent/HANDOFF.md` is a **public** genesis address (publishable by design).
2. "`unitedbeats_site` has 2 unpushed commits" — `rev-list --left-right --count
   origin/main...HEAD` reads `<origin-only> <local-only>`. It was 2 *behind*,
   not ahead. Fixed by `git checkout main && git pull --ff-only`.
3. "`hermes-agent` has 34 unpushed commits" — `log --branches --not --remotes`
   counts every local branch including `heads/upstream/*` mirror branches of the
   parent fork. `main -> origin/main` was `unpushed=0`. Zero actual drift.
4. "90 of 103 dashboard routes have defects" — 89 were `Document:
   net::ERR_ABORTED`, my own crawler aborting in-flight document loads when
   navigating on. Fixed in `tools/cdp_audit.py`; true result is **103/103 clean**.

## Current state

- `parity-layer/` is a new workspace: architecture, requirements, competitor
  shortlist, dashboard consolidation analysis, ROADMAP, TODO, two tools.
- HyperNexus dashboard `:7779` — 103 routes, **0 defects on route load**.
  Interaction-level testing (controls, forms, MCP calls, WS/SSE) NOT done.
- `unitedbeats_site` fixed and in sync. `unitedbeats`, `hermes-agent` clean.
- Memory/session docs are already tracked and not gitignored anywhere (28 repos)
  — Directive §1.1 was a no-op. Nothing to migrate; no credentials to move to `.env`.

## Blockers requiring user input

1. **Muse.ai auth.** `https://muse.ai` is behind a login wall — no chat input, only
   "Log in / Continue". Directive §2 cannot post. Agent will not create accounts
   or set passwords.
2. **Competitor shortlist sign-off** (`COMPETITOR_SHORTLIST.md` §4) gates all
   parity work.
3. **Legal read** on trade dress / copyright before any parity UI ships publicly.

## Decisions already made by Robert

- Scope: all three products, **one shared layer**.
- Competitors: agent researches and proposes; Robert signs off before parity work.
- Variants: exactly two to ship (`parity` + `ours`); architecture supports N.
- **Full autopilot authorised, including pushes to main and production deploys.**
  Held regardless: no billing charges, no destructive wipes, nothing pushed that
  fails its own test suite.
- Credentials live in `.env`, never in memory or session files (rule adopted even
  though nothing needed migrating).

## Next actions

1. Extract nav/sidebar source to find orphaned routes among the 87 (§1.4 gap).
2. Build the consolidated `standard` shell over existing pages; wire the toggle.
3. Add interaction-level coverage to `tools/cdp_audit.py`; re-audit both modes.
4. Complete the 36-repo git sweep (previous run timed out at 300s) and inspect the
   5 detached-HEAD repos before touching them.
5. Drive the Muse.ai multi-model debate once authenticated — bring the 87-page
   consolidation data, it is exactly the "evaluate project state/direction" input.

## Tooling notes

- CDP: `python websockets` and node v24 are available. Edge is Edg/158.0.4370.61.
- **Always correlate CDP responses on JSON-RPC `id`.** A bare `ws.recv()` returns
  the next message, usually an enable-ack — that made the first Muse probe useless.
- `PUT /json/new?<url>` opens a tab; `POST` is rejected. Never close user tabs.
- Run heavy crawls at `ProcessPriorityClass.BelowNormal` (Directive §3B).
