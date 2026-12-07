#!/usr/bin/env python3
"""Protocol #313 reverse: merge updated default back into retained feature branches (cherry+ >= 10)."""
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\hyper\workspace")
JOBS = [
    ("veilid_reddit_facebook", "main", "jules-scaffold-0.1.0-18345075036601368068"),
    # bobmani/itgmania jules-12512815185672744343-3c9d3dde: cherry vs release = 0 (fully contained), no reverse needed
]

def run(cmd, cwd, timeout=240):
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

for rel, default, branch in JOBS:
    path = ROOT / rel
    run("git fetch origin --prune --quiet", path, 120)
    rc, out = run(f"git checkout {branch}", path, 60)
    if rc != 0:
        print(f"REV CHECKOUTFAIL {rel} {branch}: {out[-200:]}", flush=True)
        continue
    rc, out = run(f"git merge --no-ff {default} -m \"merge: {default} into {branch} (Protocol #313 reverse)\"", path, 240)
    if rc != 0:
        run("git merge --abort", path, 30)
        print(f"REV CONFLICT {rel} {branch} (retained, no reverse)", flush=True)
        run(f"git checkout {default}", path, 60)
        continue
    rc, out = run(f"git push origin {branch}", path, 180)
    print(f"REV {'PUSHED' if rc == 0 else 'PUSHFAIL'} {rel} {branch}", flush=True)
    run(f"git checkout {default}", path, 60)
print("REVERSE DONE")

