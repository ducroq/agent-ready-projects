#!/usr/bin/env bash
# Lint rule 25: a memory line that names the files it rests on is flagged when
# one of them changed after the line's date.
#
# Marker, on the line it qualifies:  <!-- rests-on 2026-12-05: path/a.md path/b.sh -->
# Paths are relative to the repo root. The date is when someone last judged the
# line true against those files. To clear a flag, re-read the line, fix it if
# needed, and move the date forward. The rule flags; it never decides the line
# is wrong (work item dependency-staleness, decision 2026-11-29).
#
# A file "changed after" the date when its last commit in the repo is on a later
# day, or it has uncommitted changes (counted as today). A named path that does
# not exist is flagged too. A same-day commit is not flagged: day granularity,
# and the commit's day is in its committer's own timezone.
# A marker must open and close on one line; a path cannot contain a space; a
# marker right after a backtick is the syntax quoted in prose and is skipped.
#
# Usage: rests-on.sh <repo-root> [file ...]   (default: every *.md under memory/)
# stdout: one finding per line.  stderr: the coverage line.
# Exit: 0 clean, 1 findings, 2 could not run (incl. a memory/ with no .md),
#       3 SKIP (no memory/ and no files given).
set -uo pipefail
root=${1:?usage: rests-on.sh <repo-root> [file ...]}
shift
cd "$root" 2>/dev/null || { echo "rests-on: cannot enter $root" >&2; exit 2; }
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "rests-on: $root is not a git work tree" >&2; exit 2; }

files=("$@")
if [ ${#files[@]} -eq 0 ]; then
  [ -d memory ] || { echo "rests-on: SKIP, no memory/ here (gitignored, absent in CI)" >&2; exit 3; }
  while IFS= read -r f; do files+=("$f"); done < <(find memory/ -name '*.md' -type f | sort)
  [ ${#files[@]} -gt 0 ] || { echo "rests-on: memory/ holds no .md file, so nothing was checked" >&2; exit 2; }
fi

set -f   # a path in a marker is a name, never a glob
today=$(date +%Y-%m-%d)
markers=0; quoted=0; findings=0
flag(){ echo "$1"; findings=$((findings + 1)); }
for f in "${files[@]}"; do
  [ -f "$f" ] || { echo "rests-on: $f does not exist" >&2; exit 2; }
  while IFS= read -r hit; do
    n=${hit%%:*}; rest=${hit#*:}
    # Every marker on the line, not only the last. A marker opened by a
    # backtick is the syntax quoted in prose: counted as quoted, not checked.
    while IFS= read -r m; do
      case $m in '`'*) quoted=$((quoted + 1)); continue ;; esac
      markers=$((markers + 1))
      case $m in *'-->') ;; *) flag "$f:$n: rests-on marker does not close (-->) on its own line"; continue ;; esac
      body=${m#<!-- rests-on }; body=${body%-->}
      d=$(printf '%s' "$body" | sed -n 's/^\([0-9]\{4\}-[0-9]\{2\}-[0-9]\{2\}\): .*/\1/p')
      [ -n "$d" ] || { flag "$f:$n: malformed rests-on marker (want <!-- rests-on YYYY-MM-DD: path ... -->)"; continue; }
      paths=${body#*: }
      [ -n "${paths// /}" ] || { flag "$f:$n: rests-on marker names no path"; continue; }
      for p in $paths; do
        [ -e "$p" ] || { flag "$f:$n: rests on $p, which does not exist (a path cannot contain a space)"; continue; }
        if [ -n "$(git status --porcelain -- "$p" 2>/dev/null)" ]; then
          c=$today
        else
          c=$(git log -1 --format=%cs -- "$p" 2>/dev/null)
        fi
        [ -n "$c" ] || { flag "$f:$n: rests on $p, which git does not track (gitignored, or another repo)"; continue; }
        if [[ "$c" > "$d" ]]; then
          flag "$f:$n: rests on $p, changed $c, after the line's date $d: re-read the line, then move its date"
        fi
      done
    done < <(printf '%s\n' "$rest" | grep -oE '`?<!-- rests-on[^>]*>?')
  done < <(grep -n '<!-- rests-on' "$f")
done

echo "rests-on: $markers marker(s) in ${#files[@]} file(s), $quoted quoted in prose, $findings finding(s)" >&2
[ "$findings" -eq 0 ]
