#!/usr/bin/env bash
# Protocol Step 1.1: Fetch all + tags across root and every submodule (recursive).
# Parallelized with a concurrency cap; per-repo timeout so one hung remote can't stall the sweep.
set -u
cd "$(git rev-parse --show-toplevel 2>/dev/null || echo ~/workspace)"
OUT=.sync/fetch-all.log
: > "$OUT"

fetch_one() {
  d="$1"
  [ -d "$d/.git" ] || [ -f "$d/.git" ] || return 0
  o=$(timeout 300 git -C "$d" fetch --all --tags --quiet 2>&1)
  rc=$?
  if [ $rc -eq 124 ]; then
    echo "TIMEOUT  $d" >> "$OUT"
  elif [ $rc -ne 0 ]; then
    echo "FAIL($rc) $d :: $(echo "$o" | head -1)" >> "$OUT"
  else
    echo "OK       $d" >> "$OUT"
  fi
}
export -f fetch_one
export OUT

# Root first
echo "=== root ===" >> "$OUT"
fetch_one "."

# All gitlink dirs (submodules), then any nested .git dirs found beneath them
git ls-files -s | awk '$1==160000 {print $4}' > .sync/gitlinks.txt
echo "=== submodules ($(wc -l < .sync/gitlinks.txt)) ===" >> "$OUT"
cat .sync/gitlinks.txt | xargs -P 6 -I{} bash -c 'fetch_one "{}"'

# Nested submodules of submodules
: > .sync/nested.txt
while read -r d; do
  [ -d "$d" ] && find "$d" -name .git -maxdepth 3 2>/dev/null
done < .sync/gitlinks.txt | sed 's:/\.git$::' | sort -u | grep -vxFf .sync/gitlinks.txt > .sync/nested.txt || true
echo "=== nested ($(wc -l < .sync/nested.txt)) ===" >> "$OUT"
[ -s .sync/nested.txt ] && cat .sync/nested.txt | xargs -P 6 -I{} bash -c 'fetch_one "{}"'

echo "" >> "$OUT"
echo "=== SUMMARY ===" >> "$OUT"
echo "OK:      $(grep -c '^OK ' "$OUT")" >> "$OUT"
echo "FAIL:    $(grep -c '^FAIL' "$OUT")" >> "$OUT"
echo "TIMEOUT: $(grep -c '^TIMEOUT' "$OUT")" >> "$OUT"
