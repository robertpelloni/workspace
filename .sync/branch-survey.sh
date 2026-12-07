#!/usr/bin/env bash
# Step 2 preflight: branches with unique work vs base, scoped to repos we own.
# Defensive: every git call is wrapped in `timeout` because several repos in this tree
# have corrupt commit-graphs that make rev-list hang instead of failing.
set -u
cd "$(git rev-parse --show-toplevel 2>/dev/null || echo ~/workspace)"
OUT=.sync/branch-survey.txt
T=25
: > "$OUT"

g() { timeout "$T" git "$@" 2>/dev/null; }

survey() {
  d="$1"
  [ -d "$d/.git" ] || [ -f "$d/.git" ] || return 0
  git -C "$d" remote -v 2>/dev/null | grep -qi 'robertpelloni' || return 0

  base=$(g -C "$d" symbolic-ref --quiet --short HEAD)
  [ -z "${base:-}" ] && return 0
  bases=$(g -C "$d" for-each-ref --format='%(refname:short)' refs/heads | tr '\n' ' ')
  [ -z "${bases// /}" ] && return 0

  {
    echo "### $d  [HEAD=$base]"
    for b in $bases; do
      [ "$b" = "$base" ] && continue
      a=$(g -C "$d" rev-list --count --max-count=2000 "$base..$b")
      [ -z "${a:-}" ] && { echo "   SLOW/ERR  $b"; continue; }
      [ "$a" = "0" ] && continue
      hd=$(g -C "$d" log -1 --format='%s' "$b" | cut -c1-70)
      echo "   AHEAD=$a  $b  :: $hd"
    done
  } >> "$OUT"
}
export -f survey
export OUT T

survey "."
git ls-files -s | awk '$1==160000 {print $4}' | while read -r d; do survey "$d"; done

# compute counts before appending, so we never read the file we are writing
repos_scanned=$(grep -c '^###' "$OUT")
branches_ahead=$(grep -c 'AHEAD=[1-9]' "$OUT")
branches_slow=$(grep -c 'SLOW/ERR' "$OUT")
{
  echo ""
  echo "=== repos scanned:        $repos_scanned"
  echo "=== branches AHEAD>0:     $branches_ahead"
  echo "=== branches SLOW/ERR:    $branches_slow"
} >> "$OUT"
