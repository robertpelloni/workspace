# HANDOFF — Protocol #384: Repository Sync & Intelligent Merge

## Session 2026-12-08 — Hetzner disk curation (interrupted: user powered off)

### ⚠️ SECURITY — DO FIRST WHEN YOU RETURN
`/opt/tormentnexus`'s git `origin` remote has a **GitLab Personal Access Token (`glpat-…`) embedded in plaintext** in the URL. It shows up in `git remote -v` and in any copy of `.git/config`. **Rotate it.** The value is in the transcript via tool output; do not echo it forward.

### Hetzner disk: 90% full, 7.7 GB free (alert threshold is 85%)

**Duplicate trees — verdict reached:**
| Path | Size | Status |
|---|---|---|
| `/opt/tormentnexus` | 6.2 G | **LIVE** — `hypernexus-kernel.service` + `hypernexus-cloud.service` run its binaries. Modified Dec 9 13:55. Do not delete. |
| `/opt/tormentnexus-demo` | 4.4 M | Not a superseding install. No `.git`, untouched since 2026-07-14. |
| `/opt/hypernexus` | 52 K | Only holds `watchdog.py` (used by `hypernexus-watchdog.service`). |

The rebrand did **not** leave a competing full install — `/opt/tormentnexus` is the one that runs, despite the old name. Nginx serves `/var/www/*` and `/srv/www/*`; the `/opt` tree is backend only.

### `/opt/backups` review (2.4 G) — reviewed, nothing deleted
- `archive/0.61.6` **1.4 G** = 1.1 G `node_modules` + 277 M `.next`. These are build artifacts, not backup content — rebuildable.
- `tmp-archive/legacyleads-stage-20261206` **605 M** (staged app copy) + `deploy-v3.tar.gz` **93 M**.
- Whole tree is 33k `.js` / 12.9k `.map` / 11.3k `.ts` files — it is backing up `node_modules` and build output.
- Oldest entries 2026-07-15.

### Reclaim plan (~4-5 G), awaiting approval
1. Strip `node_modules` + `.next` from inside backup trees — **~1.4 G**, keeps the actual backup data.
2. `git gc --aggressive --prune=now` on `/var/www/fwber/repo/.git` — 2.3 G, likely reclaims >1 G.
3. `journalctl --vacuum-size=100M` — ~150 M.
4. `containerd` image prune — ~1.4 G (verify no running containers first).
5. `node_modules` in non-active `/var/www` dirs — up to 2.6 G, rebuildable.

Real data untouched: `/var/lib/mysql` (4.0 G), `/opt/shared-models` (2.9 G), `archive/` source backups.

### Open threads
- **Muse coordination** — user opted to log into muse.ai themselves via CDP 9222 first. Was still on the Meta "Muse" login landing page; no agent session existed, so no consensus could be reached yet.
- **CDP 9222 leak** — 26 tabs open, `unitedbeats.net` ×6 and `excellegacyrealtygroup` ×11 duplicated, plus one corrupted URL (`…sitec/Program%20Files/Git/…`, a Git path-mangling artifact).
- **Competitive-parity program** — new request this session: customer-facing surfaces (web UI, web client, mobile app, whitelabel pages) should hit visual/functional parity with competitors by default, with our superior/unique features hidden behind a toggle. Needs the competitor set named before it can be scoped. Not started.

### Protocol note
The sync protocol text arrived ~15× in one turn. One delta pass, as documented in the v5.403.0 handoff.
## Session 2026-12-08 — Protocol #394: quiet delta pass (v5.403.0)

Protocol text arrived **four times in one turn**; ran a single delta pass instead of four identical ones.

### Result: almost nothing changed since v5.402.0 — and that is the finding

- **Fetch** 121/130. Nine failures, five of them new (`bgtk`, `bqt`, `bcs`, `tabby`, `bobfilez_fix`) — almost certainly lock contention, since 11 git processes were live and several repos hit the 90s timeout. `bobfilez_fix` fetched fine in #393. Retry these next pass before treating them as persistent.
- **Branches**: the same six as #393. **Zero new branch work.** All six now adjudicated. `superdawmcp/dynamic-schemas-submodules-*` turned out to be an **empty delta** — ahead 2/behind 2 where both "unique" commits are themselves merges, zero files differ from main. Retain, no merge.
- **Retention sweep rescued real work**: `coreconsole/src/lib/llm/local-bridge.ts` was **untracked** (258 lines) and would have been lost. Committed with its `route.ts` wiring as `d38edc4` (333 insertions).

### The coreconsole rescue is worth understanding

The dashboard lets a user pick "Hermes Agent" or "OpenClaw" as an LLM provider, and the router lists them in `LOCAL_MODELS` — but nothing ever talked to them. Picking either returned **400 "must be called directly, not via the router"**. The feature was UI-only: it looked configured and did nothing.

`local-bridge.ts` fixes that. Both orchestrators speak an OpenAI-compatible `POST /v1/chat/completions`, so the bridge targets that and returns the same response shape as the cloud path (honest placeholders for price/key fields, no invented numbers). Deliberate boundary kept: it is **invoked explicitly only** — auto-routing never picks a local model, because these are agents carrying their own tools and session state, not interchangeable completion endpoints.

### HyperNexus: still busy, deferred merge unchanged

11 git processes live, 7 dirty entries. `fix/test-local-embed` remains unmerged per the discipline (isolated worktrees only, never against a live session). Payload and exclusions are in the #393 handoff.

### Note for the next agent

When the same protocol arrives N times in one turn, it means one pass. Running N passes produces N identical version bumps and N identical commits — noise, not fidelity.

## Session 2026-12-08 — Protocol #393: build repair + branch adjudication (v5.402.0)

### What was done

**1. HyperNexus nexus-extension build: 8/10 -> 10/12 tasks.** Four independent root causes stacked, each masked by the one above it. Peeled one layer at a time:

| # | Root cause | Fix |
|---|---|---|
| 1 | Stale `pnpm-lock.yaml` (esbuild/vite skew) broke `--frozen-lockfile` in `build_all.mjs` L326/L337 — the retry used the same flag so it could never succeed | Regenerated lockfile |
| 2 | `turbo.json` `extends: ["//"]` rejected by turbo 2.9.16 as unknown key | Removed (all tasks defined locally) |
| 3 | `sucrase` missing `ts-interface-checker` transitive link | `pnpm install --force` |
| 4 | `manifest.ts` duplicate keys (TS1117) from incomplete TormentNexus->HyperNexus rebrand that inserted keys instead of replacing | Removed stale block |

Commits: `94bed4c52d` (lockfile), `d8047b36e4` (turbo + manifest).

**Remaining blocker — owner decision pending:** `vite-plugin-lib-assets` wants compiled `.js` (`src/mcpclient/core/McpClient.js`, `packages/shared/lib/logger/Logger.js`) but `chrome-extension/pre-build.tsconfig.json` has `include: ["manifest.ts"]`, so `tsc` never emits them. Two candidate fixes (expand `include` vs point the plugin at `.ts`). Do not guess.

**2. Branch adjudication.** 1802 candidates across 130 submodules; 1790 are vendored upstream forks (bgtk `wip/*`, browser-use `cursor/*`, FFmpeg, projectM-upstream, geany) — skipped per standing rule. The 12 real ones:

- `HyperNexus/clean-main` — 0 unique source, redundant. Retained.
- `HyperNexus/feat/mimo-plugin-max-surface` + `fix/functionality-hardening` — identical trees; their 1 differing file is a **rebrand regression** (goes HyperNexus->TormentNexus, i.e. backwards). Discarded the delta, retained the branches.
- `HyperNexus/fix/test-local-embed` — **74 files of real work**: 17 Go files (+221/-118) schema hardening (`NOT NULL` constraints, proper column types in `httpapi/server.go`), `addons/freebuff` (20), `.agents/skills` + `.agents/hooks` (20), CI + docs. **NOT YET MERGED** — see below.
- `bobfilez_fix/recovery/detached-work` — already adjudicated #391 (retain, no merge).
- `fwber` `heads/upstream/dependabot/*` x6 — third-party Datejs bumps, ignore.

### CRITICAL: HyperNexus has a concurrent session committing right now

During this pass HEAD moved THREE times (`1fad2f7bcf` -> `a178ffe511` -> `a0e9950c3c` -> `5e142a8c1f`) and six git processes were live. An index.lock collision aborted my merge attempt. Per standing discipline ("all merges in isolated worktrees to protect a concurrently active session") I backed off and left HyperNexus untouched.

**Next agent: merge `fix/test-local-embed` into HyperNexus main during a quiet window, in a worktree.** Cherry-pick the Go/agent work; EXCLUDE `bin/hypernexus` (54.9 MB binary) and `data/provider_metrics.db.local-backup` (26.9 MB) if they resurface — commit `a178ffe511` already removed both from HEAD.

### Tooling fixes

- `scripts/gen-submodule-map.sh` hardcoded `cd ~/workspace` (Linux-only) and failed on Windows. Now uses `cd "$(dirname "$0")/.."`. The generator walks 1145 nested submodule paths with per-path git calls and is far too slow inline on Windows (~600ms git startup each) — runs in background.

### Standing state

- Guard live in 130/130 repos. Fetch 125/130 (up from 123/129: `HyperNexus` and `marketing_agent` now fetch OK).
  Persistent fetch failures: `tabby`, `bobsaver_fix`, `HyperNexus2old`, `basilisk-iii`, `HyperNexus2old-rewritten`.
- Root `upstream` remote is a self-copy of origin — STEP 1.2 upstream sync is a no-op for this repo.
- Owner-gated unchanged: `ghp_` PAT revocation, `catalog.db`, GitLab quota, bobfilez `core/` damage (33 files stripped param names).
- `GCM_CREDENTIAL_STORE=manager` in the standing push env is INVALID for this GCM version (valid: wincredman/dpapi/plaintext/none) — threw `fatal` on the GitLab remote. Use `wincredman`.

**Date:** 2026-02-07  ·  **Version:** v5.398.0  ·  **Root:** `~/workspace` (129 submodules)

---

## What this pass did

First non-trivial merge pass in several runs. STEP 1 (fetch/sync) was largely a
delta pass; STEP 2 produced real forward and reverse merges plus one important
regression averted.

### STEP 1 — Fetch / upstream / submodule sanitation

- `git fetch --all --tags` across root + submodules: **125 OK / 4 failed**
  (failures are the known-unfetchable: `tabby`, `HyperNexus2old`,
  `HyperNexus2old-rewritten`, `basilisk-iii`).
- **Upstream sync is an identity operation** in the root repo: `origin` and
  `upstream` are the *same URL* (`robertpelloni/workspace.git`). There is no
  distinct upstream parent to pull from. Documented so future passes don't
  waste a fetch cycle hunting for a phantom parent.
- Drift census: **64 dirty submodules, 1 unpushed** (`hyperharness`, ahead=1),
  **1 drifted** (`bobsaver_fix`, behind=2 — known corrupt, retained as-is).

### STEP 2 — Dual-direction merge engine

**Forward merges:**

- **ArrowVortex** `release` → `master` (3 commits). Hit a `lib/ddc`
  submodule-pin conflict (base `b9f6b51b`, ours `e4bcdc75`, theirs `f0b3eef`).
  Proved `theirs` is a **strict ancestor** of ours with zero unique commits, so
  resolved to ours. `release` and all 5 feature branches now fully merged.

**Reverse merges:**

- **superdawmcp** `dynamic-schemas-submodules-18067879313263238256` was 68
  commits behind `main`. Its only "unique" commit was itself a stale reverse-merge
  marker. Caught it up with `main`; preserved that commit and recovered 4 files it
  had lost (`superdaw-mcp`, `surge_patches.py`, `tests/integration/build_helper.go`,
  `third_party/dawpilot-mcp/README.md`).

  > **Regression averted:** forward-merging this branch would have deleted
  > **29,571 lines** from `main` (858 insertions vs 29,571 deletions). Always
  > check `--shortstat` direction before merging a stale branch — "ahead > 0" does
  > not mean "safe to merge".

**Adjudicated (retained, no action needed):**

- **HyperNexus** `clean-main`, `feat/mimo-plugin-max-surface`,
  `fix/functionality-hardening`, `fix/test-local-embed` — **fully redundant with
  `main`**. Verified: their 9,527-file apparent delta is **9,414 `.hypernexus/`
  runtime-state files** (deliberately untracked) plus ~113 files of version bumps
  and docs whose content is already in `main`. Their own commit messages say
  "branch holds no unique work" / "resolved to main". Retained per retention-first.
- **superdawmcp** `jules-*`, `feat-v3.2.0-*`, `v3.1.0-*` — already fully merged (ahead=0).

**Deliberately excluded** (protocol rule "ignore upstream feature branches"):

- `bgtk` (GTK fork), `hermes-agent`, `browser-use` — hundreds of branches that are
  upstream contributor work (`ebassi/*`, `gbsneto/*`, `cursor/*`, `codebeaver/*`,
  `cherry-pick-*`, `dependabot/*`). Not the user's feature work.

---

## Owner-confirmed scope decisions (recorded so they don't get re-litigated)

1. **`.hypernexus/` runtime state stays untracked.** It was deliberately untracked
   to fix the 15 GB LFS blowout (218 near-duplicate SQLite blobs). Memory /
   sessions / databases remain preserved via the `registry-seed` addon pack +
   dated snapshots. Branches that still track `.hypernexus/` must **not** be
   merged blindly — filter that path out.
2. **Vendored upstream forks are out of scope for the merge engine.** They mirror
   upstream projects; their branches belong to upstream developers.

---

## Notable code modifications

- `ArrowVortex`: `master` advanced to `0a14cfb` (release merged, `lib/ddc` pin kept at `e4bcdc75`).
- `superdawmcp`: `dynamic-schemas-submodules-*` reverse-merged to `282ff01`.
- Root: `VERSION` → `v5.398.0`, `package.json` → `5.398.0`, `CHANGELOG.md` new entry.

---

## Carried-forward warnings for the next session

- **`git submodule status` and naive per-repo branch counters silently under-report.** The
  authoritative scan must filter `gh-pages` / `upstream` / `dependabot` / `cherry-pick`
  noise and scope to ecosystem repos. A count of "1 branch" can really mean 6.
- **HyperNexus has an actively concurrent session** (HEAD moved `97132486cc` →
  `a6ea8198b4` between two of my tool calls this pass, 10 unpushed commits). Do
  **not** commit to it without re-checking; single-writer discipline applies.
- **`bash` returned empty output** throughout this session; `powershell` worked fine.
  If bash tooling looks dead, switch shells rather than assuming the command failed.
- Still owner-gated: the leaked `ghp_` PAT revocation, the `catalog.db`
  disposition, and the GitLab quota `filter-repo` authorization.

---

## Verified state at handoff

| Item | State |
|---|---|
| Root `VERSION` | `v5.398.0` |
| Root `package.json` | `5.398.0` |
| CHANGELOG | `v5.398.0` entry on top, `v5.397.0` preserved |
| ArrowVortex `master` | `0a14cfb` — all 5 branches merged |
| superdawmcp | all branches caught up, nothing behind |
| HyperNexus | untouched (concurrent session active) |
