#!/usr/bin/env python3
"""Patch the sync_protocol_* family with the post-merge push guard (layer 2).

WHY: the merge-source guard (patch_protocol_merge_guard.py) blocks empty or
shrunk merge SOURCES, but a wipe can also come from the merge RESOLUTION -
ddc #277 ('local-wins conflicts') gutted a tree whose source looked healthy.
Layer 2 lives at the push boundary, mirroring AGENTS.md guardrail rule 2:
a MERGE commit whose result tree dropped below half of its first parent's
top-level entries is never pushed automatically. Non-merge commits are exempt
so legitimate bulk cleanups still push. Idempotent: marker skips guarded files.
"""
import re
from pathlib import Path

GUARD = '''    # PUSH GUARD layer 2 (2026-12-07): refuse to push a merge whose RESULT tree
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
                # NOTE: probe the first parent by SHA (_par[1]), never HEAD^1 -
                # caret is the cmd.exe escape character and silently mangles the
                # revision under shell=True (caught live: guard skipped itself).
                _rh, _rp = _pent("HEAD"), _pent(_par[1])
                if _rp >= 4 and _rh * 2 < _rp:
                    return 1, (f"PUSH-REFUSED by safety guard: merge result has {_rh} entries "
                               f"vs pre-merge {_rp} - tree shrank past half at resolution; "
                               f"investigate before pushing")
        except Exception:
            pass
'''

MARKER = "PUSH-REFUSED by safety guard"
RUN_DEF = re.compile(r"(def run\(cmd, cwd, timeout=\d+\):\n)")

patched = fixed = skipped = failed = 0
roots = [Path(r"C:\Users\hyper\workspace"), Path(r"C:\Users\hyper\workspace\backups\protocol336-local-variants-20261123")]
for root in roots:
    for f in sorted(root.glob("sync_protocol_*.py")):
        text = f.read_text(encoding="utf8")
        if MARKER in text:
            if '_pent("HEAD^1")' in text:
                # fixup for the caret-in-cmd.exe bug shipped in the first run
                f.write_text(text.replace('_pent("HEAD^1")', "_pent(_par[1])"), encoding="utf8")
                fixed += 1
            else:
                skipped += 1
            continue
        if "def run(cmd, cwd" not in text:
            continue
        new = RUN_DEF.sub(lambda m: m.group(1) + GUARD, text, count=1)
        if new == text:
            failed += 1
            print(f"NO-RUN-DEF-MATCH {f.name}")
            continue
        f.write_text(new, encoding="utf8")
        patched += 1
print(f"patched={patched} fixed={fixed} already-guarded={skipped} failed={failed}")
