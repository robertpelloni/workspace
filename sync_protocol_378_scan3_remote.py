#!/usr/bin/env python3
"""Protocol #378 remote scan: origin/* feature branches with unique commits in genuine project repos.
Excludes upstream mirrors, dependabot, gh-pages, giant forks. Read-only.
Fills the gap left by scan2 (which only looked at local branches).
"""
import subprocess, re, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(r"C:\Users\hyper\workspace")
OUT = ROOT / "sync_protocol_378_remote_features.json"
SKIP_TOP = {
    "bgtk","FFmpeg","topaz-ffmpeg","jdk","llvm-project","bdwgc","browser-use",
    "grammars-v4","geany","npp","tabby","timidity","element-web","muse",
    "projectM-upstream","stepmania","itgmania","beatoraja","linthesia","ksm-v2",
    "neverball","warp","hermes-agent","bobsgameonlinejava","bobmania","Cytopia",
    "Pixelorama","PixiEditor","aseprite","defold","tiled","piskel","grafx2",
}
SKIP_BR = ("upstream","dependabot","gh-pages","HEAD")

def run(cmd, cwd, timeout=25):
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, shell=True)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return -2, f"TIMEOUT {e}"

def load_paths():
    gm = (ROOT / ".gitmodules").read_text(encoding="utf-8", errors="replace")
    return sorted(set(re.findall(r"^\s*path\s*=\s*(.+?)\s*$", gm, re.M)))

def scan(rel):
    path = ROOT / rel
    if not (path / ".git").exists():
        return []
    rc, out = run("git symbolic-ref --short refs/remotes/origin/HEAD", path, 15)
    default = out.strip().replace("origin/","")
    if not default:
        rc2, out2 = run("git rev-parse --abbrev-ref HEAD", path, 15)
        default = out2.strip()
    if not default or default == "HEAD":
        default = "main"
    rc, out = run("git for-each-ref --format=%(refname:short) refs/remotes/origin/", path, 25)
    remotes = [b.strip() for b in out.splitlines() if b.strip() and not b.endswith("/HEAD")]
    # local branches (to skip remote mirror of local)
    rc, out = run("git for-each-ref --format=%(refname:short) refs/heads/", path, 25)
    local = set(b.strip() for b in out.splitlines() if b.strip())
    results = []
    for rr in remotes:
        br = rr[7:] if rr.startswith("origin/") else rr
        if br == default or any(s in br for s in SKIP_BR):
            continue
        if br in local:
            continue  # already covered by local scan
        rc_a, out_a = run(f"git rev-list --count origin/{default}..origin/{br}", path, 15)
        try:
            ahead = int((out_a or "0").strip() or "0")
        except ValueError:
            continue
        if ahead <= 0:
            continue
        rc_c, out_c = run(f"git cherry origin/{default} origin/{br}", path, 20)
        cherry_plus = sum(1 for l in (out_c or "").splitlines() if l.startswith("+"))
        if cherry_plus <= 0:
            continue
        rc_s, out_s = run(f"git log --oneline origin/{default}..origin/{br} -5", path, 15)
        subjects = [l.strip() for l in (out_s or "").splitlines() if l.strip()][:5]
        results.append({"repo": rel, "branch": br, "default": default,
                        "ahead": ahead, "cherry_plus": cherry_plus, "subjects": subjects})
    return results

def main():
    paths = [p for p in load_paths() if p.split("/")[0] not in SKIP_TOP and p not in SKIP_TOP]
    print(f"Remote-scanning {len(paths)} project repos", flush=True)
    allf = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(scan, p): p for p in paths}
        for f in as_completed(futs):
            r = f.result()
            allf.extend(r)
            OUT.write_text(json.dumps(allf, indent=2), encoding="utf-8")
            if r:
                print(f"[remote-scan] {futs[f]}: {len(r)}", flush=True)
    allf.sort(key=lambda x: (-x["cherry_plus"], x["repo"]))
    OUT.write_text(json.dumps(allf, indent=2), encoding="utf-8")
    print(f"\n=== REMOTE feature branches with unique patches: {len(allf)} ===", flush=True)
    for f in allf:
        print(f"  {f['repo']} :: {f['branch']} [ahead {f['ahead']}, cherry+ {f['cherry_plus']}] {f['subjects'][:2]}", flush=True)
    print(f"Saved {OUT.name}", flush=True)

if __name__ == "__main__":
    main()
