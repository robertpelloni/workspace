# HANDOFF — Protocol #384: Repository Sync & Intelligent Merge

## Session 2026-12-10 — Protocol #406 (v5.415.0) — Repo sync + intelligent merge

Executive Protocol run complete. Short version for the next model:

### What happened
- **Fetch:** 143/148 submodules. 5 dead/corrupt (tabby, bg_fix, bobsaver_fix, HyperNexus2old, HyperNexus2old-rewritten) — do not retry blindly.
- **Upstream:** root `upstream` == `origin`, not a fork. Nothing to pull from a parent.
- **Branch reconciliation: NOTHING TO MERGE.** This is the important finding. Every feature branch that looked unique was either already in main, 0-ahead stale, or an older intermediate that main has since surpassed. Details in CHANGELOG v5.415.0 table.
- **Retention honored:** `multimousergy` jules branch, `litellm_internal_staging`, and all stale fwber/dao branches **kept on disk** — not deleted, not force-merged.
- **Upstream fork noise ignored:** litellm's hundreds of `cursor/*`, `claude/*`, `auto/*` branches are the parent project's, per protocol rule "Upstream Feature Branches: ignore entirely".

### Build
9/9 binaries present and green. Dashboard compiled 125/125 pages (locked-dir merge-back was in flight at timeout earlier this session — known flake, not a type error).

### Watch out for
- Sibling lanes are live and racing (`aicrm` advanced to `8ad6442` mid-run). Always `git status` before touching a subproject.
- PowerShell `Get-Content`/`Set-Content` mangles UTF-8 em-dashes. **Use Python `read_text`/`write_text(encoding="utf-8")` for all doc edits.**
- Live DB has no `_prisma_migrations`. Never `prisma migrate deploy`.


## Session 2026-12-10 — Protocol #405 (v5.414.0) — FOOM WIP plan EXECUTED

The "next pass" item from #404 is done. `aicrm`'s retained FOOM WIP is now
fully integrated via targeted cherry-picks; the FOOM branch was **not** merged
wholesale (base divergence would have regressed aicrm).

### What landed (aicrm, pushed `93e534b..8d59809`, now v0.67.168)
- **Optical theme** — `95412d2` (previous pass). Additive `components/optical/*`.
  Wiring decision (where the theme is exposed) still open.
- **CyberBackgroundChecks enrichment** — `48cb81d`. Deep links + paste-back
  findings + batch cron. Wired into Settings → Integrations ("People & Background
  Checks") and a new "Background Check" lead-detail tab. The site has no public
  API (Cloudflare managed challenge) so the client reports `blocked`/`unavailable`
  instead of fabricating records. `CYBERBG_API_KEY`/`_ENDPOINT` reserved.
- **Foreclosure importer** — `4a6f955`. `CRM_ROOT`/`DATABASE_PATH` env overrides.

### Adjudications (do NOT re-litigate)
- **REFUSED** FOOM's `now_ms()` → ISO datetime change. Current rows are integer
  ms; mixing formats breaks `ORDER BY createdAt` and every date query in the
  lead pipeline. No evidence the change is wanted.
- **REFUSED** importing FOOM's real agent Gmail addresses. The `.local`
  placeholders are deliberate.

### Adaptations (the "cherry-pick, don't merge" cost)
- `requireWorkspaceAccess(session)` on every new action — FOOM trusted the
  client-supplied `workspaceId`; this repo resolves membership server-side.
- `fmtDateTime()` instead of bare `toLocaleString()` — the hydration-determinism
  ratchet (`tests/hydration-determinism.test.mts`) rejects new bare calls.
- Prisma model `CyberBackgroundChecksIntegration` shipped as targeted DDL after
  a timestamped `dev.db` backup (DEPLOY.md migrations-vs-live-DB landmine —
  never `prisma migrate deploy` against live).

### Verification
`tsc --noEmit` 0 errors; eslint clean on touched files; `npm test` 332 pass /
0 fail / 2 skipped (live-server suites). Version gate: aicrm `VERSION.md` ==
`package.json` = 0.67.168.

### Still open (owner) — unchanged from #404
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Twelfth pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.
5. CDP tab list mangled URLs — site-router bug.

### Carried-forward warnings
- **Sibling lanes live.** A concurrent lane committed aicrm `93e534b`
  (v0.67.167 consensus docs) mid-pass and has uncommitted `media-pipeline`
  work in that tree; root also carries other lanes' ComfyUI/lora/sd-scripts
  work. Check `git status` before touching either tree.
- **CHANGELOG mojibake is pre-existing.** Older aicrm CHANGELOG entries contain
  double-encoded UTF-8 (`Ã¢â‚¬â€`) from an earlier PowerShell rewrite. New entries
  are clean. Do not "fix" the old ones without a dedicated pass — it produces a
  1400-line encoding diff.
- **Optical theme is landed but not wired.** Someone still has to decide where
  the theme is exposed before it reaches users.


## Session 2026-12-09 — Protocol #404 (v5.413.0)

Merged `aicrm/deploy-v0.67.165` (v0.67.165, task snooze = P2 parity gap already on
main). Four rescues; the standout is `fwber`'s CDP audit report at +2,919 lines of
parity testing output.

### Next pass: the FOOM WIP
`aicrm` `6402cfd docs: ROADMAP — retained FOOM WIP (background-check, foreclosure,
optical) + cherry-pick plan` — there is retained FOOM work with an explicit
cherry-pick plan. **That is exactly the "feature branches not being merged in" case
this protocol is written for.** Review and execute that plan next pass.

### Still open (owner)
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Eleventh pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.
5. CDP tab list mangled URLs — site-router bug.

## Session 2026-12-09 — Protocol #403 (v5.412.0)

Three rescues (newz sidebar, aicrm deal stages, fwber middleware). The `dao`
delegate-comparison feature (Tally "Compare" parity) was already landed by a
concurrent lane as `bed8b3a` while I was inspecting it — I verified their work
(5/5 tests) instead of committing a duplicate.

### Gotcha: `dao` is jest, not vitest
`npx vitest run` on `dao` tests reports `describe is not defined` — jest supplies
globals and none of the test files import vitest. `"test": "jest
--testPathIgnorePatterns=frontend"`. Don't diagnose that as a broken test.

### Still open (owner)
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Tenth pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.
5. CDP tab list mangled URLs — site-router bug.

## Session 2026-12-09 — Protocol #402 (v5.411.0)

**First new branch in many passes:** `aicrm/deploy-v0.67.163` — release branch,
forward-merged for its version bump, branch kept. Its features were already on main.

Four rescues. Best of them: `bobble`'s causal federation —
`CausalRelation::{Equal, HappenedBefore, HappenedAfter, Concurrent}` driving
multipath reconciliation so a message arriving twice over different protocol paths
resolves deterministically rather than racing. Builds directly on the Ed25519
identity work from v5.409.0.

### Correction to an earlier HANDOFF entry
I flagged `opencode@bot.com` as a mystery bot identity to chase. It is **this
harness's own git author identity** — my release commits appear under it (1,822
commits total). The `chore: sync multimousergy` commits are a sibling agent sharing
the same identity. Nothing to chase; item closed.

### Still open (owner)
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Ninth pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.
5. CDP tab list mangled URLs — site-router bug (separate from the v5.408.0 script fix).

## Session 2026-12-09 — Protocol #401 (v5.410.0)

Zero new branch work. Four rescues: `newz` parity P2 layout/theme switcher, `dao`
notifications + test, `AngelAgent` MEMORY.md, `HyperNexus` MCP catalog view.

### The parity program is now visibly moving on three fronts
- `parity-layer/` v1.0.0 presentation layer (concurrent lane, `394e693ca`)
- `hyperharness/internal/uiparity` measurement layer (v5.407.0)
- `newz` P2 layout/theme switcher (this pass) — explicitly parity surface because
  Feedly/Inoreader/Reeder all treat view switching as a first-class toolbar control

The `newz` work is a good pattern to copy elsewhere: static catalog (id/label/why)
plus one hook owning persistence, leaf components, and **fail-closed defaults** so a
corrupt localStorage value degrades rather than blanking the UI.

### Still open
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Eighth pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed.
4. Parity competitor pairings — await sign-off.
5. CDP tab list mangled URLs — site-router bug.
6. Find what schedules `opencode@bot.com` commits.

## Session 2026-12-09 — Protocol #400 addendum (v5.409.0)

### Unblocked the shared build
`HyperNexus` `npm run build` was red for everyone, broken by concurrent lane's
`713486ef2e` (MCP tool-surface composition): `setTools(toArray(...))` where
`toArray` returns `unknown[]` by design. Fixed with a local `isToolInfo()` type
guard in `dashboard/mcp/always-on/view.tsx` (`7b9e9b2309`) rather than the bare
`as ToolInfo[]` cast the codebase uses elsewhere — a cast compiles but lets
malformed rows crash on `tool.name` at render. Confined to the one file so the
shared `shape-safe` helper is untouched while another lane works in it.

Full build green again: **10 OK, 0 failed**.

**Note for future passes:** a `FAIL dashboard build` in `build.bat` is not always
the transient lock flake — check whether `npm run build` in `HyperNexus` reports a
type error. The flake retries internally and logs two sequences; a real type error
logs one sequence and fails deterministically.

## Session 2026-12-09 — Protocol #400 (v5.409.0)

Zero new branch work. Retention sweep rescued `bobble`'s Ed25519 identity work
(10 files, +301): the card signature went from an unkeyed toy hash (forgeable by
anyone who saw a card) to a self-certifying RFC 8032 keypair whose fingerprint IS
the public key. Entropy fails closed, seed persisted in SQLCipher for a stable
fingerprint across restarts. Good work from another lane — worth reading
`omnicore-engine/src/identity.rs` for the reasoning.

### Bot identity sighting
Root commit `c66ab713a chore: sync multimousergy fee3b15+` is authored by
**`opencode@bot.com`**. That is one of the identities behind the "auto checkpoint"
noise we've been trying to attribute. Worth chasing: `opencode` is a real agent
harness, so something is running it on a schedule and committing.

### Pattern confirmed (4 passes now)
The branch reconciliation is fully converged. The value each pass is in the
**retention sweep** of uncommitted working state. Do not skip it when the branch
scan is empty.

### Owner queue
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Seventh pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.
5. CDP tab list shows mangled URLs — site-router bug, unrelated to the script fix in v5.408.0.
6. **NEW:** find what is scheduling `opencode@bot.com` commits.

## Session 2026-12-09 — Protocol #399 (v5.408.0)

Quiet pass: 130 submodules, zero new branch work, retention sweep clean. Spent the
budget on the bug I recorded in the previous pass rather than shipping an empty
version bump.

### Fixed
`aicrm/scripts/cdp-interact-audit.mjs` — `repoRoot = process.cwd()` →
`fileURLToPath(new URL('..', import.meta.url))`. The old form resolved to the MSYS
root under Git Bash, so the route manifest was `C:/Program Files/Git/dashboard` and
the audit walked a nonexistent tree. Now finds 63 real routes, 0 mangled.
`cdp-console-audit.mjs` was already correct; the two are now consistent.

**Rule worth keeping: scripts that walk the repo must anchor to
`import.meta.url`, never `process.cwd()`.** The failure is silent — you get a
results file that looks clean.

### Still open
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Sixth pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.
5. CDP tab list itself shows mangled URLs
   (`excellegacyrealtygroup.sitec/Program%20Files/Git/dashboard/settings`) — site-router bug, unrelated to the script fix.

## Session 2026-12-09 — Protocol #398 (v5.407.0)

Zero new branch work. Two real rescues: `hyperharness/internal/uiparity/` and
`aicrm`'s deal board drag-and-drop.

### The parity program now has its measurement layer
`hyperharness/internal/uiparity` transcribes the competitor element catalog into
auditable data. `DefaultCatalog()` = the parity floor per surface;
`SeedStandardSurface()` = what we've implemented, each entry naming the competitor
element it mirrors. This is the right shape for the "parity by default, flip a
switch for better" ask: coverage becomes a number you can watch climb rather than
a claim. Test passes.

**Next for that thread:** populate `SeedStandardSurface` from the surfaces we
already have, then wire `AuditParity`/`Coverage` into the CDP audit run so parity
regressions show up in the same pass as console errors.

### Repeated pattern worth naming
Three passes running, the real work has been in the **retention sweep**, not the
branch reconciliation. Branch work is fully reconciled; the leak risk is
uncommitted working state from concurrent lanes. Keep running the sweep even when
the branch scan comes back empty.

### Owner queue
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Fifth pass.
2. Hetzner disk reclaim (~4–5 G) — planned, awaiting approval.
3. Muse.ai — login needed before coordination.
4. Parity competitor pairings — await sign-off.

## Session 2026-12-09 — Protocol #397: quiet pass (v5.406.0)

Nothing to merge: 130 submodules scanned, zero new branch work. Retained `aicrm`
CDP audit results and `openclaw-config` docs.

**Useful discovery:** `aicrm/scripts/muse-cdp.js` is the Muse (Bobbi) + browser-tab
coordinator over Edge CDP `:9222` — `--list`, `--read`, `--inspect`, `--nav <url>`,
and a message-send mode. Consolidated from `muse-cdp-nav/read/read2/read3/resume/
send2/send3/wide` (archived in `scripts/archive/muse-cdp-variants/`). Env:
`MUSE_CDP_HOST`, `MUSE_CDP_PORT`. This is the right entry point for the
"coordinate with muse.ai over CDP" work — far better than hand-rolling websocket
calls like I did earlier in this session.

**Bug worth fixing:** `cdp-interact-audit.mjs` mangles routes to
`C:/Program Files/Git/dashboard` — `repoRoot` is resolving to the MSYS root, not
the repo. It is silently auditing the wrong path. Same mangling is visible in the
live CDP tab list.

### Standing queue for the owner
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Fourth pass flagged.
2. Hetzner disk reclaim (~4–5 G) planned, awaiting approval.
3. Muse.ai — needs a login before coordination is possible.
4. Parity program — `parity-layer/` competitor pairings await sign-off.

## Session 2026-12-09 — Protocol #396: quiet pass, 5-repo retention rescue (v5.405.0)

**Branch reconciliation: nothing to do.** All 130 submodules scanned; zero new
branch work. The 8 unmerged branches are the known set (4 HyperNexus, bobfilez_fix,
superdawmcp) plus my own `fix/test-local-embed-recovered` and
`reverse/fix-test-local-embed-catchup` from #395.

**Retention sweep was where the work was.** 17 repos had uncommitted source; five
were real and are now pushed: `fwber` (29 files, +2,652 — full Cypress e2e suite),
`AngelAgent` (pgvector backend + test, +172), `newz` (`ParitySidebar.tsx` — parity
program work!), `hyperharness` (`claude_code_parity.go`), `superdawmcp` (`ui.go`).

### Tooling gotcha worth remembering
A single-process sweep over all 130 submodules **silently returns nothing** — it
runs past the wall and the harness reports an empty result, not a timeout. I
initially read "No result provided" as "no work found", which would have been wrong
and would have skipped the entire rescue above. Chunks of ~45 modules with
`timeout 20` per git call are reliable.

**An empty result from a big sweep is not evidence that there is nothing there.**

### Still open
1. **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s git remote URL on Hetzner. Third pass flagged.
2. Hetzner disk reclaim (~4–5 G) planned, awaiting approval.
3. Muse.ai coordination — blocked on a login.
4. Parity program — `parity-layer/` docs await owner sign-off on the competitor pairings.

## Session 2026-12-08 — Protocol #395: reverse-merge rescue + a lost git object (v5.404.0)

### Headline
`HyperNexus/fix/test-local-embed` is **fully caught up** (was 144 commits behind main) and its work is **safe on GitHub** as `fix/test-local-embed-recovered` @ `03257ccb32`. Along the way I found a permanently lost git object, and I made a mistake I had to unwind.

### ⚠️ My mistake, and the lesson
I ran `git checkout` to a worktree branch; it **aborted** because of uncommitted changes, but my next two commands (`git rm --cached` + `git commit --amend`) ran anyway — against `main`. I rewrote the concurrent session's commit.

Caught it by checking `git rev-parse --abbrev-ref HEAD` and the reflog before going further. Undone with `git reset origin/main` (mixed, so the live session's 41 dirty files were untouched).

**Lesson: an `&&`-less sequence after a `checkout` runs regardless of whether the checkout succeeded.** Always assert the branch name before mutating. I now do this explicitly — the second attempt had `if [ "$(git rev-parse --abbrev-ref HEAD)" != "<expected>" ]; then exit 1; fi`.

Also worth knowing: `git reset origin/main` reset to a **stale fetch ref** first (`1e86f5ee99` instead of `58d67677d8`). `git fetch origin main` before trusting `origin/main`; `ls-remote` was right, the local ref was not.

### Reverse-merge: main into fix/test-local-embed
Branch had drifted 144 commits. 26 conflicts. **Resolved all to main** — main is the mature version in every case (CHANGELOG 3555 vs 2158 lines, TODO 448 vs 115, `addons/pi/hypernexus.ts` 4940 vs 4889). The branch's value is its UNIQUE files, which were never in conflict:
- `go/internal/httpapi/**` — schema hardening (`NOT NULL`, proper column types), +221/−118
- `go/internal/memorystore/vector_sqlite.go` + delete test
- `addons/freebuff/**` (20 files)
- `.agents/skills` + `.agents/hooks` (20 files)

Verified all four categories present AFTER resolution, and zero conflict markers remained.

### A permanently lost git object
The push failed:
```
fatal: missing blob object '02e0053a41bd236ff19da9e2d194c7b39ff5fae5'
```
It belongs to `.hypernexus/edge-cdp-profile/Snapshot*` — browser-profile cache, the runtime-state class deliberately untracked to fix the 15 GB LFS blowout. The branch still tracked **16,440 `.hypernexus/` files**, and the merge pulled them back in.

Stripping them from the tree was not enough: the blob is referenced by **8+ historical commits**, so `git push` still walks it. Recovery attempts — `git fetch` from gitlab, fetch from origin, and both other local clones (`AngelAgent/HyperNexus`, `HyperNexus2old`) — **all failed**. The object is gone from every remote and every clone.

History rewriting is off the table (it caused the two-root disaster). So I preserved the work as a **single-commit orphan branch** `fix/test-local-embed-recovered`, containing the full tree minus `.hypernexus/`. Full history stays local on `fix/test-local-embed` / `reverse/fix-test-local-embed-catchup`.

**`reverse/fix-test-local-embed-catchup` can never be pushed** — it carries the lost blob in its lineage. Keep it local.

### Also retained this pass
- `parity-layer/` (756 lines) — competitor shortlist + architecture/plan/requirements from another lane. Correctly gated on owner sign-off. Note its framing: parity is about *user expectation*, not rivalry.
- `RESET_WORKSPACE.ps1` + `.bat` rewrite — the old `.bat` blanket-taskkilled node/git/bash and had been killing the agent runtime, both QA scheduled tasks, in-flight pushes, and the HyperNexus kernel.
- `SUBMODULES.md` regenerated (1178 paths, was 1145) — the background generator finished.

### Still open
- **Rotate the leaked GitLab PAT** in `/opt/tormentnexus`'s remote URL on Hetzner. Still not done.
- Hetzner disk reclaim plan (~4–5 G) ready and waiting for approval.
- Muse.ai coordination blocked on a login (Meta's Muse product, sitting on its landing page).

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
