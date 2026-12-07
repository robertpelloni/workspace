#!/usr/bin/env python3
"""Protocol #281 final verify: list branches still holding unique (cherry+) work vs local default."""
import subprocess, json
from pathlib import Path

ROOT = Path(r"C:\Users\hyper\workspace")
SKIP_REPOS = {"openclaw-config", "HyperNexus2old", "HyperNexus", "unitedbeats_site"}

def run(cmd, cwd, timeout=30):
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
    except Exception:
        return -2, "TIMEOUT"

def main():
    triage = json.loads((ROOT / "sync_protocol_334_triage.json").read_text(encoding="utf-8"))
    remaining = []
    for r in triage:
        rel, default = r["repo"], r.get("default")
        if not default or rel in SKIP_REPOS:
            continue
        path = ROOT / rel
        if not (path / ".git").exists():
            continue
        for f in r.get("features", []):
            br = f["branch"]
            if any(s in br for s in ["heads/upstream/", "upstream/", "gh-pages", "cloud-dashboard"]):
                continue
            if rel == "bobeditpro" and br == "main":
                continue
            rc, out = run(f"git cherry {default} {br}", path, 30)
            plus = sum(1 for l in out.splitlines() if l.startswith("+"))
            if plus > 0:
                remaining.append({"repo": rel, "branch": br, "cherry_plus": plus})
                print(f"UNMERGED {rel} {br} cherry+{plus}", flush=True)
    (ROOT / "sync_protocol_334_remaining.json").write_text(json.dumps(remaining, indent=2), encoding="utf-8")
    print(f"\nREMAINING UNMERGED: {len(remaining)}", flush=True)

if __name__ == "__main__":
    main()





