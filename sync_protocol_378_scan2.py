#!/usr/bin/env python3
"""Protocol #378 focused scan: branch-level feature inventory for genuine project repos.
Skips giant upstream forks / mirrors (established SCAN_SKIP) where 'merge every branch' is destructive.
Writes incrementally to sync_protocol_378_features.json so a timeout never loses data.
Read-only: no merges, no working-tree mutation, no pushes.
"""
import subprocess, re, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(r"C:\Users\hyper\workspace")
OUT = ROOT / "sync_protocol_378_features.json"

# Giant forks / upstream mirrors / unrelated-history: NOT AI feature branches. Skip.
SCAN_SKIP = {
    "bgtk", "FFmpeg", "topaz-ffmpeg", "jdk", "llvm-project", "bdwgc",
    "browser-use", "grammars-v4", "geany", "npp", "tabby", "timidity",
    "element-web", "muse", "projectM-upstream", "stepmania", "itgmania",
    "beatoraja", "linthesia", "ksm-v2", "neverball", "warp", "hermes-agent",
    "milkdrop", "bobsgameonlinejava", "bobmania", "Cytopia", "Pixelorama",
    "PixiEditor", "aseprite", "defold", "tiled", "piskel", "grafx2",
}

def run(cmd, cwd, timeout=25):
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
    return sorted(set(re.findall(r"^\s*path\s*=\s*(.+?)\s*$", gm, re.M)))

def scan_repo(rel):
    path = ROOT / rel
    if not (path / ".git").exists():
        return []
    rc, out = run("git rev-parse --abbrev-ref HEAD", path, 15)
    current = out.strip()
    if not current or current == "HEAD":
        rc2, out2 = run("git branch --format=%(refname:short)", path, 15)
        local = [b.strip() for b in out2.splitlines() if b.strip()]
        current = "main" if "main" in local else ("master" if "master" in local else "main")
    rc, out = run("git for-each-ref --format=%(refname:short) refs/heads/", path, 25)
    local_branches = [b.strip() for b in out.splitlines() if b.strip()]
    results = []
    for br in local_branches:
        if br == current or br.endswith("/HEAD") or "upstream" in br or "dependabot" in br:
            continue
        rc_a, out_a = run(f"git rev-list --count {current}..{br}", path, 15)
        try:
            ahead = int((out_a or "0").strip() or "0")
        except ValueError:
            continue
        if ahead <= 0:
            continue
        rc_b, out_b = run(f"git rev-list --count {br}..{current}", path, 15)
        try:
            behind = int((out_b or "0").strip() or "0")
        except ValueError:
            behind = 0
        rc_s, out_s = run(f"git log --oneline {current}..{br} -6", path, 15)
        subjects = [l.strip() for l in (out_s or "").splitlines() if l.strip()][:6]
        rc_c, out_c = run(f"git cherry {current} {br}", path, 20)
        cherry_plus = sum(1 for l in (out_c or "").splitlines() if l.startswith("+"))
        results.append({"repo": rel, "branch": br, "current": current,
                        "ahead": ahead, "behind": behind, "cherry_plus": cherry_plus,
                        "subjects": subjects})
    return results

def main():
    paths = [p for p in load_paths() if p.split("/")[0] not in SCAN_SKIP and p not in SCAN_SKIP]
    print(f"Scanning (giant forks skipped): {len(paths)} repos", flush=True)
    all_features = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(scan_repo, p): p for p in paths}
        for f in as_completed(futs):
            feats = f.result()
            all_features.extend(feats)
            # incremental save
            OUT.write_text(json.dumps(all_features, indent=2), encoding="utf-8")
            if feats:
                print(f"[scan] {futs[f]}: {len(feats)}", flush=True)
    all_features.sort(key=lambda x: (-x["cherry_plus"], x["repo"]))
    OUT.write_text(json.dumps(all_features, indent=2), encoding="utf-8")
    print(f"\n=== TOTAL feature branches (local, unique commits): {len(all_features)} ===", flush=True)
    for f in all_features:
        print(f"  {f['repo']} :: {f['branch']} [ahead {f['ahead']}, behind {f['behind']}, cherry+ {f['cherry_plus']}]", flush=True)
    print(f"Saved {OUT.name}", flush=True)

if __name__ == "__main__":
    main()
