#!/usr/bin/env bash
# Run every sensitivity fixture under tests/fixtures/ and report one summary.
#
# CLAUDE.md's "How to Work Here" listed thirteen `bash tests/fixtures/*/run.sh`
# invocations by hand, which is a list that goes stale and a choice the runner
# makes about which of them to bother with. This enumerates the directory instead,
# so a fixture added tomorrow is run tonight without anyone remembering it.
#
# FOUR THINGS IT REFUSES TO DO SILENTLY (#115):
#   1. Report a pass over an empty OR GUTTED population. No fixture directories is
#      exit 2; fewer than MIN_GATES executed is a failure. Refusing only the empty
#      case was the pre-#115 rule-2 silence rebuilt in the file written to close it:
#      deleting 9 of 13 suites printed "4 of 5 … 0 failed. All fixture suites passed."
#   1b. Report a pass for a suite that exited 0 having printed nothing.
#   2. Skip a directory it cannot run. A fixture without run.sh is a FAILURE
#      unless it is DECLARED below, the same "declared, not guessed" rule lint
#      rule 11 uses for unparseable blocks.
#   3. Stop at the first failure. Every suite runs; one red fixture must not hide
#      the state of the others.
#
# It does NOT stop on the first failure and it does NOT parallelise: the whole
# set is 2m12s wall clock measured, dominated by verify-runner (112s), and the
# ordering keeps the log readable.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2

# Declared non-gates. A directory listed here is expected to have no run.sh.
# review-bench SCORES a review configuration against seeded defects; it has no
# pass/fail by design, and CLAUDE.md says so. Wiring it in as a gate would turn a
# measurement into a threshold nobody chose.
NOT_A_GATE=" review-bench "

# A floor, not a target: suites are only ever added, so this rises and never falls
# without a deliberate edit. Lower it only when a suite is deleted on purpose, and
# say why in the same commit.
MIN_GATES=30   # 29 -> 30: rests-on/ (rule 25).
               # PREVIOUSLY 28 -> 29: fetch-validates/ (rule 24).
               # PREVIOUSLY 26 -> 28: autoload-size/ (curate Step 0 sub-step 6's script), and one
               # earlier suite the floor had not caught up with.
               # PREVIOUSLY 25 -> 26: gotcha-headers/ (curate Step 0 sub-step 2's extractor).
               # PREVIOUSLY 24 -> 25: drift-handoff/, the first cross-step suite (#113).
               # PREVIOUSLY 18 -> 24: the floor had fallen behind the 20 gating suites; shell-parse/,
               # template-stamp/, scope-surfaces/ and rating-floor/ (rules 20-23) make 24. PREVIOUSLY 16 -> 18: save-as-header/ and opt-comment/
               # added (lint rules 16 and 17, the first two Mechanized rows to go live).
               # PREVIOUSLY 15 -> 16: tests/fixtures/autoload-ratchet/ added (lint rule 15).
               # PREVIOUSLY 14 -> 15: tests/fixtures/step15-corpus/ added (lint rule 14). Left at 14,
               # the floor tolerated one suite silently disappearing, and the likeliest
               # one is the newest.
               # PREVIOUSLY: 15 -> 14 gating suites in v1.45.0: tests/fixtures/dead-reference/ was
               # deleted because curate Step 0.1, the only thing it tested, was retired.
               # A suite deleted on purpose, said here in the same change, per the header.

total=0; ran=0; failed=0; declared=0
FAILED_NAMES=""
printf '%-26s %6s %5s  %s\n' "FIXTURE" "RESULT" "SECS" "LAST LINE"
printf -- '---------------------------------------------------------------------------\n'
for d in tests/fixtures/*/; do
  [ -d "$d" ] || continue
  n=$(basename "$d")
  total=$((total + 1))
  if [ ! -f "$d/run.sh" ]; then
    case "$NOT_A_GATE" in
      *" $n "*) declared=$((declared + 1))
                printf '%-26s %6s %5s  %s\n' "$n" "n/a" "-" "declared not a gate — scores, does not assert" ;;
      *) failed=$((failed + 1)); FAILED_NAMES="$FAILED_NAMES $n"
         printf '%-26s %6s %5s  %s\n' "$n" "FAIL" "-" "no run.sh and not declared in NOT_A_GATE" ;;
    esac
    continue
  fi
  s=$SECONDS
  out=$(bash "$d/run.sh" 2>&1); rc=$?
  el=$((SECONDS - s)); ran=$((ran + 1))
  last=$(printf '%s' "$out" | grep -v '^[[:space:]]*$' | tail -1)
  if [ "$rc" -eq 0 ] && [ -z "$last" ]; then
    # A suite that exits 0 having printed nothing asserted nothing — the same
    # silence rule 12 refuses. Verified: a zero-byte run.sh otherwise reports `ok`.
    failed=$((failed + 1)); FAILED_NAMES="$FAILED_NAMES $n"
    printf '%-26s %6s %5s  %s\n' "$n" "FAIL" "$el" "exited 0 with no output — it asserted nothing"
  elif [ "$rc" -eq 0 ]; then
    printf '%-26s %6s %5s  %s\n' "$n" "ok" "$el" "$last"
  else
    failed=$((failed + 1)); FAILED_NAMES="$FAILED_NAMES $n"
    printf '%-26s %6s %5s  %s\n' "$n" "FAIL" "$el" "$last"
    printf '%s\n' "$out" | sed 's/^/    | /'
  fi
done

echo
if [ "$total" -eq 0 ]; then
  echo "NO FIXTURE DIRECTORIES FOUND under tests/fixtures/ — this run measured nothing."
  exit 2
fi
echo "$ran of $total fixture suite(s) executed; $declared declared not-a-gate; $failed failed."
if [ "$ran" -lt "$MIN_GATES" ]; then
  echo "ONLY $ran GATING SUITE(S) RAN, $MIN_GATES expected — the population has been gutted, not passed."
  exit 1
fi
if [ "$failed" -ne 0 ]; then
  echo "FAILED:$FAILED_NAMES"
  exit 1
fi
echo "All fixture suites passed."
