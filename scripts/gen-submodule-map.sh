#!/usr/bin/env bash
# Regenerate SUBMODULES.md: name, location, remote URL, pinned commit, actual
# checkout, and sync state.
#
# THE BUG THIS FIXES
# ------------------
# Earlier versions resolved the pinned sha with `git ls-tree HEAD -- <name>`
# from the workspace root. That only works for TOP-LEVEL submodules. For a
# nested path like AngelAgent/HyperNexus the root tree has no entry - the
# gitlink lives in the PARENT submodule's tree. Those rows either vanished or
# were reported as a bogus "unreachable pin".
#
# Correct rule: the pin for a nested path comes from its immediate parent's
# tree. A top-level module is its own parent (the workspace root).
#
# Also: git commands must have stdin redirected. Inside a `while read` loop
# they otherwise consume the remaining lines of the pipe and silently
# truncate the table - which is why an earlier build emitted only 15 of 141
# rows while the loop itself iterated all 141 times.
#
# And: no `set -e`. `git ls-tree` legitimately returns non-zero for paths it
# does not own, which would abort the walk.
set -u

# Resolve the workspace root from this script's own location — portable
# across Linux (/home/hyper/workspace) and Windows (C:/Users/hyper/workspace).
cd "$(dirname "$0")/.." || exit 1
OUT=SUBMODULES.md
LIST=/tmp/submod_names.txt

# Enumerate submodule paths robustly.
#
# WHY NOT `git submodule status --recursive`:
#   that single call aborts the ENTIRE walk the moment it meets an
#   uninitialized husk (e.g. itgmania / bobmani / MilkDrop3, whose upstream
#   trees declare `extern/IXWebSocket` with no matching .gitmodules mapping).
#   A truncated walk silently omits modules, and the map lost newly added
#   submodules that way. One broken submodule must not cost us the whole map.
#
# So: take the top-level set from the non-recursive call (which is reliable and
# complete), then add each module's own nested set individually with `|| true`
# so a failure only skips that one module's children.
: > "$LIST"
git submodule status 2>/dev/null | awk '{print $2}' >> "$LIST" || true
for top in $(git submodule status 2>/dev/null | awk '{print $2}'); do
  [ -e "$(pwd)/$top/.git" ] || continue
  git -C "$top" submodule status --recursive 2>/dev/null | awk -v p="$top" '{print p"/"$2}' >> "$LIST" || true
done
sort -u "$LIST" -o "$LIST"
TOTAL=$(grep -c . "$LIST" || true)

{
  echo "# Submodule Map"
  echo ""
  echo "Structural map of every submodule: location, remote source, pinned"
  echo "commit, and what is actually checked out."
  echo ""
  echo "Regenerate with: \`bash scripts/gen-submodule-map.sh\`"
  echo ""
  echo "Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo ""
  echo "Total submodule paths: $TOTAL"
  echo ""
  echo "## Legend"
  echo ""
  echo "- **pinned** - the commit the parent records (the gitlink)"
  echo "- **checked out** - what is on disk right now"
  echo "- **state**:"
  echo "  - \`in sync\` - pin matches the checkout"
  echo "  - \`ahead +N\` - local work the parent has not recorded"
  echo "  - \`behind -N\` - parent pin is newer than the checkout"
  echo "  - \`diverged\` - both directions"
  echo "  - \`unreachable pin\` - the pinned commit does not exist in the"
  echo "    submodule. A dangling pin, usually left by an earlier history"
  echo "    rewrite. Safe to advance once you confirm the checkout is pushed"
  echo "    and merged upstream (0 unpushed, HEAD an ancestor of origin/main)."
  echo ""
  echo "## Submodules"
  echo ""
  echo "| Submodule | Remote | Pinned | Checked out | State |"
  echo "|---|---|---|---|---|"
} > "$OUT"

while read -r name; do
  [ -n "$name" ] || continue

  # Fast bail for husks: a declared path whose directory does not exist cannot
  # have a checkout, and spawning git on it is the main cost of this loop
  # (1100+ paths x 3 git processes each, ~200ms per spawn on Windows).
  [ -e "$name" ] || continue

  # Parent is the immediate container; for a top-level module that is the
  # workspace root, which is where we already are.
  case "$name" in
    */*) parent="${name%/*}"; leaf="${name##*/}" ;;
    *)   parent=".";         leaf="$name" ;;
  esac

  # Pin lives in the PARENT's tree. Redirect stdin so we do not eat the loop.
  sha=$(git -C "$parent" ls-tree HEAD -- "$leaf" 2>/dev/null < /dev/null | awk '{print $3}')
  [ -n "$sha" ] || continue

  cur=$(git -C "$name" rev-parse HEAD 2>/dev/null < /dev/null)
  url=$(git -C "$name" remote get-url origin 2>/dev/null < /dev/null)
  [ -n "$cur" ] || cur="-"
  [ -n "$url" ] || url="-"

  if [ "$cur" = "-" ]; then
    st="not checked out"
  elif [ "$sha" = "$cur" ]; then
    st="in sync"
  elif git -C "$name" cat-file -e "$sha" 2>/dev/null < /dev/null; then
    a=$(git -C "$name" rev-list --count "$sha".."$cur" 2>/dev/null < /dev/null || echo "?")
    b=$(git -C "$name" rev-list --count "$cur".."$sha" 2>/dev/null < /dev/null || echo "?")
    if [ "$b" = "0" ] && [ "$a" != "?" ]; then st="ahead +$a"
    elif [ "$a" = "0" ] && [ "$b" != "?" ]; then st="behind -$b"
    else st="diverged +$a/-$b"; fi
  else
    st="unreachable pin"
  fi

  printf '| %s | %s | `%s` | `%s` | %s |\n' "$name" "$url" "${sha:0:12}" "${cur:0:12}" "$st" >> "$OUT"
done < "$LIST"

{
  echo ""
  echo "## Notes"
  echo ""
  echo "- Vendored mirrors under \`libs/\` inside bobfilez point at OFFICIAL"
  echo "  upstreams we do not own (FFmpeg/FFmpeg, ImageMagick/ImageMagick,"
  echo "  nicehash/NiceHashQuickMiner). Their commits cannot be pushed."
  echo "  Do not attempt it."
  echo "- \`unreachable pin\` rows are the actionable ones. Two such pins were"
  echo "  repaired in Protocol #341 (bobbybookmarks, bobfilez_fix) after"
  echo "  verifying 0 unpushed and HEAD == ancestor of origin/main."
} >> "$OUT"

echo "wrote $OUT"
echo "  paths processed: $TOTAL"
echo "  rows written: $(grep -c '^| ' "$OUT")"
echo "  remote URLs: $(grep -c 'github.com\|gitlab.com' "$OUT")"
echo "--- state distribution ---"
grep '^| ' "$OUT" | awk -F'|' '{print $6}' | sed 's/^ *//;s/ *$//;s/+[0-9][0-9]*/+N/;s/-[0-9][0-9]*/-N/' | sort | uniq -c | sort -rn | head -8
