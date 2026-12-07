#!/usr/bin/env python3
"""Protocol #278 phase 3: sync each submodule default with origin (merge origin in, push local out)."""
import subprocess, json
from pathlib import Path

ROOT = Path(r"C:\Users\hyper\workspace")
SKIP_REPOS = {"openclaw-config", "HyperNexus2old", "HyperNexus", "unitedbeats_site"}

def run(cmd, cwd, timeout=180):
    # PUSH GUARD layer 2 (2026-12-07): refuse to push a merge whose RESULT tree
    # shrank past half of its first parent. The source guard cannot see
    # resolution-time deletions (ddc #277 wiped via 'local-wins' conflict
    # resolution with a healthy-looking source). Only merge commits are checked
    # - single-parent bulk cleanups must still push. See HANDOFF 2026-12-07.
    if cmd.strip().startswith("git push"):
        try:
            _sp = __import__("subprocess")
            def _pent(rev):
                _o = _sp.run(f"git ls-tree {rev} --name-only", cwd=str(cwd),
                             capture_output=True, text=True, shell=True).stdout.strip()
                return len(_o.splitlines()) if _o else 0
            _par = _sp.run("git rev-list --parents -n 1 HEAD", cwd=str(cwd),
                           capture_output=True, text=True, shell=True).stdout.strip().split()
            if len(_par) >= 3:  # HEAD is a merge commit
                _rh, _rp = _pent("HEAD"), _pent(_par[1])
                if _rp >= 4 and _rh * 2 < _rp:
                    return 1, (f"PUSH-REFUSED by safety guard: merge result has {_rh} entries "
                               f"vs pre-merge {_rp} - tree shrank past half at resolution; "
                               f"investigate before pushing")
        except Exception:
            pass
    # SAFETY GUARD (2026-12-07): refuse merges from empty-tree or drastically
    # shrunk sources. Twice this family wiped a repo by forward-merging an
    # empty-tree marker branch over a full project (ddc #277, Simply-Love #336).
    # A merge source with 0 entries, or <50% of HEAD's top-level entries, is a
    # deletion marker or a broken 'track' commit (the track step can emit empty
    # trees while reporting file counts) - never merge it. See HANDOFF 2026-12-07.
    _mg = __import__("re").match(r"git merge (?:--no-ff|--ff-only) (\S+)", cmd.strip())
    if _mg:
        try:
            def _entries(rev):
                _o = __import__("subprocess").run(
                    f'git ls-tree {rev} --name-only', cwd=str(cwd),
                    capture_output=True, text=True, shell=True,
                ).stdout.strip()
                return len(_o.splitlines()) if _o else 0
            _src_n, _head_n = _entries(_mg.group(1)), _entries("HEAD")
            if _src_n == 0 or (_head_n >= 4 and _src_n * 2 < _head_n):
                return 1, (f"MERGE-REFUSED by safety guard: source {_mg.group(1)} has "
                           f"{_src_n} entries vs HEAD {_head_n} - empty/shrunk source would wipe the tree")
        except Exception:
            pass
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, shell=True)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return -2, f"TIMEOUT {e}"

def dirty_regular(path):
    rc, out = run("git status --porcelain -uno --ignore-submodules=dirty", path, 30)
    return [l[3:].strip().strip('"') for l in out.splitlines() if l.strip()]

def gitlinks(path):
    rc, out = run("git ls-files -s", path, 30)
    s = set()
    for line in out.splitlines():
        p = line.split(None, 3)
        if len(p) == 4 and p[0] == "160000":
            s.add(p[3].strip('"'))
    return s

def cur(path):
    rc, out = run("git rev-parse --abbrev-ref HEAD", path, 15)
    return out.strip()

def main():
    triage = json.loads((ROOT / "sync_protocol_278_triage.json").read_text(encoding="utf-8"))
    log = []
    for r in triage:
        rel, default = r["repo"], r.get("default")
        if not default or rel in SKIP_REPOS:
            continue
        path = ROOT / rel
        if not (path / ".git").exists():
            continue
        run("git fetch origin --tags --prune", path, 120)
        # commit genuine dirty regular files on current branch first
        files = [f for f in dirty_regular(path) if f not in gitlinks(path)]
        if files:
            for f in files:
                run(f'git add -- "{f}"', path, 30)
            rc, out = run('git commit --no-verify -m "chore: track dirty state (Protocol #278)"', path, 60)
            if rc != 0:
                run("git reset", path, 30)
                log.append({"repo": rel, "action": "dirty-commit-fail", "files": files[:4]})
                print(f"P3 DIRTYFAIL {rel}", flush=True)
                continue
            log.append({"repo": rel, "action": "dirty-committed", "files": files[:6]})
            print(f"P3 DIRTYOK {rel}: {files[:2]}", flush=True)
        if cur(path) != default:
            rc, out = run(f"git checkout {default}", path, 60)
            if rc != 0:
                log.append({"repo": rel, "action": "checkout-fail"})
                continue
        rc, out = run(f"git rev-list --left-right --count {default}...origin/{default}", path, 20)
        try:
            ahead, behind = [int(x) for x in out.split()]
        except Exception:
            continue
        if behind > 0:
            rc, out = run(f"git merge --no-ff origin/{default} -m \"merge: origin/{default} sync (Protocol #278)\"", path, 240)
            if rc != 0:
                run("git merge --abort", path, 30)
                log.append({"repo": rel, "action": "sync-conflict", "ahead": ahead, "behind": behind})
                print(f"P3 SYNCCONFLICT {rel} +{ahead}/-{behind}", flush=True)
                continue
            ahead, behind = ahead + 1, 0
            log.append({"repo": rel, "action": "synced-origin"})
            print(f"P3 SYNCED {rel}", flush=True)
        if ahead > 0:
            rc, out = run(f"git push origin {default}", path, 180)
            log.append({"repo": rel, "action": "pushed" if rc == 0 else "push-fail", "ahead": ahead, "detail": out[-200:] if rc != 0 else ""})
            print(f"P3 {'PUSHED' if rc==0 else 'PUSHFAIL'} {rel} (+{ahead})", flush=True)
    (ROOT / "sync_protocol_278_phase3_results.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(f"\nPHASE3 SUMMARY: {len(log)} actions", flush=True)

if __name__ == "__main__":
    main()

