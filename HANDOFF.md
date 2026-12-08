# HANDOFF — Protocol #384: Repository Sync & Intelligent Merge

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
