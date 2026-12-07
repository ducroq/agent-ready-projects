#!/usr/bin/env bash
# Rule 15 — the AUTO-LOADED set only ratchets down.
#
# Usage: autoload-ratchet.sh <repo-root> [--update | --raise "<reason>"]
#
# Violations to stdout, coverage and notes to stderr. Exit 0 clean (or SKIPPED), 1
# violations, 2 could not run. An unlocked shrink is a NOTE on stderr and exits 0:
# it failed until 2026-12-07, which forced a lock in mid-edit, and the next
# few-byte rewording then failed as growth (gotcha "Ratchet locked mid-change",
# x16). The lock is taken once, at session end (CLAUDE.md, Savepoint, Mandatory
# steps). Trade: until that lock, growth back up to the old ceiling is not
# flagged. A session that ends without it carries the gap into the next one. A `SKIPPED:` line on stderr means the rule did not
# bind and the caller must count it as not-run, never as a pass.
#
# WHY A RATCHET AND NOT A LIMIT. `templates/audit-context.md` flagged (until 2026-11-28; now `curate`'s) the project
# file over 35,000 characters (soft) and 40,000 (hard), and says where those come
# from: 40,000 is **where Claude Code itself warns**. That is an alarm, not a
# budget — nothing anywhere claims 40,000 is a good size, and the same skill says
# outright that NO character threshold for the memory index has been derived.
# Rule 8 already settled how this repo handles that: "A ratchet, not a budget: no
# threshold invented". This is rule 8's mechanism pointed at the other surface.
#
# WHY THIS SURFACE. It is the session-start set: CLAUDE.md, which Claude Code
# auto-loads, plus memory/MEMORY.md, which it does NOT (only the user-level
# ~/.claude/projects/<slug>/memory/MEMORY.md is auto-loaded) but which a
# resumed session is told to read first — CLAUDE.md's "continue" row.
# Found 2026-09-26 by /audit-context Step 1. The old name "auto-loaded" survives
# in this script's output strings because the fixture asserts on them.
# templates/ is paid per invocation and is
# already ratcheted; this was measured and unbudgeted, at 49,172 bytes against
# the 40,000 alarm, and it GREW during the session that was cutting it.
#
# TWO NUMBERS, both ratcheted, neither derived: total bytes, and the index's line
# count. The line count is here because an index is a list — `audit-context`
# prescribes ~60 lines for it and declines to prescribe characters, so a ratchet
# is the only honest instrument for the second one.
set -u

root="${1:-}"; mode="${2:-}"; reason="${3:-}"
[ -n "$root" ] && [ -d "$root" ] || { echo "usage: autoload-ratchet.sh <repo-root> [--update|--raise <reason>]" >&2; exit 2; }
cd "$root" || exit 2
# The baseline lives in memory/ (gitignored, its own local git), not in a tracked
# file: it measures memory/MEMORY.md, which CI never has, and a tracked baseline
# turned every index edit into a branch, a PR and a CI wait (2026-11-17: nine
# wrap-only PRs in two days carried little else).
BASELINE="memory/autoload-baseline.tsv"

# DECLARED, not discovered — and that is the one place this differs from rule 8.
# The auto-loaded set is a fact about the tool, not a directory: CLAUDE.md is read
# every session by Claude Code, and memory/MEMORY.md by the CLAUDE.md row that
# routes to it. A `find` cannot know that, so the list is written down and a file
# joining it is a deliberate edit here.
AUTOLOAD="CLAUDE.md memory/MEMORY.md"

missing=""
for f in $AUTOLOAD; do [ -f "$f" ] || missing="$missing $f"; done
if [ -n "$missing" ]; then
  # memory/ is gitignored, so a fresh clone and CI have no index. Measuring the
  # remaining member would read as a large shrink, and a later lock would set
  # the ceiling from half the set.
  case "$mode" in --update|--raise)
    echo "cannot $mode: the auto-loaded set is incomplete —$missing absent, so there is nothing to set a ceiling from and nothing was written" >&2; exit 2 ;;
  esac
  echo "SKIPPED: the auto-loaded set is incomplete —$missing absent (gitignored here). A partial measure reads as a shrink, so this rule does not bind." >&2
  echo "      0 of 2 auto-loaded file(s) measured" >&2
  exit 0
fi

bytes=0
for f in $AUTOLOAD; do bytes=$((bytes + $(wc -c < "$f"))); done
lines=$(wc -l < memory/MEMORY.md)

read_key() { sed -n "s/^# $1[[:space:]]\{1,\}\([0-9]\{1,\}\).*/\1/p" "$BASELINE" 2>/dev/null | head -1; }
prior_notes() { [ -f "$BASELINE" ] && grep -E '^# (RAISED|seeded|ratcheted) ' "$BASELINE" || :; }

write_baseline() { # write_baseline <bytes> <lines> <note>
  local carried; carried=$(prior_notes)
  { echo "# Lint rule 15 baseline — the AUTO-LOADED set. Both numbers only go DOWN."
    echo "# Lock a reduction in:  bash tests/lint/autoload-ratchet.sh . --update"
    echo "# Pay for growth deliberately:  ... --raise \"why this must get bigger\""
    echo "# Every raise is recorded below, oldest first; notes accumulate, never replace."
    echo "# BYTES $1"
    echo "# LINES $2"
    [ -n "$carried" ] && printf '%s\n' "$carried"
    [ -n "${3:-}" ] && echo "# $3"
    for f in $AUTOLOAD; do printf '%s\t%s\n' "$f" "$(wc -c < "$f")"; done
  } > "$BASELINE"
}

case "$mode" in
  --update)
    if [ ! -f "$BASELINE" ]; then
      write_baseline "$bytes" "$lines" "seeded $(date +%Y-%m-%d)"
      echo "baseline seeded at $bytes bytes / $lines index lines"; exit 0
    fi
    wb=$(read_key BYTES); wl=$(read_key LINES)
    if { [ -n "$wb" ] && [ "$bytes" -gt "$wb" ]; } || { [ -n "$wl" ] && [ "$lines" -gt "$wl" ]; }; then
      echo "REFUSED: --update cannot raise the ceiling (bytes ${wb:-none} -> $bytes, lines ${wl:-none} -> $lines)." >&2
      echo "Pay for it with a cut elsewhere, or raise it deliberately:" >&2
      echo "    bash tests/lint/autoload-ratchet.sh . --raise \"why this must get bigger\"" >&2
      exit 2
    fi
    write_baseline "$bytes" "$lines" "ratcheted down $(date +%Y-%m-%d)"
    echo "baseline updated: $bytes bytes / $lines index lines (commit $BASELINE with the handoff)"; exit 0 ;;
  --raise)
    [ -n "$reason" ] || { echo "REFUSED: --raise needs a reason argument. The reason is the whole point." >&2; exit 2; }
    ob=$(read_key BYTES); ol=$(read_key LINES)
    write_baseline "$bytes" "$lines" "RAISED $(date +%Y-%m-%d) from ${ob:-none}b/${ol:-none}l to ${bytes}b/${lines}l: $reason"
    echo "ceiling RAISED ${ob:-none} -> $bytes bytes, ${ol:-none} -> $lines lines: $reason"; exit 0 ;;
  ''|--check) ;;
  *) echo "unknown mode: $mode" >&2; exit 2 ;;
esac

[ -f "$BASELINE" ] || { echo "cannot read $BASELINE — this rule has no ceiling to compare against and checked nothing" >&2; exit 2; }
wb=$(read_key BYTES); wl=$(read_key LINES)
{ [ -n "$wb" ] && [ -n "$wl" ]; } || { echo "$BASELINE carries no '# BYTES'/'# LINES' line — this rule cannot bind and checked nothing" >&2; exit 2; }

issues=0
if [ "$bytes" -gt "$wb" ]; then
  echo "auto-loaded set GREW: $bytes bytes against $wb (+$((bytes - wb))). This is paid every session before anyone asks for anything. Cut something, or raise it deliberately with --raise \"<reason>\"."
  issues=$((issues + 1))
elif [ "$bytes" -lt "$wb" ]; then
  echo "      NOTE: auto-loaded set is $((wb - bytes)) bytes SMALLER than the ceiling; lock it at session end: bash tests/lint/autoload-ratchet.sh . --update" >&2
fi
if [ "$lines" -gt "$wl" ]; then
  echo "memory/MEMORY.md GREW to $lines lines against $wl (+$((lines - wl))). An index is a list; a line is a unit of content there."
  issues=$((issues + 1))
elif [ "$lines" -lt "$wl" ]; then
  echo "      NOTE: memory/MEMORY.md is $((wl - lines)) line(s) shorter than the ceiling; lock it at session end with --update" >&2
fi

# Always say the size: silence from a checker that did not run is what this whole
# rule family exists to prevent.
echo "      2 auto-loaded file(s) measured; $bytes bytes against $wb, index $lines lines against $wl" >&2
[ "$issues" -eq 0 ] && exit 0
exit 1
