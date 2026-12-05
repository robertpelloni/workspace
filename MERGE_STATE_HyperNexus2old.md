# Merge state: `HyperNexus2old` → `main` — **COMPLETE & PUBLISHED**

> The reconciliation merge is finished and committed in a detached worktree.
> **`main` is untouched** — pushing is the only remaining step and needs
> Robert's go-ahead since it moves the branch tip.

## Where the result lives

```
worktree:  /tmp/hn-merge        (git worktree, detached)
HEAD:      fd02a5483   merge: a4dd7755c (A2A docs + watchdog self-healing)
parent:    4667eec2b   merge: origin/main into 491f848f7 — 64 conflicts
parent:    a4dd7755c   (theirs)
base:      491f848f7   (= current main, ours, 3213 commits)

archives:  /tmp/hn-resolved-v1/     every pre-resolution file copy
scripts:   /tmp/taketheirs.py       CRLF-safe, handles path-suffixed markers
           /tmp/unionimports.py     import-block union, prefers @hypernexus/ui
```

## Published — PUSHED (verified)

```
cd /tmp/hn-merge
git push origin HEAD:main          # or a review branch first:
git push origin HEAD:merge/hypernexus2old-reconciliation
```

Pushed to GitHub as `merge/hypernexus2old-reconciliation` @ fd02a5483.
Remote SHA verified identical to local. PR: github.com/HyperNexusLLC/HyperNexus/
pull/new/merge/hypernexus2old-reconciliation

NOTE: pushed to the GitHub mirror, NOT GitLab. GitLab's main is blocked by 3
missing SQLite blobs referenced by history already in main (not introduced by
this merge) - tormentnexus.db-wal, data/assimilation_state.db, data/trends.db.
GitHub has all 218 LFS objects (18GB) and no such problem.

## Result: 65/65 conflicts resolved (64 + 1), zero feature loss

### Verified before every resolution

| Question | Source of truth |
|---|---|
| Module path | `go/go.mod` → `gitlab.com/HyperNexusLLC/HyperNexus` |
| Package name | `packages/ui/package.json` → `@hypernexus/ui` |
| Entrypoint | `go/cmd/nexus` exists; `go/cmd/hypernexus` does **not** |
| Skills location | `.agent/skills` (4 SKILL.md) vs `packages/core/src/skills` (**0**) |
| Type name | `scoredCandidate` is defined; `scoredRecord` is not |
| Watchdog shape | each side had its own `main()` — union would leave dead code |

### The catch that mattered most

`dashboard-home-view.tsx` and `mcp/page.tsx` **looked** like theirs was a
refactor (theirs extracted components, 786/621 lines vs ours' 4881/2384).
A section inventory disproved it:

- ours has **62 sections**, of which **48 are absent from theirs entirely**
- lost-if-taken: COGNITIVE MEMORY ENGINES, NATIVE GO MCP ORCHESTRATION,
  ENTERPRISE SECURITY & AUDITING, AUTONOMOUS WORKFLOW ORCHESTRATION, Swarm
  Code Gen Panel, Memory dreaming metrics, L3 Cold Archive Explorer

A first union attempt **silently lost 19 of them**, because some of ours' content
sat in regions git had auto-resolved to theirs. Caught by comparing the section
count before/after (62 → 43) and restored from stage 2 (`git show :2:file`).
Final file: **62/62 sections**.

> Lesson: when a merge "resolves cleanly", still diff the *inventory* (sections,
> functions, exports) against both parents. A clean marker count is not proof
> of no loss.

### Theirs' genuine wins, preserved
- BM25 tool ranking + `mergeToolResults` (`mcp_handlers.go`)
- Concurrent upstream/local with timeouts (`missing_handlers.go`)
- `FORWARDED_AUTH_HEADERS` proxy (`api/go/[...path]/route.ts`)
- MiMo + 19 harness addon installers (`installers/{linux,macos}/install.sh`)
- Node 24 toolchain (`.gitlab-ci.yml`, `.github/workflows/{ci,release}.yml`)
- Watchdog self-healing: `free_port()`, health-URL/port/systemd checks,
  alerting, pid files, log rotation, `watchdog.local.json` override

### Ours' work, preserved
- 48 feature sections in `dashboard-home-view.tsx`
- 11 components in `mcp/page.tsx` (`AddServerForm`, `BulkImportForm`,
  `ServerInspectionPanel`, `classifyImportNames`, `maskValue`, …)
- Both sides' test coverage in `route.test.ts` (15 `it`/`describe` total)
- `permissions:` block in `release.yml` (unioned with theirs' `env:`)

## Gotchas that cost real time (reuse these)

- **Rename conflicts carry a path suffix**: `<<<<<<< HEAD:apps/.../x.ts`.
  Regex must be `<<<<<<< [^\r\n]*`, not `<<<<<<< HEAD`.
- **Files are CRLF.** `\n`-only regexes match *nothing* silently. Use
  `newline=''` on open and `\r?\n` in patterns.
- **Filenames piped through `tee` gain a trailing `\r`** on this box. Always
  `tr -d '\r'` before using them as arguments.
- `git show :2:file` = ours, `:3:` = theirs — the reliable way to diff sides.
- **Empty HEAD side does not always mean "take theirs"** — but when *every*
  block has an empty HEAD, it does.
- **A merge can lose content outside the conflict blocks.** Verify with an
  inventory count, not just `grep -c '<<<<<<<'`.

## Still needs Robert's decision

- Merge the GitHub PR into `main` when reviewed (fast-forward).
- GitLab sync: recover the 3 missing DB blobs, or rewrite history to drop
  them (option A). No longer urgent - the work is safe on GitHub.
- Disposition of retained conflict branches (multimousergy x11, bg/bg_fix,
  hyper jules/tormentnexus, explorerexedecompiled) — genuinely his work vs
  abandoned AI experiments.
- `bobfilez_fix :: recovery/detached-work` diverged 730/309 — preserved to a
  backup ref, not merged.
- 19 unreachable submodule pins.
- Retire the auto-checkpoint noise generator (still unidentified).
