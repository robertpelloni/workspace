#!/usr/bin/env python3
"""Patch the sync_protocol_* family with the empty/shrunk-source merge guard.

WHY: the Protocol merge scripts forward-merge every branch in their triage list
with no tree check. Twice this wiped a repo (ddc #277 'local-wins', Simply-Love
#336 via an empty-tree marker branch 'backup/...-docs-delete'). Every numbered
run copies these files, so the guard must live INSIDE the shared run() template
in every copy - future copies inherit it. Idempotent: re-running skips guarded
files. See unitedbeats HANDOFF 2026-12-07.
"""
import re
from pathlib import Path

GUARD = '''    # SAFETY GUARD (2026-12-07): refuse merges from empty-tree or drastically
    # shrunk sources. Twice this family wiped a repo by forward-merging an
    # empty-tree marker branch over a full project (ddc #277, Simply-Love #336).
    # A merge source with 0 entries, or <50% of HEAD's top-level entries, is a
    # deletion marker or a broken 'track' commit (the track step can emit empty
    # trees while reporting file counts) - never merge it. See HANDOFF 2026-12-07.
    _mg = __import__("re").match(r"git merge (?:--no-ff|--ff-only) (\\S+)", cmd.strip())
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
'''

MARKER = "MERGE-REFUSED by safety guard"
RUN_DEF = re.compile(r"(def run\(cmd, cwd, timeout=\d+\):\n)")

patched = skipped = failed = 0
roots = [Path(r"C:\Users\hyper\workspace"), Path(r"C:\Users\hyper\workspace\backups\protocol336-local-variants-20261123")]
for root in roots:
    for f in sorted(root.glob("sync_protocol_*.py")):
        text = f.read_text(encoding="utf8")
        if MARKER in text:
            skipped += 1
            continue
        if "def run(cmd, cwd" not in text:
            continue  # data/analysis script without the merge runner
        new = RUN_DEF.sub(lambda m: m.group(1) + GUARD, text, count=1)
        if new == text:
            failed += 1
            print(f"NO-RUN-DEF-MATCH {f.name}")
            continue
        f.write_text(new, encoding="utf8")
        patched += 1
print(f"patched={patched} already-guarded={skipped} failed={failed}")
