#!/usr/bin/env bash
# EXP-010 model calls. exp010.py builds each prompt and checks each reply;
# this script only launches the calls, closed-book, per prompts.md "Launch condition".
#
#   run.sh <t> writer               step 2: probe writer, then `exp010.py probes`; one re-ask
#   run.sh <t> summaries <dir>      step 3: one summary per <dir>/<arm>.txt vendor prompt; one retry
#   run.sh <t> readers              step 5: 3 readers per arm (after `exp010.py arms`)
#   run.sh <t> readers2             step 5: the second reader, 1 per arm (transcript 1 only)
#   run.sh <t> grade                step 6: `exp010.py pool`, one grader call per batch, verdicts-NN.json
#
# Every call appends a line to <t>/calls.tsv: label, model, stop_reason, cost, tokens in, tokens out.
# Finished outputs are skipped, so an interrupted step can be run again. When a stop rule fires the
# script writes <t>/STOP and exits 1; after that every step and every exp010.py command refuses <t>.
# A call that errors counts like a reply of the wrong shape: asked again once, then the stop.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
py() { python3 -I "$here/exp010.py" "$@"; }
t=$(cd "$1" && pwd) || exit 2
step=${2:-}
[ -e "$t/STOP" ] && { echo "run.sh: $t/STOP exists ($(cat "$t/STOP")): this transcript is finished" >&2; exit 1; }
stop() { echo "$1" > "$t/STOP"; printf '%s\t%s\n' "$(basename "$t")" "$1" >> "$t/../stops.tsv"; echo "run.sh: $1: STOP" >&2; exit 1; }
OPUS=claude-opus-5-5; SONNET=claude-sonnet-5-5
JOBS=${EXP010_JOBS:-4}; [ "$JOBS" -ge 1 ] 2>/dev/null || JOBS=4

# call <label> <model> <prompt-file> <out.txt> [max-output-tokens]
call() {
  local label=$1 model=$2 prompt=$3 out=$4 max=${5:-} dir
  dir=$(mktemp -d) || return 1
  if git -C "$dir" rev-parse --show-toplevel >/dev/null 2>&1; then echo "run.sh: $dir is inside a repo" >&2; return 1; fi
  ( cd "$dir" && ${max:+env CLAUDE_CODE_MAX_OUTPUT_TOKENS=$max} claude -p --tools "" --setting-sources "" \
      --strict-mcp-config --no-session-persistence --model "$model" \
      --system-prompt "You are a careful assistant." --output-format json < "$prompt" > "$out.raw.json" )
  rmdir "$dir" 2>/dev/null
  python3 -I - "$out.raw.json" "$out" "$label" "$model" "$t/calls.tsv" <<'EOF'
import json, sys
raw, out, label, model, log = sys.argv[1:]
try:
    d = json.load(open(raw))
except ValueError:
    open(log, 'a').write(f'{label}\t{model}\tnot-json\t\t\t\n')
    sys.exit(f'{label}: reply is not JSON')
u = d.get('usage') or {}
tin = sum(u.get(k, 0) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
for path in (log, log.replace('/calls.tsv', '/../calls.tsv')):   # the run-level copy outlives a t directory
  with open(path, 'a') as f:
    f.write('\t'.join(str(x) for x in (label, model, d.get('stop_reason'), d.get('total_cost_usd'), tin, u.get('output_tokens'))) + '\n')
if d.get('is_error') or d.get('stop_reason') == 'max_tokens' or not str(d.get('result', '')).strip():
    sys.exit(f'{label}: call failed or returned nothing')
open(out, 'w').write(d['result'])
EOF
}

case "$step" in
writer)
  py has "$t" probes && exit 0
  while :; do   # exp010.py counts the asks per transcript: one ask and one re-ask, across re-runs
    py prompt-writer "$t" "$here/prompts.md" > "$t/prompt-writer.txt"; rc=$?
    if [ "$rc" = 4 ]; then   # both asks are spent: a reply already on disk still gets its check
      [ -s "$t/probes.reply.txt" ] && py json "$t/probes.reply.txt" "$t/probes.json" && py probes "$t" && exit 0
      stop "the probe writer errored or failed the split checks twice"
    fi
    [ "$rc" = 0 ] || exit 2
    call "writer" "$OPUS" "$t/prompt-writer.txt" "$t/probes.reply.txt" \
      && py json "$t/probes.reply.txt" "$t/probes.json" && py probes "$t" && exit 0
  done ;;
summaries)
  src=${3:?vendor prompt directory}
  mkdir -p "$t/summaries" "$t/prompts-summary"
  for arm in claude codex mistral gemini claude-noverbatim; do
    [ -s "$t/summaries/$arm.txt" ] && continue
    py prompt-summary "$t" "$src/$arm.txt" > "$t/prompts-summary/$arm.txt" || exit 2
    call "summary-$arm-1" "$SONNET" "$t/prompts-summary/$arm.txt" "$t/summaries/$arm.txt" 16000 \
      || call "summary-$arm-2" "$SONNET" "$t/prompts-summary/$arm.txt" "$t/summaries/$arm.txt" 16000 \
      || stop "summarizer $arm failed twice"
  done ;;
readers|readers2)
  if [ "$step" = readers ]; then model=$SONNET; sub=answers; ks="1 2 3"
  else model=$OPUS; sub=answers2; ks=1
    [ "$(basename "$t")" = t1 ] || { echo "run.sh: the second reader runs on t1 only" >&2; exit 2; }
  fi
  py has "$t" pool && { echo "run.sh: the pool is built; no reader runs after that" >&2; exit 2; }
  mkdir -p "$t/prompts-reader"
  one() {  # CHOICE: a reader reply that does not answer every probe id is asked again once
    local arm=$1 k=$2 o="$t/$sub/$1/run-$2"
    for try in 1 2; do
      call "$sub-$arm-$k-$try" "$model" "$t/prompts-reader/$arm.txt" "$o.txt" && py answers "$t" "$o.txt" "$o.json" && return 0
    done
    return 1
  }
  n=0; want=()
  for f in "$t"/arms/*.txt; do
    arm=$(basename "$f" .txt)
    py prompt-reader "$t" "$arm" "$here/prompts.md" > "$t/prompts-reader/$arm.txt" || exit 2
    mkdir -p "$t/$sub/$arm"
    for k in $ks; do
      want+=("$t/$sub/$arm/run-$k.json")
      [ -s "$t/$sub/$arm/run-$k.json" ] && continue
      one "$arm" "$k" &
      n=$((n + 1)); [ $((n % JOBS)) -eq 0 ] && wait
    done
  done
  wait
  for f in "${want[@]}"; do [ -s "$f" ] || stop "a reader failed twice ($(basename "$(dirname "$f")"))"; done ;;
grade)
  py has "$t" pool || py pool "$t" || exit 2
  mkdir -p "$t/grader"
  for p in "$t"/pool-[0-9]*.json; do
    nn=$(basename "$p" .json); nn=${nn#pool-}
    py has "$t" "verdicts.$nn" && continue
    py prompt-grader "$t" "$nn" "$here/prompts.md" > "$t/grader/prompt-$nn.txt" || exit 2
    ok=0   # a reply already on disk (the step was killed before checking it) is checked, not re-asked
    [ -s "$t/grader/reply-$nn.txt" ] && py verdicts "$t" "$nn" "$t/grader/reply-$nn.txt" 2>/dev/null && continue
    for try in 1 2; do
      call "grader-$nn-$try" "$OPUS" "$t/grader/prompt-$nn.txt" "$t/grader/reply-$nn.txt" \
        && py verdicts "$t" "$nn" "$t/grader/reply-$nn.txt" && { ok=1; break; }
    done
    [ "$ok" = 1 ] || stop "grader batch $nn failed twice"
  done ;;
*) sed -n '2,12p' "$0" >&2; exit 2 ;;
esac
