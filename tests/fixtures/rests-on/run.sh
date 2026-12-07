#!/usr/bin/env bash
# Fixture for lint rule 25 (tests/lint/rests-on.sh): seeded stale and fresh
# memory lines in a throwaway repo. Each case states the line the checker must
# print, or must not print; a checker that prints nothing fails the seeded cases.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
CHECK="$here/../../lint/rests-on.sh"
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
FAIL=0
pass(){ printf '  PASS  %s\n' "$1"; }
bad(){ printf '  FAIL  %s\n' "$1"; FAIL=1; }

r="$WORK/repo"; mkdir -p "$r/memory" "$r/docs"
git -C "$r" init -q
git -C "$r" config user.email fixture@example.invalid; git -C "$r" config user.name fixture
printf 'old\n' > "$r/docs/old.md"; printf 'new\n' > "$r/docs/new.md"; printf 'dirty\n' > "$r/docs/dirty.md"
git -C "$r" add docs
GIT_COMMITTER_DATE='2026-01-10T12:00:00' GIT_AUTHOR_DATE='2026-01-10T12:00:00' git -C "$r" commit -qm one
printf 'new2\n' >> "$r/docs/new.md"; git -C "$r" add docs/new.md
GIT_COMMITTER_DATE='2026-03-10T12:00:00' GIT_AUTHOR_DATE='2026-03-10T12:00:00' git -C "$r" commit -qm two
printf 'edit\n' >> "$r/docs/dirty.md"   # uncommitted: counts as today
printf 'u\n' > "$r/docs/untracked.md"     # untracked: counts as today
printf 'memory/\n' > "$r/.gitignore"; printf 'i\n' > "$r/memory/ignored.txt"

cat > "$r/memory/MEMORY.md" <<'EOF'
- S1 stale: rests on a file changed after its date <!-- rests-on 2026-02-01: docs/new.md -->
- N1 fresh: its file last changed before its date <!-- rests-on 2026-02-01: docs/old.md -->
- N2 same day is not flagged <!-- rests-on 2026-03-10: docs/new.md -->
- S2 gone: names a file that does not exist <!-- rests-on 2026-02-01: docs/gone.md -->
- S3 dirty: uncommitted change counts as today <!-- rests-on 2026-02-01: docs/dirty.md -->
- S4 two paths, one stale <!-- rests-on 2026-02-01: docs/old.md docs/new.md -->
- S5 malformed date <!-- rests-on 1 Feb 2026: docs/old.md -->
- S6 glob is a name, not a pattern <!-- rests-on 2026-02-01: docs/*.md -->
- N3 plain line, no marker
- S7 two markers, first stale <!-- rests-on 2026-02-01: docs/new.md --> and <!-- rests-on 2026-04-01: docs/new.md -->
- N4 quoted syntax `<!-- rests-on YYYY-MM-DD: path ... -->` is prose, not a marker
- S8 untracked file counts as today <!-- rests-on 2026-02-01: docs/untracked.md -->
- S9 gitignored path <!-- rests-on 2026-02-01: memory/ignored.txt -->
- S10 spans lines <!-- rests-on 2026-02-01: docs/old.md
  -->
EOF

out=$(bash "$CHECK" "$r" 2>"$WORK/err"); rc=$?
err=$(cat "$WORK/err")
has(){ grep -qF -- "$1" <<<"$out"; }

has 'MEMORY.md:1: rests on docs/new.md, changed 2026-03-10' && pass "S1 a file changed after the date is flagged" || bad "S1 stale line not flagged"
has 'MEMORY.md:2:' && bad "N1 fresh line flagged" || pass "N1 a file unchanged since the date is not flagged"
has 'MEMORY.md:3:' && bad "N2 same-day change flagged" || pass "N2 a same-day change is not flagged"
has 'MEMORY.md:4: rests on docs/gone.md, which does not exist' && pass "S2 a missing path is flagged" || bad "S2 missing path not flagged"
has 'MEMORY.md:5: rests on docs/dirty.md, changed' && pass "S3 an uncommitted change is flagged" || bad "S3 dirty file not flagged"
has 'MEMORY.md:6: rests on docs/new.md' && pass "S4 one stale path of two is flagged" || bad "S4 second path not checked"
has 'MEMORY.md:6: rests on docs/old.md' && bad "S4 fresh path of two flagged" || pass "S4 the fresh path of two is not flagged"
has 'MEMORY.md:7: malformed' && pass "S5 a malformed date is flagged" || bad "S5 malformed marker passed"
has 'MEMORY.md:8: rests on docs/*.md, which does not exist' && pass "S6 a glob is checked as a literal name" || bad "S6 glob expanded"
[ "$rc" -eq 1 ] && pass "exit 1 on findings" || bad "exit $rc on findings, want 1"
has 'MEMORY.md:10: rests on docs/new.md, changed 2026-03-10, after the line'"'"'s date 2026-02-01' && pass "S7 the first of two markers on a line is checked" || bad "S7 only the last marker checked"
has 'MEMORY.md:10: rests on docs/new.md, changed 2026-03-10, after the line'"'"'s date 2026-04-01' && bad "S7 fresh second marker flagged" || pass "S7 the fresh second marker is not flagged"
has 'MEMORY.md:11:' && bad "N4 quoted syntax flagged" || pass "N4 the syntax quoted in backticks is not checked"
has 'MEMORY.md:12: rests on docs/untracked.md, changed' && pass "S8 an untracked file is flagged" || bad "S8 untracked file not flagged"
has 'MEMORY.md:13: rests on memory/ignored.txt, which git does not track' && pass "S9 a gitignored path is flagged as untracked" || bad "S9 ignored path not flagged"
has 'MEMORY.md:14: rests-on marker does not close' && pass "S10 a marker split over two lines is flagged" || bad "S10 split marker not flagged"
grep -qF 'rests-on: 13 marker(s) in 1 file(s), 1 quoted in prose' <<<"$err" && pass "coverage line counts 13 markers, 1 quoted" || bad "coverage line wrong: $err"

# A clean file exits 0; no memory/ and no files given is a SKIP (3), never a pass.
printf -- '- fresh <!-- rests-on 2026-02-01: docs/old.md -->\n' > "$r/memory/MEMORY.md"
bash "$CHECK" "$r" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 0 ] && pass "a clean memory/ exits 0" || bad "clean run exited $rc"
rm -f "$r/memory/"*
bash "$CHECK" "$r" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 2 ] && pass "a memory/ with no .md is exit 2, never a clean pass" || bad "empty memory/ exited $rc, want 2"
rm -rf "$r/memory"
bash "$CHECK" "$r" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 3 ] && pass "no memory/ is a SKIP (exit 3)" || bad "no memory/ exited $rc, want 3"
bash "$CHECK" "$WORK/nope" >/dev/null 2>&1; rc=$?
[ "$rc" -eq 2 ] && pass "a missing root exits 2" || bad "missing root exited $rc, want 2"

[ $FAIL -eq 0 ] && echo "All rests-on fixture cases passed." || { echo "rests-on fixture FAILED"; exit 1; }
