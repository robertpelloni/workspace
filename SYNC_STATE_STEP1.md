# SYNC STATE — Protocol run — STEP 1 complete, STEP 2/3 NOT started

## STEP 1: Upstream tracking & submodule sanitization — DONE

### Upstream sync — NO MERGE NEEDED
    local HEAD:     9a6b99352
    origin/main:    9a6b99352   (in sync, 0/0)
    upstream/main:  54b5fc9de   (BEHIND local)
    upstream-only commits: 0    -> nothing to merge from upstream parent

Root repo fetched with `git fetch --all --tags` (new dependabot branch picked up).

### Submodule fetch — DONE
69 submodules fetched recursively. 2 skipped as orphans (below).

### Working-directory cleanliness
`git submodule foreach 'test -n "$(git status --porcelain)"'` -> NO output.
**Every submodule working directory is clean.** All 1505 root changes are:
    1443 untracked (new scripts/work)
      61 modified  (almost all submodule gitlink pointer moves)
       1 deleted   (MERGE_STATE_HyperNexus2old.md)
Real tracked-file edits: DEPLOY.md, HANDOFF.md, .pi-lens/sessions/*.json

## DEFECTS FOUND (needs a decision before STEP 2)

1. **Orphaned gitlinks** (tracked as 160000 but NO .gitmodules entry):
       hax
       ios_transfer
   `git submodule foreach` aborts on these ("No url found for submodule
   path 'hax' in .gitmodules"). They must be either given .gitmodules
   entries or removed as gitlinks.

2. **Dangling .gitmodules entries** (config present, no gitlink in index) — 16:
       bobmani/Simply-Love-SM5  bobmani/arrowvortex  bobmani/beatoraja
       bobmani/bobmania  bobmani/ddc  bobmani/ddc_onset
       bobmani/ffr-difficulty-model  bobmani/hymnmania  bobmani/itgmania
       bobmani/ksm-v2  bobmani/leraine-studio  bobmani/linthesia
       bobmani/pianogame  hymnmania  hypercode
   (list truncated at 15 of 16; see `comm -13` output)

   Counts: 126 gitlinks vs 140 .gitmodules paths.

## NOT DONE — STEP 2 and STEP 3 await

STEP 2 (dual-direction merge across all feature branches) is the large part
and was NOT started. It needs a full inventory of local+remote feature
branches across 126 submodules.

STEP 3 (scripts, version bump, docs, HANDOFF, push, build) not started.

## Left in flight
`pnpm --filter @hypernexus/web add drizzle-orm pg @types/pg` in
/tmp/hn-merge was aborted mid-run. TS typecheck stands at 11 errors
(all pre-existing) — see MERGE_STATE_HyperNexus2old.md.

## RESOLVED: orphaned gitlinks (retention-first)

Both orphans had real content and valid remotes, so per the protocol's
retention priority I ADDED .gitmodules entries rather than deleting:

    [submodule "hax"]
        path = hax
        url  = https://github.com/OleksandrChekhovskyi/hax.git
    [submodule "ios_transfer"]
        path = ios_transfer
        url  = https://github.com/AlexBeesley/ios_transfer.git

hax -> 927f3fa "Bump the website's manual on release"
ios_transfer -> fa74920 "Update README.md"

Result: orphans 2 -> 0. `git submodule foreach` now iterates 126
submodules with 0 fatal errors (previously aborted at the first orphan).

## STILL OPEN: 16 dangling .gitmodules entries
These are config entries with NO gitlink in the index, so they fail cleanly
rather than blocking (`git submodule status hymnmania` -> "pathspec did not
match any file(s) known to git"). Harmless but untidy; likely nested-child
paths that were flattened. Not blocking STEP 2.

## NEXT: STEP 2 — feature-branch reconciliation across 126 submodules
Now unblocked, since `git submodule foreach` completes.
