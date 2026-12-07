#!/usr/bin/env bash
# Structural lint for agent-ready-projects.
# Catches drift between CLAUDE.md, memory/MEMORY.md, templates, and disk state.
# Run from any directory; the script cd's to repo root.

set -u
cd "$(dirname "$0")/../.."

ISSUES=0
SKIPPED=0
fail() { printf 'FAIL  %s\n' "$1"; ISSUES=$((ISSUES + 1)); }

echo "[1/25] CLAUDE.md path references resolve on disk"
# The two documented maintainer dirs (.claude/, memory/) are gitignored, so their
# CONTENTS are absent from every fresh clone — CI's included. A file reference under
# one of them is exempt only when it is BOTH absent AND still gitignored: a tracked
# file that was deleted still FAILs, a file under any other path still FAILs, and
# a path negated in .gitignore is tracked, so it is never exempt — the never-exempt
# set is DERIVED from those negations, not listed here.
# The exemption is COUNTED AND REPORTED, never silent — an exempted reference is a
# reference nobody checked, and this rule reported four FAILs on every fresh clone
# before the exemption existed, which is part of why it was never in CI (#115).
#
# ⚠️ And the rule gates on its own coverage. The line below reports how much was
# checked; reporting it is not the same as failing on it, and rule 2 one screen
# down refuses exactly that silence. An absent or emptied CLAUDE.md made this rule
# print `0 file reference(s) checked` and exit 0 — visible, ungated, and green.
# ⚠️ #125 — the exemption above is granted by `git check-ignore`, and OUTSIDE a git
# work tree that command fails for a reason that has nothing to do with the path.
# A tarball export, a vendored copy, a clone with .git removed: no exemption is
# granted, the maintainer-local references become FAILs, and `2>/dev/null` makes
# the cause invisible — four "missing file" FAILs that are indistinguishable from
# four genuinely missing files. Reproduced by deleting .git from a clone.
#
# A run outside a work tree cannot tell GITIGNORED from MISSING, so the rule
# reports itself SKIPPED rather than guessing — the same disposition rule 12 takes
# for an absent name list, and rule 2 for an absent memory/. **The trade, stated
# because a skip is a loosening**: a tarball consumer gets less checking and no
# failure. The alternative — a static allowlist of maintainer-local paths — stops
# asking git but then drifts silently the first time a path is added.
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "      SKIPPED: not inside a git work tree — cannot distinguish gitignored from missing (#125)"
  # Register it. A first draft printed the line without incrementing the counter,
  # so the run summary said "1 rule(s) SKIPPED" while two rules had skipped — the
  # exact under-report this counter exists to prevent, in the change that added a
  # skip. The line and the count are two different claims and both are load-bearing.
  SKIPPED=$((SKIPPED + 1))
  R1_SKIPPED=1
else
  R1_SKIPPED=0
fi
# A `!` line in .gitignore un-ignores a path, so anything matching one is TRACKED
# and present in every export — it must never take the maintainer-local exemption.
# DERIVED, not listed: the trade stated above says a static allowlist "drifts
# silently the first time a path is added", and this arm is the place that would
# happen. It did: `.claude/review-profile.md` was added to .gitignore in v1.40.0
# and a hardcoded list did not learn about it. .gitignore is an ordinary file and
# is readable outside a work tree, which is the only environment this branch is
# for, so nothing here has to ask git.
negated() {
  [ -f .gitignore ] || return 1
  local n neg
  neg=$(grep -E '^!' .gitignore 2>/dev/null | sed 's#^!##; s#/$##')
  [ -n "$neg" ] || return 1
  while IFS= read -r n; do
    [ -n "$n" ] || continue
    case "$1" in "$n"|"$n"/*) return 0 ;; esac
  done <<< "$neg"
  return 1
}
r1_checked=0; r1_exempt=0; r1_dirs=0; r1_dir_exempt=0
while IFS= read -r path; do
  r1_checked=$((r1_checked + 1))
  [ -e "$path" ] && continue
  case "$path" in
    # ⚠️ memory/ — the whole DIR must be absent, which is the fresh-clone shape and
    # the only state this exemption is for. A per-file test was wrong and was
    # measured wrong: `/memory/` is gitignored wholesale, so EVERY absent memory/
    # reference was exempt on a fully populated checkout too, and the stale pointer
    # `/curate` leaves behind when it renames or archives a topic file — this rule's
    # load-bearing class, still advertised in CLAUDE.md — scanned green. The
    # loosening had quietly traded the local catch for a clean CI run.
    memory/*)
      if [ "$R1_SKIPPED" -eq 1 ]; then r1_exempt=$((r1_exempt + 1)); continue; fi
      if [ ! -d memory ] && git check-ignore -q "$path" 2>/dev/null; then
        r1_exempt=$((r1_exempt + 1)); continue
      fi ;;
    # .claude/ cannot use that test: the directory exists in every clone, because
    # .claude/skills/ is tracked. So it stays per-file, and the residual gap is
    # DECLARED rather than hidden — a stale pointer to a renamed .claude/ file is
    # not caught. Every path .gitignore NEGATES is exempt from the exemption —
    # derived below, so adding a negation does not require editing this rule.
    .claude/*)
      # ⚠️ The skip splits this arm in two, and BOTH halves were got wrong once.
      # A path NEGATED in .gitignore is tracked and PRESENT in a tarball — a
      # dangling pointer to it is a real break whether or not git can be asked,
      # and exempting it under the skip silently excused the one class the
      # negation exists to keep checked. Everything else under `.claude/` IS
      # gitignored and legitimately absent, so refusing to exempt it re-created
      # #125's original symptom for a different path: a false FAIL on
      # `.claude/settings.json`, which is exactly what the skip is for. The
      # clone-lint fixture caught that second error in CI, not locally.
      if ! negated "$path" && [ "$R1_SKIPPED" -eq 1 ]; then
        r1_exempt=$((r1_exempt + 1)); continue
      fi
      if git check-ignore -q "$path" 2>/dev/null; then
        r1_exempt=$((r1_exempt + 1)); continue
      fi ;;
  esac
  fail "CLAUDE.md references \`$path\` but it does not exist"
# LC_ALL=C: under the maintainer's en_US.UTF-8, `gotcha-log.md` and `gotcha_log.md`
# collate equal and `sort -u` drops one — so the population, and the count printed
# below as evidence, would differ between this machine and CI. No collision exists
# today (27 references either way); this keeps it that way.
done < <(grep -oE '`[A-Za-z0-9_./-]+\.(md|yml|yaml|json|sh)`' CLAUDE.md | tr -d '`' | LC_ALL=C sort -u)

while IFS= read -r path; do
  # The two documented maintainer dirs (.claude/, memory/) are gitignored and may be
  # legitimately absent from a fresh clone — exempt them when absent AND still gitignored.
  # Scoped to an explicit allowlist, NOT a blanket "any gitignored dir" skip, so a shipped
  # dir mistakenly added to .gitignore and then deleted still FAILs.
  # (A stale ref to an exempted dir under its exact gitignored name is out of scope here.)
  r1_dirs=$((r1_dirs + 1))
  [ -d "$path" ] && continue
  case "$path" in
    # 2>/dev/null for the same reason the file loop has it: outside a git repo this
    # prints `fatal: not a git repository` into the middle of the FAIL list.
    # Same scoping as the file arm: only memory/ is excused by the skip.
    memory/) if [ "$R1_SKIPPED" -eq 1 ] || git check-ignore -q "$path" 2>/dev/null; then
        r1_dir_exempt=$((r1_dir_exempt + 1)); continue
      fi ;;
    .claude/) if git check-ignore -q "$path" 2>/dev/null; then
                        r1_dir_exempt=$((r1_dir_exempt + 1)); continue
                      fi ;;
  esac
  fail "CLAUDE.md references directory \`$path\` but it does not exist"
done < <(grep -oE '`[A-Za-z0-9_./-]+/`' CLAUDE.md | tr -d '`' | LC_ALL=C sort -u)
# ⚠️ The parenthetical is a CLAIM about how the exemption was decided, so it must
# not be printed when no `check-ignore` ran. Under the skip it asserted "absent
# AND gitignored" for references nothing had tested.
if [ "$R1_SKIPPED" -eq 1 ]; then
  printf '      %s file and %s directory reference(s) checked; %s + %s exempt (UNVERIFIED — rule SKIPPED, no gitignore test ran)\n' \
    "$r1_checked" "$r1_dirs" "$r1_exempt" "$r1_dir_exempt"
else
  printf '      %s file and %s directory reference(s) checked; %s + %s exempt (absent AND gitignored, under .claude/ or memory/)\n' \
    "$r1_checked" "$r1_dirs" "$r1_exempt" "$r1_dir_exempt"
fi
if [ ! -f CLAUDE.md ]; then
  fail "CLAUDE.md is absent — rule 1 checked nothing"
elif [ "$r1_checked" -eq 0 ] && [ "$r1_dirs" -eq 0 ]; then
  fail "rule 1 extracted 0 references from CLAUDE.md — it checked nothing"
elif [ "$r1_checked" -eq 0 ] && [ "$r1_dirs" -gt 0 ]; then
  # One arm dead while the other works. Rule 2 got this shape and rule 1 did not:
  # breaking the file regex alone printed `0 file and 17 directory` and exited 0.
  fail "rule 1 extracted 0 FILE references while $r1_dirs directory reference(s) were found — the file pattern is matching nothing"
fi

echo "[2/25] memory/MEMORY.md index integrity"
# ⚠️ SKIPPED IS NOT A PASS. memory/ is gitignored maintainer-local state, so on a
# fresh clone this file is absent and the rule can check NOTHING. Before #115 that
# was silent: `grep` wrote "No such file or directory" to stderr, the loop read an
# empty stream, zero failures were recorded, and the run printed "All lint checks
# passed" — an absent index and a clean index producing byte-identical output. That
# is the trap rules 6 and 12 are both built around, live in the rule two lines above
# them. In CI this skip is the EXPECTED state and must stay legible as one.
if [ ! -f memory/MEMORY.md ]; then
  echo "      SKIPPED: memory/MEMORY.md is absent (gitignored maintainer-local) — this rule checked nothing"
  SKIPPED=$((SKIPPED + 1))
else
  # ⚠️ The `memory/` prefix is optional in the pattern because the index writes it:
  # every pointer in it reads `memory/project_x.md`, and the original pattern
  # anchored on a backtick immediately before `project_`, so it matched ZERO of
  # them — this arm had been checking nothing for its whole life. Nothing said so
  # until the coverage line below was added; the rule was green either way, which
  # is #115's own lesson landing on #115's own fix.
  r2_refs=0; r2_files=0
  while IFS= read -r name; do
    r2_refs=$((r2_refs + 1))
    [ -e "memory/$name" ] || fail "memory/MEMORY.md references \`$name\` but it does not exist"
  done < <(grep -oE '`(memory/)?project_[a-z_]+\.md`' memory/MEMORY.md | tr -d '`' | sed 's|^memory/||' | LC_ALL=C sort -u)


  for f in memory/project_*.md; do
    [ -f "$f" ] || continue
    r2_files=$((r2_files + 1))
    name=$(basename "$f")
    grep -qF "$name" memory/MEMORY.md || fail "memory/$name exists but is not referenced in MEMORY.md"
  done
  # Scoped to "topic files exist but none was extracted", which is the pattern-miss
  # above and nothing else. A bare `-eq 0` would fail an index that legitimately
  # has no topic files yet — inventing a defect to avoid a silence is not a trade
  # this rule makes.
  if [ "$r2_refs" -eq 0 ] && [ "$r2_files" -gt 0 ]; then
    fail "rule 2 extracted 0 index references while $r2_files topic file(s) exist — the pattern is matching nothing"
  fi
  printf '      %s index reference(s) and %s topic file(s) checked\n' "$r2_refs" "$r2_files"
fi

echo "[3/25] skill template embedded SKILL.md frontmatter"
for f in templates/*.md; do
  grep -q 'SAVE AS:.*\.claude/skills/' "$f" || continue
  block=$(awk '/<!--/{c=1} c{print} /-->/{c=0}' "$f")
  printf '%s\n' "$block" | grep -qE '^[[:space:]]*name:' \
    || fail "$f: skill template missing \`name:\` in SAVE AS comment"
  printf '%s\n' "$block" | grep -qE '^[[:space:]]*description:' \
    || fail "$f: skill template missing \`description:\` in SAVE AS comment"
done

echo "[4/25] installed skills are loadable"
# Rule 3 checks that each template CARRIES installable frontmatter in its SAVE AS
# comment. It cannot check that an install CONVERTED it. That gap is not theoretical:
# an adopter repo was found holding all three skills copied verbatim, SAVE AS comment
# and all, frontmatter still inside the comment — none had ever registered, silently,
# for months. A skill that does not load fails by doing nothing, so nothing reports it.
# These are the reference installs every adopter copies; if they break, the copies do.
for d in .claude/skills/*/; do
  [ -d "$d" ] || continue
  name=$(basename "$d")
  f="${d}SKILL.md"   # $d already ends in /
  if [ ! -f "$f" ]; then
    fail ".claude/skills/$name/ has no SKILL.md — the directory registers nothing"
    continue
  fi
  if [ "$(head -1 "$f" | tr -d '\r')" != '---' ]; then
    fail "$f: no YAML frontmatter — will not register as a skill"
    continue
  fi
  # An unclosed block is not frontmatter: the fields below would be read from the body,
  # so a file that cannot register would pass. Rule 5 makes this check for templates/;
  # .claude/skills/*/SKILL.md is not in its glob, so it is made here.
  if ! head -40 "$f" | tr -d '\r' | awk 'NR>1 && /^---$/{found=1; exit} END{exit !found}'; then
    fail "$f: frontmatter opens but never closes within 40 lines — will not register"
    continue
  fi
  fm_name=$(tr -d '\r' < "$f" | awk 'NR>1 && /^---$/{exit} /^name:/{sub(/^name:[[:space:]]*/,""); sub(/[[:space:]]+$/,""); gsub(/^["'"'"']|["'"'"']$/,""); print; exit}')
  [ -n "$fm_name" ] || fail "$f: frontmatter has no \`name:\`"
  [ "$fm_name" = "$name" ] || fail "$f: frontmatter name \`$fm_name\` does not match directory \`$name\`"
  tr -d '\r' < "$f" | awk 'NR>1 && /^---$/{exit} /^description:[[:space:]]*[^[:space:]]/{found=1} END{exit !found}' \
    || fail "$f: frontmatter has no non-empty \`description:\` — the agent is never told when to use it"
done

echo "[5/25] top-level YAML frontmatter closure"
for f in templates/*.md templates/checklists/*.md memory/*.md; do
  [ -f "$f" ] || continue
  [ "$(head -1 "$f")" = '---' ] || continue
  head -30 "$f" | awk 'NR>1 && /^---$/ {found=1; exit} END {exit !found}' \
    || fail "$f: opens with \`---\` but no closing \`---\` within first 30 lines"
done

echo "[6/25] skill templates and reference installs agree"
# Rules 3 and 4 check each side in isolation; neither compares them. Factored into
# its own script so tests/fixtures/skill-template-sync/ can drive it against seeded
# drift — a run over this repo finds nothing, which is also what a broken check
# looks like.
#
# Hence the two guards below, and they are the point of this block rather than
# defensive garnish. `done < <(cmd)` discards the command's exit status entirely,
# so the first draft of this rule printed "All lint checks passed" and exited 0
# with the checker deleted, renamed, or exiting 3. Empty stdout from a checker
# that never ran is byte-identical to a clean result — the same trap the fixture
# for this rule was hardened against, reintroduced one file away in the path that
# actually gates commits.
sync_out=$(mktemp); sync_err=$(mktemp)
bash tests/lint/skill-sync.sh templates .claude/skills >"$sync_out" 2>"$sync_err"; sync_rc=$?
cat "$sync_err"
sync_pairs=$(sed -n 's/^ *\([0-9]\{1,\}\) template\/install pair(s) compared.*/\1/p' "$sync_err")
if [ $sync_rc -gt 1 ]; then
  fail "rule 6 checker could not run (exit $sync_rc) — this rule checked nothing"
elif [ -z "$sync_pairs" ]; then
  fail "rule 6 checker produced no coverage line — this rule checked nothing"
elif [ "$sync_pairs" -eq 0 ]; then
  # The coverage line alone is not enough: a checker that runs fine against an
  # empty or renamed .claude/skills/ reports "0 pair(s) compared" and exits 0,
  # which is the same green as five clean pairs. Rule 4 does not fire either —
  # its glob simply finds nothing to iterate.
  fail "rule 6 compared 0 template/install pairs — .claude/skills/ is empty or misnamed"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$sync_out"
fi
rm -f "$sync_out" "$sync_err"

echo "[7/25] a skill that provisions a canonical row must quote it"
# Factored out for the same reason rule 6 is: the check needs a fixture with
# seeded true positives, and tests/lint/README.md's own "adding a rule" checklist
# says so. The first draft of this rule was inline, had no fixture, and shipped a
# changelog claim ("seeded against three defects") that nobody could re-run.
pq_out=$(mktemp); pq_err=$(mktemp)
bash tests/lint/provision-quote.sh . >"$pq_out" 2>"$pq_err"; pq_rc=$?
cat "$pq_err"
if [ $pq_rc -gt 1 ]; then
  fail "rule 7 checker could not run (exit $pq_rc) — this rule checked nothing"
elif ! grep -q 'provisioning section(s) checked\|no canonical row\|ambiguous' "$pq_err"; then
  fail "rule 7 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$pq_out"
fi
rm -f "$pq_out" "$pq_err"

echo "[8/25] adopter-facing templates have not grown"
# The surface nobody measured. curate.md went 11,358 -> 37,971 bytes across
# eight releases, more than half of it in one session, and the framework had no
# instrument that would have said so. A ratchet rather than a budget: no
# threshold is invented, growth fails, and shrinkage fails until it is locked in
# (a note while a CHANGELOG.md candidate is open: lock at release, after review).
sz_out=$(mktemp); sz_err=$(mktemp)
bash tests/lint/size-ratchet.sh . >"$sz_out" 2>"$sz_err"; sz_rc=$?
cat "$sz_err"
if [ $sz_rc -gt 1 ]; then
  fail "rule 8 checker could not run (exit $sz_rc) — this rule measured nothing"
elif ! grep -q 'template(s) measured' "$sz_err"; then
  fail "rule 8 checker produced no measurement line — this rule measured nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$sz_out"
fi
rm -f "$sz_out" "$sz_err"

# Single-quoted deliberately: in double quotes bash expands the very thing this
# rule forbids. The first draft died on `$9: unbound variable` under set -u —
# and printed NOTHING, because the expansion fails before echo emits anything.
# (`$0` had already expanded to the script path.)
echo '[9/25] no bare $0-$9 in a skill body'
# The one class no runtime check in this repo can reach. Skill ARGUMENTS are
# substituted into the skill BODY between the file and the model, so a bare
# `$0` in an embedded awk program ships as the first argument word: #77, where
# review-changes' Step 1.5 examined nothing and printed what a clean run prints,
# and curate's verify runner EXECUTED mangled commands. Rule 6 could not see it
# (both copies carried the same `$0` and agreed) and no fixture could (all of
# them extract the program and run it directly, with substitution nowhere on the
# path). Lexical is the only instrument available. Fixture at
# tests/fixtures/dollar-digit/.
dd_out=$(mktemp); dd_err=$(mktemp)
bash tests/lint/dollar-digit.sh . >"$dd_out" 2>"$dd_err"; dd_rc=$?
cat "$dd_err"
if [ $dd_rc -gt 1 ]; then
  fail "rule 9 checker could not run (exit $dd_rc) — this rule scanned nothing"
elif ! grep -q 'skill body(ies) scanned' "$dd_err"; then
  fail "rule 9 checker produced no coverage line — this rule scanned nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$dd_out"
fi
rm -f "$dd_out" "$dd_err"

echo '[10/25] no ablation that cannot kill anything'
# The narrowest of the three shapes reviews keep re-finding, and the only one
# that is decidable lexically. Two forms: a mutation whose replacement equals its
# target modulo whitespace, and an ablation declaring an empty kill set. Both
# apply cleanly, both report as passing guards, both constrain nothing.
# Scope is a floor, not a ceiling — a mutation that changes something real which
# no assertion measures needs the mutant RUN, not a lexer. Fixture at
# tests/fixtures/vacuous-guard/.
vg_out=$(mktemp); vg_err=$(mktemp)
bash tests/lint/vacuous-guard.sh . >"$vg_out" 2>"$vg_err"; vg_rc=$?
cat "$vg_err"
if [ $vg_rc -gt 1 ]; then
  fail "rule 10 checker could not run (exit $vg_rc) — this rule scanned nothing"
elif ! grep -q 'shell file(s) under tests/ scanned' "$vg_err"; then
  fail "rule 10 checker produced no coverage line — this rule scanned nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$vg_out"
fi
rm -f "$vg_out" "$vg_err"

echo '[11/25] no fenced bash block that an adopter copies fails to parse'
# Rule 11 — #105. `templates/review-changes.md`'s Step 1.5 block carried an ASCII
# apostrophe inside a single-quoted awk program; the apostrophe closed it and the
# block was a shell syntax error for eight releases. Nothing here could see it:
# rule 6 compares two copies carrying the SAME apostrophe, so they agree; the
# ratchet counts bytes; and every internal run transcribed the awk into a fresh
# heredoc instead of copying the shipped block, which is exactly why it worked
# for the maintainer and for no adopter. A block that cannot parse by design must
# say so on its first line — the exemption is declared, not guessed, because a
# draft that guessed exempted curate's extractor. Fixture at
# tests/fixtures/block-parses/.
bp_out=$(mktemp); bp_err=$(mktemp)
bash tests/lint/block-parses.sh . >"$bp_out" 2>"$bp_err"; bp_rc=$?
cat "$bp_err"
if [ $bp_rc -gt 1 ]; then
  fail "rule 11 checker could not run (exit $bp_rc) — this rule parsed nothing"
elif ! grep -q 'fenced bash block(s) parsed' "$bp_err"; then
  fail "rule 11 checker produced no coverage line — this rule parsed nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$bp_out"
fi
rm -f "$bp_out" "$bp_err"

echo "[12/25] no private project name in a tracked file"
# ⚠️ SKIPPED IS NOT A PASS, and here it is the common case: the name list cannot
# be tracked without publishing exactly what it protects, so it lives outside the
# repo and an absent list means this rule checked NOTHING. That is reported as a
# skip and counted as not-run, never folded into "All lint checks passed" — the
# distinction #33 and rule 6 both exist to preserve.
pn_out=$(mktemp); pn_err=$(mktemp)
bash tests/lint/private-names.sh . >"$pn_out" 2>"$pn_err"; pn_rc=$?
cat "$pn_err"
if [ $pn_rc -eq 2 ]; then
  SKIPPED=$((SKIPPED + 1))
elif [ $pn_rc -gt 2 ]; then
  fail "rule 12 checker could not run (exit $pn_rc) — this rule checked nothing"
elif ! grep -q 'name(s) checked against' "$pn_err"; then
  fail "rule 12 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$pn_out"
  # The commits a PR would add (#247): their messages go public with the branch.
  if git rev-parse --verify --quiet origin/master >/dev/null; then
    bash tests/lint/private-names.sh --commits origin/master..HEAD >"$pn_out" 2>"$pn_err"; pn_rc=$?
    grep -F 'name(s) checked against' "$pn_err"
    if [ $pn_rc -ge 2 ] || ! grep -q 'name(s) checked against' "$pn_err"; then
      fail "rule 12 could not check commit messages (exit $pn_rc): $(head -1 "$pn_err")"
    else
      while IFS= read -r line; do [ -n "$line" ] && fail "$line (origin/master..HEAD)"; done < "$pn_out"
    fi
  else
    echo "      commit messages NOT checked: no origin/master to compare against"
  fi
fi
rm -f "$pn_out" "$pn_err"

echo "[13/25] no maintainer-only path referenced from an adopter-installed surface"
# Rule 13 — #139, promoted from a review finding per #127. `docs/rationale/`
# holds THIS repo's litigation about its own skills; no template tells an adopter
# to create it, so a skill body pointing there is dead on every install. v1.37.0
# shipped five such pointers, v1.38.0 removed all five, and a change made HOURS
# later re-created one in the same two files — found by a review round, which is
# the cost this rule exists to stop paying. ⚠️ The denylist is ONE entry and
# deliberately so: `CHANGELOG.md` (17 hits), `tests/lint/run.sh` and
# `tests/fixtures/` are all legitimate on that surface, measured. Fixture at
# tests/fixtures/maintainer-path/.
mp_out=$(mktemp); mp_err=$(mktemp)
bash tests/lint/maintainer-path.sh . >"$mp_out" 2>"$mp_err"; mp_rc=$?
cat "$mp_err"
if [ $mp_rc -gt 1 ]; then
  fail "rule 13 checker could not run (exit $mp_rc) — this rule scanned nothing"
elif ! grep -q 'adopter-installed file(s) scanned' "$mp_err"; then
  fail "rule 13 checker produced no coverage line — this rule scanned nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$mp_out"
fi
rm -f "$mp_out" "$mp_err"

echo "[14/25] review-changes Step 1.5 finds nothing in this repo's own markdown"
# Rule 14 — audited 2026-09-14. The check already shipped and already worked;
# what it was not doing is RUNNING. `.claude/review-profile.md` carried a
# corruptible two-glob bold span through four consecutive commits that touched
# it (`eea6530`..`1c443eb`, measured per revision), while Step 1.5 claims to run
# on every changed markdown file at every tier.
# ⚠️ It also reaches what the skill cannot: every term of Step 1.5's own file
# list is git-sourced, so the gitignored markdown under memory/ is invisible to
# it — the layer whose wide tables are the step's stated motivation. In CI that
# half of the population is empty, so a green CI run is WEAKER than a green
# local one; the coverage line reports the two counts separately.
# Exemptions are content-keyed, counted, and reported, and a stale one FAILS —
# see the checker. Fixture at tests/fixtures/step15-corpus/.
s15_out=$(mktemp); s15_err=$(mktemp)
# `env -u`: $STEP15_EXEMPTIONS exists so the FIXTURE can seed a run with no
# exemptions, and nothing else scoped it — exporting it to a file of one throwaway
# entry made this rule pass with the shipped allowlist wholly replaced, at rc 0.
# Rule 12's env var can only SUPPLY a population; this one could subtract every
# check, which is the "blanket skip" the runner's guarantee forbids.
env -u STEP15_EXEMPTIONS bash tests/lint/step15-corpus.sh . >"$s15_out" 2>"$s15_err"; s15_rc=$?
cat "$s15_err"
if [ $s15_rc -gt 1 ]; then
  fail "rule 14 checker could not run (exit $s15_rc) — this rule scanned nothing"
elif ! grep -q 'markdown file(s) found' "$s15_err"; then
  fail "rule 14 checker produced no coverage line — this rule scanned nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$s15_out"
fi
rm -f "$s15_out" "$s15_err"

echo "[15/25] the session-start set only ratchets down"
# Rule 15 — rule 8's mechanism pointed at the surface nobody was charging.
# `audit-context`'s 40,000 is where Claude Code WARNS, not a budget anyone chose,
# and it declines to prescribe a character count for the index at all. So: no
# threshold invented here either — both numbers are ratchets.
# ⚠️ memory/MEMORY.md is gitignored, so CI has half the population. The checker
# SKIPS rather than measuring the remaining half, which would read as a large
# shrink. A skip is counted, never folded into a pass. An unlocked shrink is a
# NOTE on stderr (shown below), locked at session end.
al_out=$(mktemp); al_err=$(mktemp)
bash tests/lint/autoload-ratchet.sh . >"$al_out" 2>"$al_err"; al_rc=$?
cat "$al_err"
if [ $al_rc -gt 1 ]; then
  fail "rule 15 checker could not run (exit $al_rc) — this rule measured nothing"
elif grep -q '^SKIPPED:' "$al_err"; then
  SKIPPED=$((SKIPPED + 1))
elif ! grep -q 'auto-loaded file(s) measured' "$al_err"; then
  fail "rule 15 checker produced no coverage line — this rule measured nothing"
else
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < "$al_out"
fi
rm -f "$al_out" "$al_err"

echo "[16/25] a skill template's SAVE AS agrees with how the skill is installed"
# Rule 16 — #184, promoted from a review finding per #127. A template copied
# verbatim to a SKILL.md path carries its frontmatter inside a comment, so the
# skill REGISTERS AS NOTHING — it fails by doing nothing. Three review rounds were
# needed to stop finding instances. ⚠️ No other rule reaches it: rule 3 checks only
# that the keys exist, rule 6 excludes the SAVE AS block by construction, so both
# copies agree while contradicting five other surfaces. The scope half is DERIVED
# from GLOBAL_SKILLS in the installer, never listed here.
# Fixture at tests/fixtures/save-as-header/.
sa_out=$(mktemp); sa_err=$(mktemp)
bash tests/lint/save-as-header.sh . >"$sa_out" 2>"$sa_err"; sa_rc=$?
cat "$sa_err"
if [ $sa_rc -gt 1 ]; then
  fail "rule 16 checker could not run (exit $sa_rc) — this rule checked nothing"
elif ! grep -q 'skill template(s) checked' "$sa_err"; then
  fail "rule 16 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$sa_out"
fi
rm -f "$sa_out" "$sa_err"

echo "[17/25] no shell option welded to a comment"
# Rule 17 — #160, promoted from a review finding. `#` opens a comment only at a
# word start, so `set -u# why` passes `-u#` as an option, errors at rc 2, and
# NEVER APPLIES the option. ⚠️ `bash -n` PASSES on it — measured — so #160's
# proposed bash -n sweep does not cover this; they are complementary. Found
# originally by a review lens with five instruments green, which is the most
# expensive way there is to find a typo. Fixture at tests/fixtures/opt-comment/.
oc_out=$(mktemp); oc_err=$(mktemp)
bash tests/lint/opt-comment.sh . >"$oc_out" 2>"$oc_err"; oc_rc=$?
cat "$oc_err"
if [ $oc_rc -gt 1 ]; then
  fail "rule 17 checker could not run (exit $oc_rc) — this rule scanned nothing"
elif ! grep -q 'file(s) found' "$oc_err"; then
  fail "rule 17 checker produced no coverage line — this rule scanned nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$oc_out"
fi
rm -f "$oc_out" "$oc_err"

echo "[18/25] every release tag has a dated CHANGELOG.md block"
# Rule 18 — #197. v1.45.1 was tagged and pushed with its block still reading
# "(candidate, unreleased)"; three checks agreed it was released because each read
# the tag, none the heading adopters read. SKIPS where no release tag exists (CI
# fetches none). Fixture at tests/fixtures/released-heading/.
rh_out=$(mktemp); rh_err=$(mktemp)
bash tests/lint/released-heading.sh . >"$rh_out" 2>"$rh_err"; rh_rc=$?
cat "$rh_err"
if [ $rh_rc -eq 3 ]; then
  SKIPPED=$((SKIPPED + 1))
elif [ $rh_rc -gt 1 ]; then
  fail "rule 18 checker could not run (exit $rh_rc) — this rule checked nothing"
elif ! grep -q 'release tag(s) checked' "$rh_err"; then
  fail "rule 18 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$rh_out"
fi
rm -f "$rh_out" "$rh_err"

echo "[19/25] a release that grows the adopter-facing surface says so"
# Rule 19 — H-022. Rule 8's budget can always be raised, so it never limited
# growth. When the top CHANGELOG.md block is dated, templates/ is compared with
# the previous release tag, and growth must be stated in that block as
# "Adopter-facing size: +N bytes". SKIPS where no release tag exists (CI).
# Fixture at tests/fixtures/release-growth/.
rg_out=$(mktemp); rg_err=$(mktemp)
bash tests/lint/release-growth.sh . >"$rg_out" 2>"$rg_err"; rg_rc=$?
cat "$rg_err"
if [ $rg_rc -eq 3 ]; then
  SKIPPED=$((SKIPPED + 1))
elif [ $rg_rc -gt 1 ]; then
  fail "rule 19 checker could not run (exit $rg_rc) — this rule checked nothing"
elif ! grep -qE 'release-growth: (top block|v[0-9])' "$rg_err"; then
  fail "rule 19 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$rg_out"
fi
rm -f "$rg_out" "$rg_err"

echo "[20/25] every shell file under tests/ and scripts/ parses"
# Rule 20 — #160. Rule 11 parses the fenced bash adopters copy; nothing parsed the
# fixtures and scripts, where two of #160's four quoting breaks landed. A fixture
# that does not parse still runs every line above the break and reads like a
# sensitivity failure. Parses only; see the checker header for what that misses.
# Fixture at tests/fixtures/shell-parse/.
sp_out=$(mktemp); sp_err=$(mktemp)
bash tests/lint/shell-parse.sh . >"$sp_out" 2>"$sp_err"; sp_rc=$?
cat "$sp_err"
if [ $sp_rc -gt 1 ]; then
  fail "rule 20 checker could not run (exit $sp_rc) — this rule checked nothing"
elif ! grep -q 'file(s) found' "$sp_err"; then
  fail "rule 20 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$sp_out"
fi
rm -f "$sp_out" "$sp_err"

echo "[21/25] scaffolding templates carry the release they ship in"
# Rule 21 — #171. The v1.41.0 tag shipped templates stamped v1.40.0, and
# templates/release.md Step 5 had named that class in prose. Checks the stamps
# against a dated top CHANGELOG.md block (runs in CI), else the highest reachable
# tag, and the tag's own templates via git show. SKIPS with a candidate block and
# no tags. Fixture at tests/fixtures/template-stamp/.
ts_out=$(mktemp); ts_err=$(mktemp)
bash tests/lint/template-stamp.sh . >"$ts_out" 2>"$ts_err"; ts_rc=$?
cat "$ts_err"
if [ $ts_rc -eq 3 ]; then
  SKIPPED=$((SKIPPED + 1))
elif [ $ts_rc -gt 1 ]; then
  fail "rule 21 checker could not run (exit $ts_rc) — this rule checked nothing"
elif ! grep -q 'checked against' "$ts_err"; then
  fail "rule 21 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$ts_out"
fi
rm -f "$ts_out" "$ts_err"

echo "[22/25] install paths on GUIDE.md, templates/README.md and adopt.md agree with the installer"
# Rule 22 — #195. Rule 16 binds each template's SAVE AS header; these three
# surfaces carry further hand-maintained copies of the same scope fact, and #184
# began in GUIDE.md. Reads prefixed install paths only; see the checker header.
# Fixture at tests/fixtures/scope-surfaces/.
ss_out=$(mktemp); ss_err=$(mktemp)
bash tests/lint/scope-surfaces.sh . >"$ss_out" 2>"$ss_err"; ss_rc=$?
cat "$ss_err"
if [ $ss_rc -gt 1 ]; then
  fail "rule 22 checker could not run (exit $ss_rc) — this rule checked nothing"
elif ! grep -q 'install path(s) found' "$ss_err"; then
  fail "rule 22 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$ss_out"
fi
rm -f "$ss_out" "$ss_err"

echo "[23/25] a verification rating is the floor of its steps"
# Rule 23 — #168. A source whose step table records PARTIAL, NEEDS WORK or FAIL
# was rated VERIFIED, and its claims ESTABLISHED, for five months. Reads
# docs/vv/verification-log.md and joins docs/vv/claims/claim_registry.md by claim
# ID. Fixture at tests/fixtures/rating-floor/.
rf_out=$(mktemp); rf_err=$(mktemp)
bash tests/lint/rating-floor.sh . >"$rf_out" 2>"$rf_err"; rf_rc=$?
cat "$rf_err"
if [ $rf_rc -gt 1 ]; then
  fail "rule 23 checker could not run (exit $rf_rc) — this rule checked nothing"
elif ! grep -q 'source block(s)' "$rf_err"; then
  fail "rule 23 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$rf_out"
fi
rm -f "$rf_out" "$rf_err"

echo "[24/25] a fetched script is checked before it is used"
# Rule 24 — #268. An HTTP 200 with an empty or cut-off body runs as a short script
# and exits 0. Fixture at tests/fixtures/fetch-validates/.
fv_out=$(mktemp); fv_err=$(mktemp)
bash tests/lint/fetch-validates.sh . >"$fv_out" 2>"$fv_err"; fv_rc=$?
cat "$fv_err"
if [ $fv_rc -gt 1 ]; then
  fail "rule 24 checker could not run (exit $fv_rc) — this rule checked nothing"
elif ! grep -q 'script fetch(es)' "$fv_err"; then
  fail "rule 24 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$fv_out"
fi
rm -f "$fv_out" "$fv_err"

echo "[25/25] a memory line is re-read when a file it rests on changes"
# Rule 25 — work item dependency-staleness. A line marked
# <!-- rests-on YYYY-MM-DD: path ... --> fails when a named file changed on a
# later day, is dirty, or is gone. It reads memory/ only, so it SKIPS in CI.
# It flags; a person or agent judges the line and moves its date.
# Fixture at tests/fixtures/rests-on/.
ro_out=$(mktemp); ro_err=$(mktemp)
bash tests/lint/rests-on.sh . >"$ro_out" 2>"$ro_err"; ro_rc=$?
cat "$ro_err"
if [ $ro_rc -eq 3 ]; then
  SKIPPED=$((SKIPPED + 1))
elif [ $ro_rc -gt 1 ]; then
  fail "rule 25 checker could not run (exit $ro_rc) — this rule checked nothing"
elif ! grep -q 'marker(s) in' "$ro_err"; then
  fail "rule 25 checker produced no coverage line — this rule checked nothing"
else
  while IFS= read -r line; do [ -n "$line" ] && fail "$line"; done < "$ro_out"
fi
rm -f "$ro_out" "$ro_err"

echo
if [ "${SKIPPED:-0}" -gt 0 ]; then
  echo "${SKIPPED} rule(s) SKIPPED — see above. A skipped rule is not a passed rule."
fi
if [ $ISSUES -eq 0 ]; then
  echo "All lint checks passed."
  exit 0
else
  echo "$ISSUES issue(s) found."
  exit 1
fi
