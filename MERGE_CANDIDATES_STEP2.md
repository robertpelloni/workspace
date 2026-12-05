# STEP 2 — merge-candidate inventory (analysis done, merges NOT executed)

## Why merges are not executed yet
**Another session is actively committing in this workspace RIGHT NOW.**
Observed during this session:
    HEAD moved 6dec31376 -> 0f7f6a4af mid-session
    0f7f6a4af "perf: git status 2m19s -> 1.2s (TASK 3 core fix)"
    fb73e379a "chore: gitignore runtime sidecars ... (TASK 3 step 1)"
HyperNexus working tree holds 2676 uncommitted changes (theirs).

A test merge of muse-wonder-dashboard correctly ABORTED ("Please commit your
changes or stash them before you merge"). No MERGE_HEAD left behind, nothing
disturbed. Merging into a tree another agent is actively editing is how
progress gets lost, so I stopped here deliberately.

## Branch scan: 126 submodules
First 40 repos: 3141 unmerged branches total.
Split: 1482 local (refs/heads) vs 1659 remote.

### IGNORE per protocol (vendored upstream, not our work)
  bgtk: 2872 branches total / 1425 local - all upstream GTK bugfix branches
        (6304-changing-menu, amolenaar/fix-dnd-macos-26-gtk-4-20,
         BUG_gtk3_containers_scroll_precedence, gtk-*, matthiasc, ebassi,
         mcatanzaro, gbsneto). VENDORED UPSTREAM - do not merge.

### PRESERVE, do not merge (safety nets)
  github/backup/*  github/snapshot/*  gh-backup/*  rescue/*

## REAL MERGE CANDIDATES (highest value first)

1. **HyperNexus / github/lane/muse-wonder-dashboard  (+15, 526 ins / 116 del)**
   NOT merged. Genuinely valuable:
     - NEW apps/web/src/app/dashboard/cross-session-bus-panel.tsx (287 lines)
     - NEW cross-session-bus-panel.test.ts (73 lines)
     - feat(kernel): muse-wonder-1.0-contributor everywhere, fleet wonder-primary
     - fix(codex): accept wonder-primary in check, default wonder
     - nav-config.ts dedupe, go/internal/httpapi/{anthropic,openai}_compat.go
   Exists in 3 places at +15 each (HyperNexus:github/lane/*,
   HyperNexus2old:gh/lane/*, HyperNexus2old:gh-backup/lane/*) - reconcile
   the copies, merge once.

2. **HyperNexus / github/feature/cloud-dashboard-mcp-sse-*  (+67)**
   Largest genuine feature delta. Needs inspection before merge.

3. **HyperNexus / gitlab/tmp/sync-chunk-2 (+401), sync-sub3a (+402)**
   Likely sync artifacts, not features. Verify before merging.

4. **CodeWhale-Extensions / origin/feature/v0.8.48-crate-consolidation (+18)**

5. Small: bobeditpro (3), bobfilez_fix (2), bobbybookmarks (2),
   JWildfire (2), ArrowVortex (2), bobfilez, bob_and_lum_sitcom, bcs, agentirc

## ALSO OPEN
- 16 dangling .gitmodules entries (config but no gitlink) - non-blocking
- /tmp/hn-merge TS typecheck: 11 errors, all pre-existing
  (pnpm add drizzle-orm pg @types/pg was aborted mid-run)

## SAFE NEXT STEP
Wait for the other session to commit/stash, OR coordinate with it. Then merge
candidate #1 (muse-wonder-dashboard) - it is self-contained (new panel + test)
and low-collision.
