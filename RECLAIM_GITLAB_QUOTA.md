# Reclaim GitLab quota — prepared, NOT executed

> **This procedure is IRREVERSIBLE.** It rewrites every commit SHA in
> HyperNexus. Every collaborator and every clone must re-clone afterwards.
> Run it only on your explicit decision.

## Why this is needed

~10.7 GB of blobs sit in tracked history. `.gitattributes` LFS rules only
affect **future** commits, so the repo keeps hitting the quota wall no matter
how careful new commits are.

| Size | Path |
|---:|---|
| 1586.0 MB | `metamcp.db` |
| 926.2 MB | `tormentnexus.db` |
| 606.0 MB | `archive/bin-legacy-20261113/` (50.5MB `hypernexus.exe.bak.*` x N) |
| 532.6 MB | `*.exe` / `*.dll` build artifacts |
| ~7 GB | other tracked binaries and DBs |

## Pre-flight

```bash
# 1. Confirm a full backup exists FIRST
git clone --mirror https://gitlab.com/robertpelloni/HyperNexus.git ~/HyperNexus-QUOTA-BACKUP.git

# 2. Confirm git-filter-repo is installed
pip install git-filter-repo

# 3. Work on a FRESH clone, never a working copy with uncommitted work
git clone https://gitlab.com/robertpelloni/HyperNexus.git /tmp/hn-quota
cd /tmp/hn-quota
```

## The rewrite — option A (recommended): drop large blobs

```bash
git filter-repo --strip-blobs-bigger-than 10M
```

## The rewrite — option B (more surgical): drop known offenders

```bash
git filter-repo \
  --path metamcp.db --path tormentnexus.db --path catalog.db \
  --path archive/bin-legacy-20261113 \
  --invert-paths
```

Then add `.gitattributes` LFS rules for `*.db`, `*.exe`, `*.bak.*` so they
never come back.

## Push (force required)

```bash
git push origin --force --all
git push origin --force --tags
```

## After — every collaborator

Old clones are INVALID. Remove the old checkout and re-clone. Do NOT try to
rebase or merge across the rewrite; there is no common history.

```bash
git clone https://gitlab.com/robertpelloni/HyperNexus.git
```

## What to do with GitHub

`gh` (github.com/HyperNexusLLC) is at `761c4fd24` and working. Either rewrite
it too for consistency, or keep it as-is and treat GitLab as the rewritten
canonical.

## Expected result

History drops to well under 1 GB of source, which clears the quota
permanently since the LFS rules then cover all future additions.

---

Status: **PREPARED, NOT RUN.** Awaiting the owner's go-ahead.
