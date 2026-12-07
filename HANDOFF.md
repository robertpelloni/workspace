# HANDOFF — Repository Sync (2026-12-07, v5.397.0) — no-op merge pass

## What this session did

Third consecutive delta pass. **Branch inventory byte-identical to the prior two
passes** — nothing left to merge; every candidate already has a documented ruling.
The pass advanced one safe pin and, more usefully, **verified the pin-safety rule
works by having it refuse a pin.**

## The one substantive finding

`aicrm` had **1 unpushed commit**. The rule from v5.396.0 ("advance a pin only
when `origin/main..HEAD` == 0") refused it. Had I pinned it naively, the recorded
pin would point at a commit in **no remote** — unrecoverable if the local clone is
lost. `coreconsole` was safe (0 unpushed) and was advanced.

**Rule stays: never advance a submodule pin past unpushed work.**

## State summary

- Root at `5ff6c6493` -> `v5.397.0`, pushed + verified via `ls-remote`.
- Fetch 125 OK / 4 FAIL (same corrupt set every pass: `HyperNexus2old`,
  `HyperNexus2old-rewritten`, `basilisk-iii`, `tabby`).
- Pin drift: 3 remaining, **all intentional** — `HyperNexus` (unpushed=11),
  `bobsaver_fix` (corrupt), `aicrm` (unpushed=1).
- 0 stale `aicrm` references in root batch scripts.

## Open items (unchanged across three passes — these need YOU)

1. **SECURITY — owner action:** live `ghp_` PAT in `catalog.db` git history on a
   **public** repo. Untracking does not un-leak it. **Revocation at GitHub is the
   only fix and only you can do it.** Outstanding since v5.394.0.
2. **`catalog.db` disposition** — "keep databases tracked" conflicts directly
   with the credential exposure. Needs a ruling.
3. `multimousergy/netmux` dead branch — confirm, then delete or leave documented.
4. `bobfilez_fix/recovery/detached-work` (730 ahead) — pending ruling.
5. GitLab quota on `robertpelloni/HyperNexus` — `git filter-repo` runbook awaits
   authorization (irreversible).

## Note on repeated protocol runs

This protocol has now been dispatched three times with an identical branch
inventory. If the intent is a full re-adjudication each time, that is happening —
but the outcome is stable. If something specific is expected to change, it would
help to know what.

# HANDOFF — Repository Sync (2026-12-07, v5.396.0) — delta verification pass

## What this session did

Delta pass on top of v5.395.0. **No new merge work existed** — the branch inventory
was byte-identical to the prior pass and every candidate already carried a ruling.
The substantive work was **submodule pin hygiene**: drove pin drift from 20 to 2,
fast-forwarded one stale checkout, and refreshed the structural map cheaply.

## Results

- Fetch sweep 125 OK / 4 FAIL (unchanged, same corrupt set).
- **Pin drift 20 -> 2.** Advanced 18 pins where checkout was provably safe
  (`unpushed=0` and `behind-origin=0`), and FF'd `bqt` (68 behind, clean tree,
  strict ancestor of origin/main) to `origin/main`.
- `SUBMODULES.md` refreshed via **targeted row update** (18 rows) rather than a
  full regeneration — see lesson 3.
- Re-confirmed all 8 prior merges intact and pushed; HyperNexus gates green
  read-only.

## Non-obvious lessons (new this pass)

1. **Detached HEAD in a submodule is NOT drift.** A `local vs origin/main` diff
   flagged 3 repos as "drifted", but their working dirs were simply checked out
   at the **recorded pin** — which is exactly what `git submodule update` does,
   and it detaches HEAD. The `main` branch was at `origin/main` in all three.
   **Compare `main` vs `origin/main`, not `HEAD` vs `origin/main`, when judging a
   submodule's merge state.** Measure before reporting a regression.

2. **`git rev-parse --short` (10 chars) vs `cut -c1-9` produces false drift.**
   My first drift check compared unequal-length SHAs and reported 8 repos as
   drifted when 5 were fine. Always compare full SHAs.

3. **A full structural-map regen is usually the wrong tool.** `gen-submodule-map.sh`
   takes ~36 min for 1132 rows. When only pins moved, a targeted updater that
   rewrites the changed rows takes seconds. Full regen is for structure changes
   (new/removed submodules); pin refresh is for pin movement. Under concurrent
   sessions a full regen is stale before it finishes.

4. **Pinning unpushed work is a trap.** `HyperNexus` had `unpushed=11`. Advancing
   its pin would have recorded commits that exist in no remote — a silent
   data-loss risk if the local repo is lost. Skipped deliberately. Rule: only
   advance a pin when `origin/main..HEAD` is empty.

## Open items (carried forward, unchanged)

1. **SECURITY — owner action required:** a live `ghp_` PAT remains in `catalog.db`
   git history on a **public** repo. Untracking does not un-leak it; **revocation
   at GitHub is the only real fix.** Outstanding since v5.394.0.
2. `catalog.db` disposition — left tracked per "keep databases tracked", which
   conflicts with the credential exposure. Needs owner ruling.
3. `multimousergy/netmux-initial-architecture` preserved but unmerged (deletes 10
   protected handoffs). Confirm ruling, then delete or leave documented.
4. `bobfilez_fix/recovery/detached-work` (730 ahead) preserved pending owner ruling.
5. GitLab quota on `robertpelloni/HyperNexus` blocks pushes; `git filter-repo`
   runbook awaits explicit authorization (irreversible).
6. Concurrent sessions are actively committing — pins will drift again by design.

# HANDOFF — Repository Sync & Intelligent Merge (2026-12-06, v5.395.0)

## What this session did

Ran the executive protocol as a **delta pass** on top of the prior `aicrm`→`coreconsole`
restructuring. STEP 1-3 complete. This pass found and fixed a protocol contradiction in
`.gitignore`, prevented a destructive branch merge, fixed a truncating map generator, and
guarded a 3.8 GB staging hazard. Merged work across 7 submodule repos and pushed.

## Step 1 — Upstream tracking & submodule sanitization

- Fetch sweep: **125 OK / 4 FAIL**. The 4 failures are the known-corrupt/preserved
  copies (`HyperNexus2old`, `HyperNexus2old-rewritten`, `basilisk-iii`, `tabby`).
- **No distinct upstream parent** — `origin` and `upstream` both point at
  `github.com/robertpelloni/workspace.git`.
- **Pin drift on the two new submodules resolved.** `aicrm` and `coreconsole` were
  pinned behind checkouts that sat at `origin/main`. Advanced both pins; `git
  submodule status` now reports no `+`/`-` drift.

## Step 2 — Dual-direction intelligent merge engine

- **Ignored upstream branches entirely** per protocol: `bgtk` (this is GTK itself,
  thousands of GNOME upstream branches), `browser-use`, `JWildfire`,
  `hermes-agent upstream/*`, `fwber`/`hyper` `dependabot/*`, all `gh-pages`.
- **`main` was a stale ancestor of `master` in 5 repos** (`master` is the remote
  default there). Fast-forwarded `main`→`master` with zero content loss:
  `bobeditpro`, `bobtorrent`, `agentirc`, `ksm-v2`, `JWildfire`.
- **`bcs` needed a real merge.** `master` and `origin/main` had diverged on two
  *different commits with byte-identical trees* (the same "freeze project" change
  made twice). FF'd `main`→`origin/main`, merged `master`; `main` now contains
  **both** parents, neither commit lost.
- Merged `vst_monster/jules-vst-monster-init` (untracks 2,938 `node_modules`
  files; verified 0 non-`node_modules` deletions) and FF'd
  `veilid_reddit_facebook/jules-scaffold` (0-file diff).
- **`multimousergy/netmux-initial-architecture` — NOT merged, deliberately.**
  See "Notable decisions" below.
- All 8 merged branches pushed and confirmed via `ls-remote`.

## Notable decisions & non-obvious lessons

1. **A destructive merge was caught before it happened.** `multimousergy`'s
   `netmux` branch looks like a 5-commit feature branch that is fast-forward
   ahead of `main`. Its actual delta is a `.gitignore` rule plus **10 deleted
   `.hypernexus/handoffs/*.json`** files. The headline commit "feat: merge netmux
   initial architecture" is a **merge commit with 0 files changed** — the
   architecture was already in `main`. Merging it would have deleted
   protocol-protected handoff records while adding no feature work. **Lesson:
   "N commits ahead" is not "N commits of progress" — diff the net content, and
   check whether the feature commit is an empty merge.**

2. **`.gitignore` was contradicting itself.** It carried the comment "memory,
   sessions, databases MUST stay tracked" and then ignored exactly those —
   `.hypernexus/` was blanket-ignored while holding `agent_memory/`, `audit/`,
   `handoffs/`, `imported_sessions/` (229 files). Narrowed to `.hypernexus/logs/`
   only (the 4.4 MB `a2a_traffic.jsonl` traffic log). Un-ignored
   `.hypernexus-session.json`, `.hypercode-session.json`, `hymnmania/metamcp.db`,
   `vibe-session.log`. **Lesson: an ignore rule with a policy comment above it is
   exactly where over-broad patterns hide.**

3. **`git submodule status --recursive` silently truncates.** It aborts the whole
   walk at the first uninitialized husk (missing `extern/IXWebSocket` mapping
   under `itgmania`/`bobmani`/`MilkDrop3`), which is why the structural map kept
   losing newly added submodules. Fixed `scripts/gen-submodule-map.sh` to
   enumerate top-level reliably and recurse per-module with `|| true`, plus a
   fast existence guard. **Map went 137 → 1136 rows.** (Run took ~36 min; the
   existence guard is what made it finish at all.)

4. **Never `git add .` in this workspace.** `.tmp-hypernexus-push/` holds
   **3.8 GB across 40,236 files** and `scratch/` holds 53 MB of `.bak` binaries.
   Now ignored. Staged 36 files deliberately, largest 356 KB. This repo has had
   two multi-GB accidental-staging incidents already.

5. **Concurrent session respected.** HyperNexus's tree was dirty with files
   modified minutes earlier (mid version-bump `1.0.102`→`1.0.103`). Left strictly
   alone per single-writer concurrency. Its gates verified green without touching
   it: `getHyperNexusStatusSummary` 10 / `getTormentNexusStatusSummary` 0 /
   `dashboard-home-view` 21 interface+type decls (not re-spliced to 38).

## Open items for the next session

1. **SECURITY — owner action required:** a live `ghp_` PAT is still in `catalog.db`
   git history and the repo is public. Untracking does not un-leak it;
   **revocation at GitHub is the only real fix.** Still outstanding from v5.394.0.
2. **`catalog.db` disposition:** left tracked per "keep databases tracked", which
   conflicts with the credential exposure above. Needs an owner ruling.
3. `multimousergy/netmux-initial-architecture` preserved but unmerged — confirm
   the ruling, then delete or leave as a documented dead branch.
4. `bobfilez_fix/recovery/detached-work` (730 ahead) still preserved pending the
   standing owner ruling.
5. GitLab quota on `robertpelloni/HyperNexus` still blocks pushes; the
   `git filter-repo` reclaim runbook awaits explicit authorization (irreversible).
6. `SUBMODULES.md` pins reflect generation time; concurrent sessions are actively
   committing in `coreconsole`/`aicrm`, so pins will drift again by design.

# HANDOFF — Protocol #382 Repository Sync & Intelligent Merge (2026-12-06, v5.394.0)

## What this session did

Ran the full executive protocol across the `~/workspace` monorepo (root repo +
127 submodules). All four steps completed. Every branch candidate was either
merged or explicitly documented as skipped with evidence.

## Step 1 — Upstream tracking & submodule sanitization

- **Fetch sweep** across root + all submodules (recursive, parallel, per-repo
  timeout): **506 OK / 39 FAIL / 7 TIMEOUT**.
  The failures are NOT network problems — they are pre-existing corruption in
  third-party nested submodules (JUCE, ultimatepp, defold, gdk-pixbuf) and
  archived `*_fix` copies: stale commit-graphs ("in the commit graph file but
  not in the object database"), missing nested submodule paths, one
  case-insensitive-filesystem collision (gdk-pixbuf).
- **No distinct upstream parent.** `upstream` and `origin` both point at
  `github.com/robertpelloni/workspace.git`. This IS the top-level repo, so
  Step 1.2 has nothing to sync from.
- **Submodules aligned to recorded pins: 119/127.**

### Fixes made during Step 1

1. **Orphaned gitlink (was hard-blocking `git submodule update`).**
   `HyperNexus2old-rewritten` was in the index as a gitlink pinned to
   `f8b964be` — a commit that exists in **no** local clone and **not** on its
   remote either ("not our ref"). It also had no `.gitmodules` entry at all, so
   `git submodule update` aborted with "No url found for submodule path".
   Registered it in `.gitmodules` (→ `github.com/HyperNexusLLC/HyperNexus.git`)
   and repointed the gitlink to its real HEAD `1a70efe7`. After this,
   `SUBMODULES.md` reconciles exactly: 127 gitlinks, 0 orphans, 0 dangling.

2. **Stale locks.** Four `index.lock` files blocked checkouts (MilkDrop3_fix,
   bg, bobsgameonlinejava, bobsgameonlinejava_fix). Verified all four were
   12–12 days old (11/24–12/04) with no live holder before clearing: the only
   live git processes were `git fsmonitor--daemon` (infrastructure) and a
   wedged `git commit` in a **different** workspace (`stonerock`), neither of
   which touched these. No processes were killed.

3. **`bobsaver_fix` is genuinely corrupt** — `git fsck` reports invalid reflog
   entries, a missing `.gitmodules` blob, and the pinned tree `07ce5a64` is
   unreadable; fetch cannot recover it. Left at its working HEAD and NOT churned.
   It is one of the `*_fix` duplicates already awaiting your decision.

### Deliberately NOT clobbered

7 submodules have local changes that a forced checkout would destroy. Per the
retention rule ("do not drop progress"), these were left alone. Audit before
any future checkout:

| Repo | What's there |
|------|--------------|
| `realestatecrm` | uncommitted `CHANGELOG.md` + 2 modified nested submodules |
| `llvm-project` | 2 **deleted tracked** fixtures (`fizzbuzz_wow64.dmp`, `DemangleTestCases.inc`) + untracked test inputs |
| `hyperporn` | `comfy-pipeline/` untracked + 2 modified vendor submodules |
| `warp` | 247 untracked tooling files (`.agents/`, `.cargo/`, `.claude/`, …) |
| `fwber`, `jdk`, `bqt` | runtime/tooling noise (`.pi-lens` locks, build `target/` dirs) |

## ⚠️ Security — action needed from you

`HyperNexus2old-rewritten/.git/config` contained a **hardcoded GitHub OAuth
token** inside a malformed remote section (a partial-clone promisor entry whose
*name* was the token-bearing URL). I removed the whole section; the legitimate
`origin`/`gh` remotes were always clean. I also scanned the entire tree for
leaked credential patterns — clean.

**The token value is not recorded anywhere in this file or any commit.**
Removing it from the config does **not** invalidate it — **please revoke/rotate
that token at the source.**

## Step 2 — Dual-direction intelligent merge

Surveyed every `robertpelloni`-owned repo (68 with 2–60 local branches). 37
branches had unique work across 11 repos. Three external mirrors were excluded
as third-party (`bgtk` 1502 branches, `browser-use` 527, `hermes-agent` 153).

### Merged (3)

- **superdawmcp** `dynamic-schemas-submodules-*` (Jules lineage) → `998d778`.
  Ported ONLY the additive work: `enhance_arrangement.py` (new, 144 lines) and
  `.gitignore` (+9, a strict superset — 35→44 lines, nothing lost).
  The branch is otherwise a **net downgrade** (−8862/+1036): it drops
  `pkg/ux/dashboard/ui.go`, most of `pkg/vst/scanner.go`, `polish_psytrance.py`,
  `surge_patches.py`, `psytrance_128.*`, `pkg/engine/collab.go`. Per
  retain-the-most-mature, main's fuller implementation was kept. Branch retained
  as an alternate reference.

- **projectm** — reconciled `main` up to `master`. `master` is the real trunk
  (`origin/HEAD -> origin/master`, 41 unique commits, including a deliberate
  *"untrack CMake build output (149 files)"*). `main` was stale and still
  tracked generated `CMakeFiles/4.2.3/CompilerId*` artifacts (~4.4k lines).
  `main` and `master` are now byte-identical in content.

- **bobfilez_fix** `recovery/detached-work` → `a00b59a9e`.
  Cherry-picked **39 new test files, +6,412 lines, 0 deletions** (test_archive,
  test_batch_rename, test_cloud_metadata_neural, test_distributed_sync,
  fuzz/*, …). Excluded `temp_btk_probe/` (**5.1M lines**) and `build-*/CMakeFiles`
  (~250k lines) of generated artifacts, `libs/` submodule pins, live `.db` files,
  and transient markers.
  **Important judgment call:** 276 *modified* files were **not** taken. The
  recovery branch is not uniformly more mature — `cli/fo_cli.cpp` is 3,901 lines
  on `main` vs 2,123 on the branch. A wholesale port would have silently dropped
  ~1,800 lines of established code. Those remain on the branch for per-file
  review. Branch fully preserved.

### Skipped (8) — each verified, not assumed

| Candidate | Why skipped |
|-----------|-------------|
| HyperNexus `gh-pages-hypernexus` / `gh-pages-tormentnexus` | deployment artifacts |
| onetool-mcp `gh-pages`, tabby `gh-pages` | deployment artifacts |
| HyperNexus2old `rescue/*readme` | its README calls the repo "an empty placeholder… contains no code" — factually wrong against a 34k-file tree. `main`'s 556-line README is the mature version |
| veilid `jules-scaffold-*` | **zero** content difference from main (1 no-op merge commit) |
| fwber dependabot (6), hyper dependabot (~20) | 2020–2022 and 5–8 months stale upstream dependency bumps |
| geany `0.18/0.19/0.20` | upstream release tags |

### Reverse merge

Every branch carrying unique work not yet in `main` was already handled above.
The remaining feature branches (`feat-*`, `jules-*`, `wip/*` scaffolding) are
`ahead=0`. I verified by **content diff**, not just commit count, that they are
fully contained in `main` (e.g. fwber's `feat/okcupid-matching-engine` differs
from main only by main's own newer content). Fast-forwarding them would just
create duplicate pointers, so per the protocol's own retention rule
("unless completely empty or fully redundant") they were left untouched.

## Step 3 — Scripts, version, docs

- **Version governance:** canonical `VERSION` bumped **v5.392.0 → v5.394.0**.
  `package.json` was out of sync at `5.52.0` — corrected to `5.394.0` (valid JSON).
  CHANGELOG.md, ROADMAP.md, TODO.md all carry the new entry.
- **Scripts:** `build.bat` submodule pathing verified against the current tree —
  all 4 referenced project dirs (`HyperNexus`, `AngelAgent`, `unitedcore`,
  `unitedbeats`) present. 10 `.bat` + 70 `.sh` at root.
- **SUBMODULES.md regenerated:** 127 gitlinks × {path, remote URL, pinned commit}.
  Reconciles exactly with `.gitmodules` (0 orphans, 0 dangling).

## Out of scope / untouched

- **GitLab quota** still blocks pushes to `robertpelloni/HyperNexus` — unchanged,
  needs server-side LFS cleanup. Nothing was pushed to it.
- The 5 duplicate `*_fix` repos + `HyperNexus2old*` copies (~10GB) still await
  your decision; this session only *analyzed* them (and recovered the 39 tests
  from one).
- Third-party nested submodule corruption (JUCE/ultimatepp/defold/gdk-pixbuf
  commit-graphs) — reported, not repaired. Would need per-repo re-cloning.

## For the next session

1. **Revoke the leaked GitHub token** (see Security above) — highest priority.
2. `bobsaver_fix` is corrupt and unrecoverable; decide with the other `*_fix` dupes.
3. 7 submodules hold uncommitted local changes (table above) — audit before any
   forced checkout. `llvm-project`'s 2 deleted tracked fixtures look accidental.
4. bobfilez_fix `recovery/detached-work` has 276 modified files awaiting
   per-file maturity review; the branch is preserved intact.
5. Pushes are still gated on the GitLab quota decision.

## Session summary — pi/lens lane, 2026-12-05/06 (executive protocol STEP 3.4 / Section 6)

**Arc:** dual-agent E2E audit of unitedbeats.net (closed, all P2s fixed + verified) -> tenant-zero self-service rehearsal (legs 1-3 PASS) -> customer-path steering consensus -> estate governance (merge engine, submodule pins, docs truth-syncs) -> kernel write-wedge forensics -> memory-backend consensus artifact rescue.

**Completed by this lane (all pushed):**
- qa-audit-2026-12-05/ (report v3 + findings + manifest) — B2/B4/B5/B6 = stale-build/401-gating phantoms; B3 verified fixed via failure injection; B1/B7/F-2 fixed by v0.43.x lanes and verified working on live by CDP probes this session.
- docs/tenant-zero/{REHEARSAL,ONBOARDING}.md — rehearsal legs 1-3 PASS (Summit Realty 7-layer seed: provision 201/362ms, export round-trips flow rules); gaps R-1..R-6 recorded.
- MEMORY.md: 8 sharp edges; TODO truth-syncs (multiple); DEPLOY.md: TenantZero-Soak ritual documented; IDEAS.md: post-audit idea banks (both repos).
- tools/cdp.mjs + tools/cdp-audit.cjs: Emulation.setFocusEmulationEnabled baked in (occluded-window throttling fix).
- docs/MEMORY-BACKEND-CONSENSUS-2026-12-06.md: verbatim consensus evidence extracted from the muse thread via CDP DOM read (cross-linked with v0.43.7's curated decision doc).
- Kernel wedge diagnosis + recovery tracking in this file (see entries above).
- unitedcore: submodule pins synced (AngelAgent -> 5d5dcc8), route-vs-UI cross-check (47 routes), IDEAS.md additions.

**Merge/conflict history:** the multi-lane shared tree bit twice — (1) untracked docs/tenant-zero was swept by another lane's housekeeping (rebuilt from session history; lesson: commit docs the moment they are written); (2) push raced a lane into a detached HEAD above the moved remote (rebase + ff main, left their in-flight deploy/soak-daily.sh edit untouched). Duplicate artifact capture (v0.43.7 + mine) resolved by cross-linking, not merging.

**Non-obvious lessons (see AngelAgent MEMORY.md for the full set):** phantom-P1 class from stale builds + missing gateway token; CDP occluded-window throttling (sync evals work, fetch hangs — fix: Emulation.setFocusEmulationEnabled; bringToFront insufficient); fetch(body: object) -> [object Object]; Windows Node 24 `node --test <dir>` phantom failures; frontend route wiring via template literals defeats literal greps; L2 kernel write+FTS healthy but vector search gated on the flaky embed pipeline (vector timeout != data loss).

**Open items (as of 2026-12-06 ~09:30 EST):**
- **RULING PENDING (Robert):** memory-backend verdict (c) 2-1 — swap embedder not DB, binding conditions (build off-production, cutover only after soak closes 2026-12-10, feature-flagged, disk-margin gate). Evidence: docs/MEMORY-BACKEND-CONSENSUS*.md. This lane's recommendation: accept C as conditioned.
- Vector search down (embed pipeline — HyperNexus convoy lane).
- Tenant-zero soak: day 5 firing = 2026-12-07 09:00; window ends 2026-12-10.
- Human legs: Kennedy send, $1 test pay (then: verify the exact webhook event shape), GitLab Prune+Housekeeping click (HyperNexus2old — infra chore).
- Pre-customer-#2: R-1 self-serve signup/request-access, R-3 tenant teardown route, R-4 agent-key capture UI.
