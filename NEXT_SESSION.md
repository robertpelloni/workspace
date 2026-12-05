# NEXT SESSION — start here

Written at the end of the Protocol #341 session (v5.390.0) because the
session ran out of context mid-task. Everything below is verified state, not
speculation. Nothing is at risk: all work is preserved on GitHub.

## Current state (verified)

| | |
|---|---|
| workspace `main` | `039d8fa53` — pushed, `v5.390.0` |
| GitLab `robertpelloni/HyperNexus` | quota FIXED, 1 branch, pushable |
| GitHub `HyperNexusLLC/HyperNexus` | 12 branches, everything preserved |
| LFS | eliminated -> `registry-seed` addon pack |
| History | unified zero-loss (`unify/zero-loss-20261202`) |
| Durable record | `HANDOFF.md` (2,770 lines) + `SUBMODULES.md` (141 paths) |

## TASK 1 — the merge that was left unfinished

`HyperNexus2old` is diverged from its origin and needs reconciling:

    cd ~/workspace/HyperNexus2old
    git fetch origin
    git rev-list --count origin/main..HEAD   # 3213 mine
    git rev-list --count HEAD..origin/main   # 635 theirs

Do `git merge origin/main` — NOT a rebase, NOT a force-push.

**Zero-loss discipline** (this is what worked for the history unification
earlier in this session — reuse it verbatim):

1. Work in a detached worktree first so `main` is never at risk:
   `git worktree add --detach /tmp/hn-merge $(git rev-parse main)`
2. For every conflict, ARCHIVE the losing side to a backups dir before
   clearing it. Never `git checkout --theirs/--ours` without saving both.
3. Docs (CHANGELOG/HANDOFF/MEMORY/README/ROADMAP/TODO/VISION) -> UNION both
   sides, don't pick one.
4. If LFS smudge blocks the merge: `GIT_LFS_SKIP_SMUDGE=1`. We are dropping
   LFS anyway; pointers can stay pointers.
5. Windows tar gotchas that cost real time earlier:
   - `tar --force-local` or it tries to connect to a host named "C"
   - do NOT pass `-C <dest>` via execFile, use `cwd:` instead
   - GitHub's release CDN caches asset URLs hard; re-uploading under the same
     name does NOT bust it

**Already preserved, so the merge is not urgent:**
`github.com/HyperNexusLLC/HyperNexus` branch `backup/registry-seed-20261203`
@ `491f848f7` holds the same work.

## TASK 2 — needs a decision from the owner (do NOT just do these)

1. **Delete `github.com/robertpelloni/HyperNexus`?**
   Verified 100% redundant: 1 commit, 0 unique vs HyperNexusLLC, and an
   ancestor of it. Safe to delete. It is over ITS LFS budget too.
   Destructive -> owner must say yes.

2. **Advance the 19 `unreachable pin` rows in SUBMODULES.md?**
   Triaged: NONE pass the safety bar (need `unpushed=0` AND HEAD an ancestor
   of origin/main). 18 are vendored third-party refs (MilkDrop3/
   bg/bobsgameonlinejava/references/*) of repos we do not own.
   Recommendation: leave them.

3. **Find the "chore: auto checkpoint before sync" generator.**
   ~183 junk commits across vendored `libs/*` mirrors. Author/committer is
   `Robert Pelloni <pelloni.robert@gmail.com>` (an automation tool using the
   user's git identity). Already ruled OUT: git hooks, scheduled tasks
   (`fwber-backup-pull` -> backup-pull.ps1 makes no commits), project
   scripts, and 9 AI-tool config dirs. It is external.
   To catch it live:
       git log --grep="checkpoint before sync" --format='%ci %an' | head
       ps aux | grep -iE "git|sync"
   The commit timestamps will identify the tool immediately.

## TASK 3 — the biggest quality-of-life win available

`git status` in ~/workspace takes **61 seconds**. Cause: 1,400+ untracked
project dirs plus 68 submodules, all in one working tree. This is the same
root cause that produced the LFS blowout and the noise commits: runtime state
and vendored mirrors living where git can see them.

Consolidating those (gitignore what is genuinely separate, move vendored
mirrors out of the tracked tree) would speed up every command and likely stop
the noise commits at their source. It is also the single biggest lever on
this workspace.

## Watch out for

- **Runaway greps.** A `grep -rniE` over these trees will time out AND KEEP
  RUNNING, saturating the box. That happened this session and was the actual
  cause of the timeouts. Always `timeout` recursive greps, and check
  `ps aux | grep grep` if the box feels slow.
- **`git status` is slow** — budget for it, or scope it to a submodule.
- **Never force-push or rewrite history here.** The two-root history disaster
  was caused by exactly that, and it took this whole session to repair
  without losing anything.

---

## Session 2026-12-05: Generated-Artifact Purge + LFS Root Cause

### Root causes (both fixed)
1. **`gitignore` does NOT untrack indexed files** — every tracked-artifact problem
   came from this. A rule was written and assumed sufficient. Fixes required
   `git rm --cached`, never just a rule.
2. **LFS rules were never removed** — 38 rules incl. `*.db`/`*.exe` wildcards were
   still live in 5 repos AFTER the .db files were "fixed". Any new .db would have
   returned to LFS. Verified disarmed: `git check-attr filter new.db` → `unspecified`.

### Purge: 89,866 files removed from git
node_modules 32,908 · .hypernexus 24,567 · target/ 23,715 · build/ 8,219 ·
.pyc 442 · dist/ 298 · logs 15 · .pi-lens/cache 86

### FALSE POSITIVES (sample before deleting!)
- llvm-project `rand.dist.*` = C++ test sources, NOT dist output
- picard `test/data/*.log` = TEST FIXTURES
- npp `change.log` = RELEASE CHANGELOG
- neverball `dist/ico/` = GAME ASSETS

### Noise generator: IDENTIFIED
"auto checkpoint before sync" = 3 bot identities: `opencode <opencode@bot.com>`,
`TormentNexus Bot <bot@tormentnexus.dev>`, jules-autopilot runs.
Live: `opencode.exe serve --service` PID 7712. It holds index locks on
bg / bobsgameonlinejava / bobsgameonlinejava_fix continuously — do not fight it.
3 autopilot dirs: opencode-autopilot, jules-autopilot, antigravity-autopilot.
The string is built at runtime; grep cannot find it in source.

### Measurement trap (bit 3x)
`du | xargs` TRUNCATES AND LIES (1.8 MB reported vs 166.4 MB real).
Use: `xargs -d '\n' stat -c '%s' < list | awk '{s+=$1} END {print s}'`

### OPEN — needs Robert's decision
1. 5 duplicate `*_fix` repos (bobfilez, bg, bobsgameonlinejava, bobsaver, +1) —
   same remotes as originals, all work verified pushed. Safe to delete.
2. GitLab quota reclaim — LFS objects server-side, or GitHub canonical.
3. hyperharness.exe — 27 MB tracked binary rewritten every build (Protocol
   #306/#307). Migrate to Release assets like registry-seed.

### In flight (autopilot-locked)
10 JVM crash dumps + 3 trivial commits in bg / bobsgameonlinejava(+_fix).
