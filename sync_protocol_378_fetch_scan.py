#!/usr/bin/env python3
"""Protocol #378 foundation: parallel fetch + feature-branch scan across all .gitmodules paths.
Conservative: read/write refs only. No force operations, no working-tree mutation, no pushes.
Writes sync_protocol_378_fetch.json and sync_protocol_378_features.json.
"""
import subprocess, re, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import defaultdict

ROOT = Path(r"C:\Users\hyper\workspace")

def run(cmd, cwd, timeout=120):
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
        return -2, f"TIMEOUT/ERR {e}"

def load_paths():
    gm = (ROOT / ".gitmodules").read_text(encoding="utf-8", errors="replace")
    # only top-level entries (no nested whitespace tricks needed; regex is fine)
    return sorted(set(re.findall(r"^\s*path\s*=\s*(.+?)\s*$", gm, re.M)))

def fetch_one(rel):
    p = ROOT / rel
    if not (p / ".git").exists():
        return (rel, "NOT_INIT", "")
    rc, out = run("git fetch --all --tags --prune", p, 180)
    return (rel, "OK" if rc == 0 else "FAIL", (out or "")[-300:])

def scan_repo(rel):
    path = ROOT / rel
    if not (path / ".git").exists():
        return []
    rc, out = run("git rev-parse --abbrev-ref HEAD", path, 20)
    current = out.strip()
    if not current or current == "HEAD":
        rc2, out2 = run("git branch --format=%(refname:short)", path, 20)
        local = [b.strip() for b in out2.splitlines() if b.strip()]
        current = "main" if "main" in local else ("master" if "master" in local else "main")
    rc, out = run("git for-each-ref --format=%(refname:short) refs/heads/ refs/remotes/", path, 40)
    branches = [b.strip() for b in out.splitlines() if b.strip()]
    results = []
    for br in branches:
        if br == current or br.endswith("/HEAD") or "upstream/" in br or br.startswith("remotes/upstream"):
            continue
        # skip remote-tracking mirror of a local branch we already consider
        if br.startswith("origin/") and br[7:] in branches:
            continue
        if "dependabot" in br:
            continue
        rc_a, out_a = run(f"git rev-list --count {current}..{br}", path, 20)
        try:
            ahead = int((out_a or "0").strip() or "0")
        except ValueError:
            continue
        if ahead <= 0:
            continue
        rc_b, out_b = run(f"git rev-list --count {br}..{current}", path, 20)
        try:
            behind = int((out_b or "0").strip() or "0")
        except ValueError:
            behind = 0
        rc_s, out_s = run(f"git log --oneline {current}..{br} -8", path, 20)
        subjects = [l.strip() for l in (out_s or "").splitlines() if l.strip()][:8]
        rc_c, out_c = run(f"git cherry {current} {br}", path, 30)
        cherry_plus = sum(1 for l in (out_c or "").splitlines() if l.startswith("+"))
        rc_m, out_m = run("git status --porcelain -uno --ignore-submodules=dirty", path, 30)
        dirty = [l for l in (out_m or "").splitlines() if l.strip()]
        results.append({"repo": rel, "branch": br, "current": current,
                        "ahead": ahead, "behind": behind, "cherry_plus": cherry_plus,
                        "dirty_files": len(dirty), "subjects": subjects})
    return results

def main():
    paths = load_paths()
    print(f"Submodules in .gitmodules: {len(paths)}", flush=True)
    fetch_results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch_one, p): p for p in paths}
        for i, f in enumerate(as_completed(futs), 1):
            rel, st, tail = f.result()
            fetch_results.append({"path": rel, "status": st, "tail": tail})
            if st != "OK":
                print(f"[fetch {i}/{len(paths)}] {rel}: {st}", flush=True)
    ok = sum(1 for r in fetch_results if r["status"] == "OK")
    init = sum(1 for r in fetch_results if r["status"] == "NOT_INIT")
    fail = sum(1 for r in fetch_results if r["status"] == "FAIL")
    print(f"FETCH SUMMARY: {ok} OK / {init} NOT_INIT / {fail} FAIL of {len(paths)}", flush=True)
    (ROOT / "sync_protocol_378_fetch.json").write_text(json.dumps(fetch_results, indent=2), encoding="utf-8")

    all_features = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(scan_repo, p): p for p in paths}
        for f in as_completed(futs):
            feats = f.result()
            all_features.extend(feats)
            if feats:
                print(f"[scan] {futs[f]}: {len(feats)}", flush=True)
    print(f"\n=== TOTAL feature branches with unique commits: {len(all_features)} ===", flush=True)
    by_repo = defaultdict(list)
    for f in all_features:
        by_repo[f["repo"]].append(f)
    for repo in sorted(by_repo):
        for f in sorted(by_repo[repo], key=lambda x: -x["cherry_plus"]):
            print(f"  {repo} :: {f['branch']} [ahead {f['ahead']}, behind {f['behind']}, cherry+ {f['cherry_plus']}]", flush=True)
    (ROOT / "sync_protocol_378_features.json").write_text(json.dumps(all_features, indent=2), encoding="utf-8")
    print("Saved sync_protocol_378_features.json", flush=True)

if __name__ == "__main__":
    main()
