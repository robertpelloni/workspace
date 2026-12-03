#!/usr/bin/env bash
# Regenerate SUBMODULES.md as a real structural map: name, location, remote
# URL, pinned commit, and current checkout. Kept as a script because the
# harness wraps one-liners in bash -c "..." and the nested quotes/parens in
# markdown output get mangled on the way through.
# NOTE: no `set -e` here on purpose. The generator walks 141 nested submodule
# paths and `git ls-tree` legitimately returns non-zero for some of them (a
# path that is not a direct child of the current tree). Under `set -e` that
# aborted the loop after ~14 rows and silently truncated the table.
set -u

cd ~/workspace
OUT=SUBMODULES.md

{
  echo "# Submodule Map"
  echo ""
  echo "Auto-generated structural map of every submodule: where it lives, where"
  echo "it comes from, what the parent pins, and what is actually checked out."
  echo ""
  echo "Regenerate with: \`bash scripts/gen-submodule-map.sh\`"
  echo ""
  echo "Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo ""
  echo "Total submodules: $(git submodule status 2>/dev/null | wc -l)"
  echo ""
  echo "## Legend"
  echo ""
  echo "- **pinned** - the commit the parent repo records (the gitlink)"
  echo "- **checked out** - what is actually on disk right now"
  echo "- **state** - \`in sync\`, \`ahead\` (local work not yet recorded by the"
  echo "  parent), \`behind\` (parent pin is newer than the checkout), or"
  echo "  \`unreachable\` (the pinned commit does not exist in the submodule -"
  echo "  a dangling pin, usually left by an earlier history rewrite)"
  echo ""
  echo "## Submodules"
  echo ""
  echo "| Submodule | Remote | Pinned | Checked out | State |"
  echo "|---|---|---|---|---|"

  # Parse with awk, not bash substrings. Nested submodules are indented with
  # extra leading whitespace in `git submodule status --recursive`, so taking
  # the flag as ${line:0:1} and the rest as ${line:1} shifts the whole line by
  # one and silently mangles the pinned sha (20b7b63d25df for what is really
  # 920b7b63d25d). That produced a bogus pile of "unreachable pin" rows.
  # awk's default field splitting handles the indentation for free.
  # Iterate over a list built up-front, NOT a pipe into `while read`. Git
  # commands inside a `while read` loop inherit the loop's stdin and eat the
  # remaining lines, which silently truncated the table at 15 rows.
  MODULES="$(git submodule status --recursive 2>/dev/null | awk '{print $2}')"
  for name in $MODULES; do
    [ -n "$name" ] || continue

    # Get the PINNED sha from the index/HEAD tree rather than parsing it out
    # of the status line. `git submodule status` prefixes the sha with a
    # one-char flag and indents nested modules, which made bash substring
    # slicing shift the hash by a character and report "unreachable pin" for
    # modules that were perfectly in sync. git ls-tree is authoritative.
    sha="$(git ls-tree HEAD -- "$name" 2>/dev/null | awk '{print $3}')"
    [ -n "$sha" ] || continue
    [ -d "$name" ] || { printf "| %s | - | \`%s\` | - | not initialized |\n" "$name" "${sha:0:12}"; continue; }

    cur="$(git -C "$name" rev-parse HEAD 2>/dev/null || echo '-')"
    [ -n "$cur" ] || cur='-'

    # Resolve state. Prefer real ahead/behind numbers; fall back to a simple
    # equality check, which is what "in sync" actually means.
    state="in sync"
    if [ "$sha" != "$cur" ] && [ "$cur" != "-" ]; then
      if git -C "$name" cat-file -e "$sha" 2>/dev/null; then
        ahead="$(git -C "$name" rev-list --count "$sha".."$cur" 2>/dev/null || echo '?')"
        behind="$(git -C "$name" rev-list --count "$cur".."$sha" 2>/dev/null || echo '?')"
        if [ "$ahead" != "0" ] && [ "$behind" = "0" ]; then state="ahead +$ahead"
        elif [ "$behind" != "0" ] && [ "$ahead" = "0" ]; then state="behind -$behind"
        else state="diverged +$ahead/-$behind"; fi
      else
        state="unreachable pin"
      fi
    elif [ "$cur" = "-" ]; then
      state="not checked out"
    fi

    url="$(git -C "$name" remote get-url origin 2>/dev/null || echo '-')"

    # NOTE: single-quoted format string. With double quotes the markdown
    # backticks would be evaluated as command substitution by the shell -
    # which produced a bogus "fg: no job control" and rows split across two
    # lines. Arguments are passed separately so nothing is interpolated into
    # the format itself.
    printf '| %s | %s | `%s` | `%s` | %s |\n' "$name" "$url" "${sha:0:12}" "${cur:0:12}" "$state"
  done
  echo ""
  echo "## Notes"
  echo ""
  echo "- \`unreachable pin\` entries are safe to advance: verify the checkout is"
  echo "  pushed and merged upstream first (0 unpushed, and HEAD is an ancestor of"
  echo "  origin/main), then \`git add <name>\` to record it. Two such pins were"
  echo "  repaired this way in Protocol #341 (bobbybookmarks, bobfilez_fix)."
  echo "- Vendored mirrors under \`libs/\` inside bobfilez point at OFFICIAL"
  echo "  upstreams we do not own (FFmpeg/FFmpeg, ImageMagick/ImageMagick). Their"
  echo "  commits cannot be pushed. Do not attempt it."
} > "$OUT"

echo "wrote $OUT"
echo "  lines: $(wc -l < "$OUT")"
echo "  remote URLs: $(grep -c 'github.com\|gitlab.com' "$OUT")"
echo "  rows: $(grep -c '^| ' "$OUT")"
