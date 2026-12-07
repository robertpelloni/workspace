#!/usr/bin/env python3
"""Check staged submodule pointers point at commits published on their origin (avoid stale pins)."""
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\hyper\workspace")

def run(cmd, cwd, timeout=60):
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
    rc, out = run("git diff --cached --name-only", ROOT, 60)
    staged = [l.strip() for l in out.splitlines() if l.strip()]
    bad = []
    for rel in staged:
        p = ROOT / rel
        if not (p / ".git").exists():
            continue
        rc2, head = run("git rev-parse HEAD", p, 15)
        head = head.strip()
        if not head:
            continue
        # is HEAD reachable from any origin branch?
        rc3, out3 = run(f"git branch -r --contains {head}", p, 30)
        if rc3 != 0 or not out3.strip():
            bad.append((rel, head[:12]))
            print(f"UNPUBLISHED PIN {rel} {head[:12]}", flush=True)
    print(f"\nPINCHECK DONE: {len(bad)} unpublished", flush=True)
    Path("sync_protocol_315_unpublished.txt").write_text("\n".join(f"{a} {b}" for a, b in bad), encoding="utf-8")

if __name__ == "__main__":
    main()





