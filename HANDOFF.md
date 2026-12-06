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
