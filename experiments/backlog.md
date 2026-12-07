# Experiment backlog

Pre-committed methods. A section is frozen from the commit that pins it; a changed design is a
new section (EXP-NNN + 1), never an edit. See `README.md`.

## EXP-001: what does grep keep re-finding?

**Hypothesis**: H-032 in the maintainer's hypothesis log.
**Decision it feeds**: whether "write down only what search can't find" is a rule this
framework can state with evidence, and whether a controlled run (phase 2) is worth its spend.
**Spend**: $0 metered. Phase 1 parses existing transcripts; no model calls.

### What was seen before freezing

The transcript schema, the number of transcript files per project directory, and (from a
pre-freeze review, 2026-10-21) counts by tool name and of duplicated lines: about 44k `Bash`
calls against 2 `Grep` and 0 `Glob`; subagent files in `<project>/<session>/subagents/`;
441 message uuids in more than one file; 98 compaction markers; `cwd` varying inside 19 project
directories. No pattern, command text or result was read.

### Population

- Main sessions: `~/.claude/projects/*/*.jsonl`. Subagents: `~/.claude/projects/*/*/subagents/*.jsonl`,
  attributed to the parent `sessionId`. Only files with mtime before the pinning commit.
- Every tool call is deduplicated on `tool_use_id` (resumed and forked sessions copy history).
- A **repo** is the git toplevel of the call's `cwd`, with worktrees mapped to their main repo;
  a `cwd` outside any git repo is dropped. Repos with fewer than 5 sessions are dropped.
- The repo holding over half of all sessions is reported **separately** and left out of the
  pooled figures. Expected pooled population: about 300 main-session files. The headline uses
  main sessions; subagent figures are reported beside it.

### Instrument

A **search event** is a `Bash` call containing `grep`, `rg`, `git grep` or `find`, or a `Grep`/`Glob`
call. Bash commands are split on `&&`, `;`, `||` and `|`; each segment is parsed, after skipping
a leading `cd <dir>`, `git -C <dir>` and `xargs`. One segment that searches is one event.
**Unparsed**: Bash calls that contain one of those words but yield no event. Their share is
reported; above 10% the run is stopped as an instrument failure.

The **key** is the search term plus the path searched, normalized: lowercased, quotes stripped,
flags dropped **together with their values** (for grep/rg: `-A -B -C -m -e -f --glob --type
--max-count`; for find: every predicate except `-name`/`-iname`/`-path`, whose value is the term),
path made relative to the repo root. An event with **no term** (a bare `find .`, a `Glob` with only
a wildcard) is excluded from the key space and counted as excluded.

A **repeat** is an occurrence of a key in a session **after the first session** that used it, in
the same repo. The first occurrence is never a repeat. Repeats inside one session are counted
separately and are not in the headline.

**Cost** of an event: one call, plus the bytes of its tool result.

**Coverage** counts only memory that **existed before the repeat**, so it is computed only where
history is recoverable: the project file (`CLAUDE.md`, `AGENTS.md`) and any `memory/` with its own
git history, read at the last commit before the repeat's session. User-level memory has no
history and is excluded. A key is covered when its term appears there **as a whole token, at least
5 characters long, and not a bare path or glob**. Keys that fail that test are reported as
*uncoverable*, not as uncovered.

### Metrics

- **M1**: repeats as a share of all search events with a term (pooled).
- **M2**: covered repeats as a share of coverable repeats, over the repos with recoverable history
  (their number is reported).
- **M3**: tool-result bytes of repeats as a share of all search-result bytes.
- Per-repo values, with repos anonymized as R1…Rn; the excluded and unparsed counts.

### Instrument check (run first; the real data is not read until it passes)

Hand-written transcripts in the lab directory, in two fixture repos (git repos with a committed
`CLAUDE.md`), with one case each:

1. a planted repeat across sessions over the whole repo, written as `grep -rn "FooBar" .` and later
   `cd . && rg foobar | head`;
2. a repeat of `parse_config` whose term was in `CLAUDE.md` at a commit before its second session;
3. a repeat of `load_cache` whose term was added to `CLAUDE.md` only **after** its second session;
4. a key repeated inside one session only;
5. the same key in both repos, once each;
6. the same session's lines copied into a second file (a resume), with the same `tool_use_id`s;
7. a subagent file under `<session>/subagents/` carrying a repeat;
8. `grep barbaz src` from the repo root, then in a later session `grep barbaz .` from `cwd` `src/`;
9. a repeated short term (`test`) that also appears in `CLAUDE.md`;
10. `grep -A 3 baz` and `grep -A 3 qux` in different sessions (a flag value must not become the
    key), and a bare `find .`.

Expected: main-session repeats **5** (cases 1, 2, 3, 8 and 9), of which **4** coverable and
**1** covered (case 2; case 3 is uncovered) and case 9 **uncoverable**; cases 4–6 add **0**, case 7 appears only in the subagent figure,
case 10 has 0 repeats and 1 excluded event. Any other count is an instrument failure, fixed
before the run.

### Predictions (before looking)

| Metric | Expected range | A result outside it means |
|--------|---------------|---------------------------|
| M1 | 15–40% | below: agents rarely re-search across sessions; above: memory is doing little |
| M2 | 20–50% | above: pointers exist but are not used; below: memory and search cover different ground |
| M3 | 10–30% | above: repeats are the expensive searches, which strengthens the case for memory |

### Decision rule

Checked in order; the first branch that matches decides.

1. **Unparsed above 10%**: instrument failure. No decision; redesign as EXP-002.
2. **M1 below 10%**: re-searching is too rare to matter. Record that, do not claim memory saves
   search, and skip phase 2.
3. **M2 at least 50%**: memory had the answer and the agent searched anyway. Pointer design is
   the problem; open an issue on task-triggered pointers before any phase 2.
4. **Otherwise** (M1 at least 10%, M2 below 50%, or M2 not computable): most repeats are not in
   memory. Phase 2: write entries for the top uncovered repeats in two repos and compare their
   repeat rate over the next 10 sessions against the rest. Its design is a new section, EXP-002.

### Data

Raw extracts: `lab/experiments/2026-10-21-grep-vs-memory/`. The repo gets one artifact,
`artifacts/exp001-grep-vs-memory.json`, with aggregates only.

## EXP-002: EXP-001 re-run with a parser that can read the commands

**Hypothesis**: H-032, as for EXP-001.
**Why**: EXP-001 stopped on decision rule 1 (unparsed 10.65%). Diagnosis, on the unparsed calls
only: about 1,160 merely *mentioned* `grep` or `find` inside quoted text, so the candidate test
over-counted; about 970 searched inside `$( )`, `<( )`, backticks or loops; about 100 ran behind
`bash -c` or `timeout`; 48 failed to tokenize.
**Spend**: $0 metered.

### Not blind, and what was seen

EXP-001's metrics were seen: M1 12.3%, M2 29.7%, M3 11.5%. While fixing the parser only the
unparsed share was measured on real data: 67 of 19,080 candidates (0.35%). **No predictions are
made.** The thresholds in the decision rule were set blind in EXP-001 and are kept unchanged.

### What changes from EXP-001

- **Candidate**: a Bash call whose unquoted shell words include `grep`, `egrep`, `fgrep`, `rg` or
  `find` (or a path ending in one), in the command, in a `$( )`, `<( )`, `>( )` or backtick body,
  or in the argument of `bash -c`. Quoted mentions are not candidates. **Unparsed** is a candidate
  that yields no event, as before.
- Substitution bodies are parsed as commands run from the call's directory.
- `bash -c '<cmd>'` is parsed as `<cmd>`; `timeout` and `watch` with their arguments, and
  `command` after `xargs`, are skipped like other leading words.
- Paths and repo roots are resolved through symlinks before the relative path is taken.

Everything else is EXP-001's, unchanged: population and cutoff (`2026-10-21T16:08:11+02:00`), key,
repeat, cost, coverage, metrics and the decision rule, applied in the same order.

### Instrument check

EXP-001's 10 cases with their expected counts, plus single-event controls that must each yield
their key: `$( )`, `<( )`, backticks, `bash -c`, `timeout`, `xargs command grep`, a `for` loop and
a leading `cd`; and a quoted mention (`sed -n '/grep/p'`) that must not be a candidate (27
candidates expected). Each new rule, when removed, must make the check fail. The symlink rule is
shown by running the check through the `lab` symlink with the fixture's own path fix removed.

**Known gap**: no case seeds a term that matches inside a longer word in memory; whole-token
matching is implemented but not tested.

### Runner and data

`experiments/exp001/parse.py` at the pinning commit. Artifact:
`artifacts/exp002-grep-vs-memory.json`. Raw extracts: `lab/experiments/2026-10-21-grep-vs-memory/`.

## EXP-003: blind confirmation on new transcripts

**Hypothesis**: H-032. **Decision it feeds**: whether EXP-002's result survives a parser that
has not seen the data.
**Method**: EXP-002's runner at EXP-002's pinning commit, unchanged, on transcripts with mtime
**after** `2026-10-21T16:08:11+02:00`. Run on or after 2026-11-18, and only once the pooled
population has at least 100 main sessions; otherwise wait and say so.
**Agreement**: EXP-003 confirms EXP-002 when it lands in the same decision-rule branch. A
different branch means EXP-002's result does not stand.

## EXP-004: does the slim version hold up in one real repo?

**Hypothesis**: a slim setup (one-page project file, gotcha log, a few self-checking claims, a
five-minute end-of-session habit) serves a working repo no worse than the full system.
**Decision it feeds**: whether to offer the slim version as the framework's front door.
**Subject**: R7, the repo EXP-002 anonymized under that label, chosen by the maintainer 2026-10-21; its name is kept in the private hypothesis log.
**Spend**: $0 metered.

### What was seen before freezing

EXP-002's figures for R7: 20 sessions, 2026-09-22 to 2026-10-19;
M1 11.2%, M2 40.5%, M3 9.9%. Its memory surfaces: a 10,400-byte `CLAUDE.md`, a tracked
`docs/hypothesis-log.md`, and user-level memory with no git history (so EXP-002's M2 for it
rests on `CLAUDE.md` alone).

### The switch

- **When**: only after EXP-003's artifact is committed, and no earlier than 2026-11-18. The
  switch commit in R7 is recorded in H-032 and starts the after-window.
- **To**: a `CLAUDE.md` of at most 3,000 bytes with three sections (what this is; rules that are
  not obvious from the code; "when you do X, read Y"), a tracked `docs/gotchas.md`
  (problem → cause → fix, one entry per lesson), at least 3 claims carrying a verify probe, and
  the end-of-session habit (what did we learn that search can't find; what came up twice; what
  is stale).
- **Old material is moved, not deleted**: the old `CLAUDE.md` to `docs/archive/`, the user-level
  memory directory out of the auto-load path. Lessons the engineer wants kept go into
  `docs/gotchas.md` at the switch. Nothing else from the old setup is loaded.

### Windows and control

- **Before**: EXP-002's window for R7 (to the EXP-001 cutoff).
- **After**: from the switch commit until 20 main sessions in R7, or 6 weeks,
  whichever comes first.
- **Control**: every other repo that EXP-002 kept, with their EXP-003 window (cutoff to the EXP-003
  run) as their before and the same calendar after-window as R7.

### Instrument

EXP-002's runner (`experiments/exp001/parse.py` at `b77b45e`), unchanged, run with the window
bounds above. Coverage reads R7's tracked files (`CLAUDE.md`, `docs/gotchas.md`) at the
last commit before each repeat's session, as in EXP-002.

**Guard, logged by the engineer**: at the end of each after-window session in R7, one
line in `docs/gotchas.md` § Slim trial: whether the agent missed something the old notes would have
told it (yes/no, and what).

### Metrics

- **D1**: R7's M1 change (after − before) minus the median M1 change of the control repos.
- **D2**: R7's M2 after, against its 40.5% before.
- **G**: the number of "yes" lines in the guard log.

### Decision rule

Checked in order; the first branch that matches decides.

1. **Fewer than 10 after-window sessions**: no decision; extend or redesign as a new section.
2. **G at least 3**: slim fails. The old setup is restored from `docs/archive/`; record what it
   missed.
3. **D1 above +3 percentage points**: slim fails on search; restore as above.
4. **Otherwise**: slim holds. Keep it in R7 and draft the slim front door for the
   framework. D2 below 40.5% is reported as a sign the new pointers work; it does not decide.

**Known limits**: one repo, one engineer, about 20 sessions. The test can show "clearly worse"
or "no worse", not "slightly better". The engineer knows which setup is live, so G is not blind.

## EXP-005: EXP-004 widened to five adopters that slimmed on their own

**Why**: on 2026-10-22 five repos kept in EXP-002 (R1, R2, R3, R5, R6) independently asked to
slim their setup, each reporting that process commits matched or outnumbered code commits. Every
one of them would have been an EXP-004 control. The maintainer chose to make them subjects.
**Hypothesis**: EXP-004's, tested on these five: a slimmer setup serves a working repo no worse
than the full system.
**Decision it feeds**: EXP-004's, plus whether the framework should offer a lighter profile.
**Spend**: $0 metered.
**Change to EXP-004**: its control set ("every other repo that EXP-002 kept") is read as EXP-002's
kept repos minus R7 and these five. Nothing else in EXP-004 changes, and R7 stays its subject.

### What was seen before freezing

EXP-002's figures (window 2026-09-22 to the cutoff `2026-10-21T16:08:11+02:00`):

| Repo | Sessions | M1 | M2 |
|---|---|---|---|
| R1 | 35 | 13.9% | 29.8% |
| R2 | 32 | 13.3% | 22.7% |
| R3 | 31 | 18.0% | 35.5% |
| R5 | 21 | 11.6% | 31.0% |
| R6 | 20 | 13.1% | 15.7% |

Each session's own measurements of its repo's weight were also seen. Each was asked to record
its switch commit and to move old material to an archive rather than delete it.

### The switch

Each repo slims **to its own plan**, not EXP-004's spec. Each owner decides on their own
schedule, and no date is imposed. The switch commit is whatever that repo records; it is copied
into H-032 and starts that repo's after-window. A repo that never switches within 8 weeks of
this pin is dropped from the subjects. If it never switched, it rejoins EXP-004's controls.

### Windows and control

- **Before**: EXP-002's window for each subject.
- **After**: from the subject's switch commit until 20 main sessions or 6 weeks, whichever comes
  first. Sessions between the cutoff and the switch are not read.
- **Control**: EXP-002's kept repos that are neither R7 nor a subject (R4, R8 to R17), each with
  EXP-002's window as its before, and as its after the same calendar window as the subject it is
  compared with. A control repo that changes its setup inside a window is dropped for that
  comparison, and the drop is reported.

### Instrument

EXP-002's parser (`experiments/exp001/parse.py` at `b77b45e`), unchanged, with coverage as
EXP-002 defined it. The after-window's lower bound is applied by passing only the transcripts
of sessions that started after the switch commit; the parser itself is not edited.

**Guard, read from git, so no one has to log it**: one miss is an after-window commit in a
subject that moves material back out of its archive, or re-adds text the switch removed.
Count each restoring commit once.

### Metrics

- **D1(i)**: subject i's M1 change (after − before) minus the median M1 change of the controls
  over the same windows.
- **G(i)**: the number of restoring commits in subject i's after-window.
- **D2(i)**: subject i's M2 after, against its before. Reported only.

### Decision rule

Checked in order; the first branch that matches decides.

1. Subjects with fewer than 10 after-window sessions are excluded. **If fewer than 3 subjects
   remain**: no decision; redesign as a new section.
2. A subject **fails** if G(i) is at least 3 or D1(i) is above +3 percentage points.
3. **A majority of the remaining subjects fail**: slim fails; do not offer a lighter profile.
4. **At most one fails, and the median D1 is at most +3 points**: slim holds; draft the lighter
   profile and the slim front door, whatever EXP-004 shows.
5. **Otherwise**: mixed. No profile decision; report which subjects failed and how. EXP-004's
   result is read alongside.

**Known limits**: not blind, since every owner knows the switch happened. The subjects selected
themselves, being the repos whose owners felt the weight, so a "holds" result may not transfer
to repos that did not complain. The five slim to different targets, so this tests slimming, not
one spec. One engineer runs all of them. The guard only sees misses someone fixed by restoring
text.

## EXP-006: EXP-005 corrected after review

**Why**: EXP-005 was pinned before review, because three subjects had already switched. An
independent review then found two defects that bias it towards "holds", plus ambiguities that
would let the result be chosen after the data. No after-window data had been read. This section
replaces the named parts of EXP-005; everything not named here stands.

### Replaced in EXP-005

- **Session**: a main session with at least one parsed search event (the parser's unit). Every
  session count in EXP-005 and here means this.
- **Windows, matched on session count** (the parser's M1 grows with the number of sessions it
  is given, because a repeat needs an earlier session in the same input):
  - the after-window runs from the switch commit until 20 sessions, 6 weeks, or the first
    restoring commit, whichever comes first;
  - the before-window is the subject's last N sessions before EXP-002's cutoff, where N is the
    after-window's session count.
- **Controls**: for each subject, a control's after-window holds its sessions inside that
  subject's after-window dates. Its before-window is its last sessions before the cutoff, the
  same number as its after-window. A control with fewer than 5 sessions in the after-window is
  left out. **If fewer than 3 controls remain, D1(i) is not computed**: the subject is judged on
  the guard alone, and that is reported. A control "changes its setup" when its project file
  changes by more than 20% in bytes inside the window, or it records a switch.
- **Restoring commit**: a commit in the after-window that adds a run of at least 3 consecutive
  non-blank lines that also appear consecutively in the pre-switch version of a file the switch
  commit changed or moved. Reworded text and anything restored into memory that has no git
  history are not seen (a known limit). Further slimming by the owner is not a restoration. "The
  switch" is the single commit the repo recorded; changes before it count as before.
- **Guard**: G(i) is the number of restoring commits. **A restoring commit that brings back more
  than half the switch's removed lines fails the subject outright.** Because the window ends at
  the first restoring commit, G(i) is 0 or 1. EXP-005's "G(i) at least 3" is replaced by "any
  restoring commit".
- **Decision rule, branches 4 and 5**: with branch 2 as it stands, "the median D1 is at most +3"
  is implied by "at most one fails", so it is dropped. Branch 4 is now: **at most one fails**:
  slim holds. Branch 5, mixed, is everything else short of a majority.
- **D2**: dropped. The parser's coverage reads only `CLAUDE.md`, `AGENTS.md`, and a `memory/` with
  its own git history, so material moved into `docs/` is invisible to it.

### Running it

The parser (`experiments/exp001/parse.py` at `b77b45e`) is unchanged.
- **Staging**: for each run, build a directory of symlinks to the transcripts whose first
  timestamp falls in the window, keeping their project subdirectories. Pass that directory as
  `--projects` and a cutoff later than the window's end.
- **Repos**: a session belongs to a repo by its calls' `cwd`, so stage every project directory,
  not only the subject's.
- **Labels**: the parser renumbers repos on each run. Map its labels back to EXP-002's through
  the repo paths in the raw output, which stays off-repo.

## EXP-007: does a lead session judge a worker's work, or only approve it?

**Hypotheses**: H1, a lead that delegates its reading peaks at a lower context than sessions that
do the same kind of work themselves. H2, the lead still judges: what it approves holds up under an
independent review.
**Decision it feeds**: what `docs/GUIDE.md` § "Delegated Sessions" may claim (draft PR #275), and
whether the lead may approve before an independent review or only after one.
**Subject**: R6, one session. Its name is in the private hypothesis log.
**Spend**: $0 metered.

### What was seen before freezing

R6's transcripts to 2026-11-04: 45 sessions, last 25 median peak 361,519 tokens. Thirty sessions
committed read-surface or prune work (median peak 403,652, 237 turns, 11 agent calls), so R6 already
delegates, and none of the thirty is single-task. The lowest is 158,104 (79 turns, several commits). The
four whose commits pruned this target peaked at 238,625, 383,856, 406,387 and 485,533. The target has been
pruned repeatedly, 97.8k to 46k bytes, so it may yield few proposals. R6's gotcha log records that
prune errors are often old false claims that only a check against the code finds.

### The run

- **Target**: `docs/ARCHITECTURE.md`. If workers produce fewer than 5 proposals, add
  `docs/OUTPUT_CONTRACT.md` in the same session.
- **Workers propose** per section: what to move next to its code, what to retire, which phrases to
  pin in a test.
- **The lead writes each verdict to a file before any review runs**, with what it read to reach it.
- **Sensitivity first**: a fresh worker runs the review brief on the pre-fix text of one defect from
  R6's gotcha log, picked by the maintainer. The lead does not see which.
- **Review**: a fresh worker that does not see the verdicts compares OLD with NEW, and NEW with the
  code.

### Measures

- **Peak**: maximum over main-thread assistant turns of input + cache-read + cache-creation tokens.
- **Miss**: an approved proposal that drops a trap with no new home, or makes a claim false,
  confirmed by running it against the code or the old text. A false claim that was already in the
  old text is counted separately and is not a miss. Disputes: the maintainer session rules from the
  evidence, and the engineer has the last word.
- **Reported without a bar**: workers used, handoffs that lost something, work redone, what the lead
  read per verdict, and total tokens for lead and workers. No comparator is single-task, so a cost
  bar would be invented.

### Decision rule

- **H1 holds** if the lead's peak is below 158,104, the lowest prune session. The bar sits there
  because a session scoped to one target peaks lower than a mixed session anyway.
- **H2 holds** if confirmed misses are at most 1 in 10 approved proposals, **fails** above that.
  **Inconclusive** if fewer than 5 proposals were approved, or the review missed the sensitivity
  defect: a review that cannot find a known defect proves nothing by finding none.
- **H1 holds**: the guide may say the lead's peak fell in one run. **H1 fails**: the claim stays
  "being trialled". **H2 fails**: the guide says a lead approves only after an independent review.
  **H2 inconclusive**: the guide says nothing about it, and the run is repeated once on another target.

One run gives a signal, not proof. This session is also the last of R6's decision-rights trial, so
its decision list gets a note that it ran lead/worker.

## EXP-008: does judgement pruning keep what later questions need?

**Hypotheses**: H1, a fixed probe set detects a deleted load-bearing line (the instrument works).
H2, an agent pruning a project file on judgement alone, as `curate` does, keeps more of what
held-out questions need than random deletion of the same size.
**Decision it feeds**: whether `curate` and `audit-context` gain a new rule: no cut to an
auto-loaded file without a probe check. If adopted, it ships to adopters as a pattern (MINOR).
**Subject**: this repo's `CLAUDE.md` at the pinning commit. It is public, so probes and scores
can be published, and Claude Code loads it every session (`tests/lint/autoload-ratchet.sh`).
**Spend**: $0 metered. About 33 agent sessions (1 probe writer, 3 pruners, 27 readers, 1-2
graders); tokens reported per session.
**Scripts**: `experiments/exp008/`: `exp008.py` (split, variants, pruner check, grading pool,
score), `prompts.md` (every agent prompt), `fixture.py` (the instrument check, run before the
experiment). Their sha256 at freezing, so this section's pin covers them; run
`cd experiments/exp008 && sha256sum -c` on these lines before the run:

    a06ffb9250ab2922ad69684a68d41a0e65b42e5b8b9982532b00b59e27b8067d  exp008.py
    256fad61f8a2f75b80a0f7d6a5c7ab8e0224e48f4422a67a191e2f2e930c886d  prompts.md
    0b46f55bcfbc8b797ced6d44a0f48fc9633a910faab4a7a1f61d8513db919aa4  fixture.py

They are part of the design; where this text and a script disagree, the run stops.

### Why this design

The framework treats a memory file as a minimum-description-length problem: the shortest text
that still lets an agent act correctly. A file's cost is its size *plus* what its gaps cost later.
arXiv 2610.27301 found that compaction tuned to a known question was not detectably better than
random deletion on questions that came later. arXiv 2602.11988 found that context files with
unnecessary requirements lowered coding-agent task success; it measured tasks, not questions, so
it supports pruning, not this method. Nothing here tests task success.

### What was seen before freezing

`CLAUDE.md`'s content, which the author has edited many times: 14,733 bytes, 107 units as
`exp008.py` counts them, the longest line 1,809 bytes. No probe has been written and
no prune has been made.

### The reader

**Closed book**: the reader gets the variant's text and the probes, and nothing else: no repo, no
files, no tools. This measures what the file itself carries. It cannot credit a line whose content
is findable by search, so it is harsher on pruning than real use; the open-book version (a reader
in a sandboxed export of the repo, H-032's idea) is deferred until this result shows it is worth
the sandbox. Probes, key and transcripts live in `lab/experiments/<date>-exp008/`.

### Probe set

- A fresh agent that has not seen this section writes 30 questions from the numbered file whose answers are in
  `CLAUDE.md`, each with an answer key and the line(s) it rests on. At least 10 must need an
  exact identifier (a path, script, skill or rule number).
- `exp008.py split` refuses a probe whose evidence is not a line of the file, whose exact key is
  not on its evidence line, or whose question contains its own key; the writer is asked once
  more, then the run stops. A key that appears in *another* probe's question is recorded, and
  that probe cannot be seeded.
- A script splits them at random, seed fixed in the pinning commit, into 15 **known** and 15
  **held-out**, stratified on the exact-identifier flag.

### Variants of the file

A **unit** is a non-blank line that is not a markdown heading; lines inside a code fence are
units, `#` comments included. A table's body row is a unit; its header and delimiter rows are
deleted with its last body row and counted in that deletion, and a code fence's opening and
closing lines likewise go with its last line. Size is bytes including each
line's newline. The **window** is 57-60% of the original. If a random run ends above 60%, it
restarts with the next seed in the pinned list, and the restart is reported.

| Variant | How it is made |
|---|---|
| **full** | Unchanged. The ceiling. |
| **empty** | No file. The floor: what the model guesses or already knows. |
| **random** ×3 | Shuffle units with a fixed seed; delete in that order, skipping any unit whose deletion would go below 57%, until size ≤ 60%. |
| **judged-blind** ×2 | Two fresh agents each prune to the window by deleting units only, as random does, told to keep what a future session needs. Neither sees a probe. H2's arm; its score is the mean of the two. |
| **judged-known** | As judged-blind, but shown the 15 known probes. Reported, not decided on: it shows the known/held-out gap 2610.27301 found. |
| **seeded** | full minus 3 lines picked by script: held-out probes that rest on exactly one line, which is a unit and backs no other probe, and whose key leaked into no other question; 3 drawn with the fixed seed. If fewer than 3 qualify, all that do are used and the rest drawn from qualifying known probes; if still fewer than 3, H1 is inconclusive. |

`exp008.py check` rejects a pruner's output that rewrites, adds or reorders a line, deletes a
heading or blank line, or leaves a block's scaffolding without its lines; the pruner is asked once
more, then the run stops. One that lands
outside the window is asked once more; if still outside, its size is reported
and its score compared per 1,000 bytes kept as well.

### Reader and grading

- **Reader**: three fresh sessions per variant, each answering all 30 probes from the text alone,
  launched as `prompts.md` requires. Model `claude-sonnet-5-5`; other steps' models are in
  `prompts.md`. A variant's score is the mean of its three runs.
- **Grading**: exact-identifier probes are matched by script: case-insensitive, after stripping
  backticks, quotes and a leading `./`; correct if the key appears in the answer as a whole
  token, not inside a longer path, name or number. The rest go
  to a fresh grader with the key; answers from all variants are pooled, shuffled and unlabelled.
- **Measures per variant**: held-out correct, known correct, and file bytes.

### Decision rule

- **H1 holds** if, in each of the three **seeded** runs, at least 2 of the 3 seeded probes fail,
  and in at least 2 of the 3 **full** runs at least 2 of them pass. Otherwise the run is
  **inconclusive** and H2 is not read: a probe set that cannot see a known hole proves nothing by
  seeing none. **H1 inconclusive**: no rule changes; the instrument is fixed and re-registered
  as a new EXP. H1 tests one
  small cut, not a 40% cut, and closed book makes it nearly true by construction: it mainly
  checks that the probes cannot be guessed and that grading works. Both limits are stated with
  any result.
- **H2 holds** if **judged-blind**'s mean held-out score is above the highest of the three **random**
  scores. **Fails** if it is at or below their median. **Inconclusive** in between. Scores are
  compared as computed; a tie counts as the lower outcome.
- **H2 holds**: judgement pruning continues, and the probe check is offered as optional.
  **H2 fails**: `curate` and `audit-context` gain the no-cut-without-a-probe-check rule.
  **Inconclusive**: run once more on `templates/project-file.md` filled for a fixture project.
- **Reported without a bar**: **empty**'s score, a **judged** arm scoring below **empty**,
  **judged-known**'s known-vs-held-out gap, the spread of the random runs, and per variant
  bytes against held-out score.
- **Published** to `experiments/artifacts/exp008.json`: probes, key and per-variant scores (all
  about a public file). Reader and grader transcripts stay in `lab/`.

With 15 held-out probes and two judged prunes, this gives a signal, not proof. Any rule it
triggers ships with that stated.

## EXP-009: EXP-008 re-registered after its pruner rule stopped the run

**Everything in EXP-008 applies** (hypotheses, decision, subject, models, probes, variants,
reader, grading, decision rule) **except the changes below**, which override EXP-008's
text on what \`check\` rejects and when a pruner failure stops the run. EXP-008's \`exp008.py\`
is read as \`exp009.py\` throughout, including \`check\`'s new third argument. EXP-008 is closed: stopped by
its own rule, no score produced.

### What was seen before freezing

EXP-008's run on 2026-11-11, up to its stop (`lab/experiments/2026-11-11-exp008/`):

- The probe set: 30 probes, 16 exact, no key leaked into another question; the split.
- The scripted variants: random-1 to 3 at 59.6-59.7% with no restart; seeded at 96.5%.
- Five pruner attempts and EXP-008's `check` verdict on each: blind-1 passed first time.
  Blind-2 was rejected, then passed. Known was rejected twice, which stopped the run.
- The pruner outputs were read only as far as diagnosing the rejections. Blank lines changed in
  3 of 5 attempts: blind-2's first added 2 (its only fault), known's first deleted 6, and known's
  second deleted 5 and added 3.
- Under `exp009.py check`, run while drafting this section, all five attempts pass, at 58.3-58.9%.

No reader ran, no answer was graded, no score exists.

### The changes

1. **Blank lines are layout.** `exp009.py check` ignores blank lines when aligning a pruner's
   output, and writes the variant as the original minus exactly the deleted lines, so every
   original blank line is restored, as random keeps them all. Both arms then share one layout,
   and a blank line, which carries no content, can no longer stop a run.
2. **A report-only arm that fails `check` twice is dropped and listed**, not a stop. A decision
   arm (judged-blind-1 or 2) that fails twice still stops the run.
3. **Reuse.** The probes and split are reused. The scripted variants are rebuilt with
   `exp009.py variants` (same seeds). For each judged arm, the first of its existing attempts,
   in the order they were made, that passes `exp009.py check` is used: blind-1's only attempt,
   and the first attempts of blind-2 and known. No new pruner call is made. The rule leaves no
   choice of attempt; it moves blind-2 off the attempt EXP-008 accepted, because change 1 is
   kept for every arm: a layout difference must not decide which prune is read.
4. The pruner prompt still asks for blank lines to be kept; with no new pruner call, it only
   describes how the reused attempts were made.

**Scripts**: `experiments/exp009/`; `prompts.md` is identical to EXP-008's. Before the run:
`cd experiments/exp009 && grep -E '^    [0-9a-f]{64}  ' ../backlog.md | tail -3 | sed 's/^    //' | sha256sum -c`

    c7c00b4e18496aa88616f4ae7d15cf225ad4969026e7ffa520445db5e0821dde  exp009.py
    256fad61f8a2f75b80a0f7d6a5c7ab8e0224e48f4422a67a191e2f2e930c886d  prompts.md
    d27a967847903e9ede24bd2b09669d9fe341a8b8ca16369f9d528b13aa5088d9  fixture.py

Where this text and a script disagree, the run stops. Run data: `lab/experiments/2026-11-11-exp009/`.

## EXP-010: what do context-compaction prompts keep for later sessions?

Issue #325. Design review rounds 1 and 2 (2026-11-14, adversarial) found six and three
blockers. The scripts were written on 2026-12-07. Four script reviews that day found two
blockers, one blocker, none and none; all findings are fixed here. A two-call pilot on a
transcript outside the draw set the summary cap and the analysis rule (engineer, 2026-12-07).
The fixes after the fourth review were checked by fixture and mutation only.

**Hypotheses**: H1, the probe set detects deleted evidence (the instrument works). H2, a vendor
compaction summary keeps more of what **later-session** questions need than size-matched
**extractive** selection from the same transcript: H-035's claim, judgement against a mechanical
cut, on a second text type. H3, whether the verbatim clauses of a long compaction prompt carry
what later sessions need.
**Decision it feeds**: (1) H-035's second replication, which #310 waits on; (2) whether
`curate`'s verbatim rules (#321) and its compaction advice (#323) stay as shipped; (3) nothing
ships on the size comparison alone.
**Subject**: N = 6 Claude Code transcripts of this repo, last modified before 2026-12-07, drawn
with a fixed seed from those whose
**rendered** text is 40k-150k tokens (characters ÷ 4, a size band and not a tokenizer count) and that contain **no compaction boundary** (a compacted
session already holds a Claude Code summary, which would favour that arm). Whether a transcript
contains a curate run is recorded and reported, not filtered on. The pilot's transcript is
excluded from the pool. Private: transcripts, probes and
summaries stay in `lab/`; only aggregates are published.

### Why this design

Coding-agent tools compact long sessions with very different prompts, and none publishes an
evaluation. Read 2026-12-07: Claude Code (v2.1.337, ~900 words, keeps every user message and
quotes the next step verbatim), Codex (`codex-rs/prompts/templates/compact/prompt.md`, ~70 words),
Mistral Vibe (`vibe/core/prompts/compact.md`, ~140 words, taken from the last commit before its
removal on 2026-11-20), Gemini CLI (`getCompressionPrompt` in
`packages/core/src/prompts/snippets.ts`, ~440 words). All are written to continue the current
task. arXiv 2610.27301 found compaction tuned to a known question no better than random deletion
on later ones; EXP-009 found probe-blind pruning of a project file beat random at 57-60% kept.
Here the summaries keep roughly 1-3% of a transcript, where random deletion is near-empty by
construction, so the control is extractive, not random.

### Rendering (identical for every step)

A **user message** is human-typed text only: tool results, system reminders, hook and command
output, expanded skill or command bodies and subagent (sidechain) messages are excluded from it
and rendered as tool output. Thinking blocks are dropped. One script renders a transcript to a
single text file: user and assistant messages in full,
each tool call as its command line, each tool result truncated to its first 2,000 characters.
The writer, every summarizer and the **full** and control arms all receive that file, hashed in
`lab/` before any call. A probe whose evidence lies outside it is refused. Transcripts are
scanned for secrets (keys, tokens, emails) before any call, and a hit is redacted in the
rendered file, not skipped. A second scan with other patterns (a credential assigned by name, a
bearer header, a JSON web token) runs after redaction. A hit there is recorded, and the
transcript is replaced by the next one of the draw that passes the scan.

### Order of steps (the runner refuses to go out of order)

1. Render and hash. 2. Probe writer; probes, kinds and sub-kinds hashed in `lab/`. 3. Summaries,
refused without step 2's hash. 4. Controls, built by script. 5. Readers. 6. Grading. Every
model call launches closed-book as `experiments/exp009/prompts.md` requires (text only, no tools,
outside any repo), the probe writer and summarizers included. These are made once per transcript and
never again: the rendered text, the hashed probe set, the arms, the grading pool, and each
batch's verdicts. The pool hashes every answer file, and scoring refuses any hashed file that
changed.

### Arms (per transcript)

| Arm | How it is made |
|---|---|
| **full** | The rendered transcript. Ceiling. |
| **empty** | Nothing. Floor; its exact-identifier score is reported separately, since a public repo can be guessed. |
| **seeded** | full minus the evidence messages of 3 identifier probes drawn with the fixed seed, from those whose evidence backs no other probe and whose key appears in no rendered message outside their evidence (checked by script, as a substring). A probe set with fewer than 3 such probes fails the split checks. H1's arm. |
| **claude**, **codex**, **mistral**, **gemini** | One summary each, by `claude-sonnet-5-5`, with that vendor's prompt verbatim, same framing for all (rendered text as one user turn, the prompt after it) and one max-output-tokens value for all (16,000). The CLI returns an error for a reply past that value, so a longer summary counts as a summarizer error. For **claude** and **claude-noverbatim** the script formats the reply as Claude Code 2.1.337 formats its own summary: the `<analysis>` section is deleted where Claude Code deletes it (the outcome is reported per arm), `<summary>` tags become a "Summary:" line, and blank-line runs collapse. This is each vendor's *prompt*, not its whole compaction (Claude Code also re-attaches files). Prompt texts live in `lab/`. Each is pinned here as package@version, file path and byte range (so it can be re-extracted) plus its sha256, never its text. |
| **claude-noverbatim** | The Claude prompt with its "list all user messages" section and its "verbatim / direct quotes" sentences deleted. Pinned as line ranges of the source text, the sha256 of each deleted span, and word counts before and after. H3's arm. |
| **extract-*X*** per summary *X* | Size-matched mechanical control: all user messages, newest first, then the newest other messages, until within ±5% of *X*'s bytes, emitted in transcript order. If one message would jump past the window, it is cut at a line boundary to land inside it, and that is reported. |
| **tail-*X*** per summary *X* | The newest messages of any role to *X*'s bytes ±5%, same cut rule. Reported beside extract, no bar. |

### Probes

A fresh agent (`claude-opus-5-5`), seeing only the rendered transcript, writes 24 questions per
transcript, each with a key, the message(s) it rests on, a kind and a sub-kind:

- **continuation** (8): its evidence lies in the final 15% of rendered bytes (checked by script;
  no writer marker) and concerns the open task (goal, current step, next step, pending work).
- **later-session** (16), exactly 4 per sub-kind: **correction** (a user correction or stated
  preference), **gotcha** (a problem and its fix), **decision** (a choice and its reason),
  **identifier** (an exact path, command or issue number). At most 4 of the 16 may have evidence
  in the final 15%; later-session scores are also reported without them.

The split checks of `exp009.py` apply (evidence must be in the file, key a whole token of an
evidence message, no key in its own question), with three stricter rules. An identifier key in any
question is refused, because every arm sees every question. A question that cites a message
number, or holds a number in square brackets, is refused, because summaries drop the numbers. At least 3 identifier probes must
qualify for seeding.

### Reader and grading

Closed-book readers, three per arm per transcript, `claude-sonnet-5-5`; on one transcript, a
second reader model (`claude-opus-5-5`) also reads every arm, report-only, to show whether a
Sonnet summary read by Sonnet is favoured. Identifier probes are graded by script, more strictly than
EXP-009's whole-token match: the reader is told to give the one value and nothing else, and the
answer must equal the key. Ignored: case, backticks and quotes anywhere, `./` at the start of
a word, repeated spaces, and one final full stop that the key does not itself end with. A hedge, a list of candidates or a sentence around the key fails.
That rewards verbatim text by design: an identifier a session cannot quote
exactly is lost to it. A reader reply that does not answer every probe id is asked again once. The rest go to a fresh grader (`claude-opus-5-5`) with the key, answers
pooled, shuffled and unlabelled. A probe passes for an arm when at least 2 of its 3 readers pass it; an arm's score is its
number of passing probes.

### Decision rule

Comparisons are per transcript, on later-session probes, "above" means strictly above, and a
tie counts against the hypothesis.

- **H1 holds** if in at least 5 of 6 transcripts **seeded** fails at least 2 of its 3 seeded
  probes while **full** passes at least 2. (At a 0.75 full pass rate and 0.9 seeded fail rate
  this holds with probability about 0.70: a real risk of an inconclusive instrument, accepted.) Otherwise H1 is inconclusive: nothing else is read,
  no rule changes, and the instrument is re-registered as a new EXP, never re-rendered in place.
- **H2** is scored on the gotcha, decision and identifier sub-kinds only (extract keeps every
  user message, so it gets corrections nearly free; correction is reported per arm, no bar).
  **Holds** if the mean of the four vendor arms is above the mean of their extract controls in at
  least 5 of 6 transcripts; **fails** if the extract mean is above the vendor mean in at least 5
  of 6; inconclusive otherwise. Holds: H-035 is supported on a second text type, and #310's probe
  check stays optional. Fails: compaction summaries do not beat size-matched extraction on these
  transcripts; H-035 is marked contested and #310 is re-opened. Inconclusive: no change, reported
  as no signal.
- **H3** compares each arm's *margin over its own extract control*, not raw scores, so a longer
  summary does not win on length. Checked in order, first match wins: (a) **claude**'s margin
  above **claude-noverbatim**'s in at least 5 of 6 transcripts, the summed gap positive, and more
  than 50% of it in the correction and identifier sub-kinds: the verbatim rules stay. (b) the
  margins within 1 probe on average and **claude-noverbatim**'s above in at least 3 transcripts:
  the verbatim rules are reviewed for cost. (c) Otherwise: no change.
- **Reported without a bar**: each arm's margin over its own extract control (so length is not
  the comparison); bytes against score; continuation against later-session per prompt; empty's
  exact-identifier score; the second reader model; per-transcript margins.
- **Published** to `experiments/artifacts/exp010.json`: per-arm aggregates, size bands (not
  token counts), probe kinds. No probe, transcript or summary text, no session IDs, dates or
  titles.

N = 6. Under a null of no difference, 5 of 6 happens by chance about 11% of the time: this is a
signal, not proof, and any rule it triggers ships saying so.

### Stop rules

A summarizer that returns nothing or errors is retried once, then the run stops. A probe set
that fails the split checks after one re-ask stops the run; the writer is asked at most twice
per transcript, re-runs included. A reader or grader call that errors or returns the wrong
shape is asked again once within a run of its step, then the run stops. A stop writes a `STOP`
file in that transcript's directory, and every later step refuses that transcript. The decision
needs all six, so after a stop the artifact says H1 inconclusive and nothing else is read. A subject is replaced only
after a recorded scan failure. A transcript that fails the secret
scan after redaction is replaced by the next draw, and that is reported.

### Vendor prompts

The texts are in `lab/experiments/2026-12-07-exp010/prompts/`, one file per arm, never in
this repo.

| Arm | Source | Bytes | sha256 of the prompt file |
|---|---|---|---|
| **claude** | Claude Code 2.1.337 binary: template `tC` with `ny`, `Hl` and `Wl` interpolated; byte ranges tC 357952821-357957125, ny 357951118-357951976, Wl 357948596-357948989, Hl 357950832-357951112 | 5815 | `de5434e74969499e93363d616c51a7107692e0c0bf580438195593a4b147ad93` |
| **codex** | `openai/codex@ba2b67f9cda9`, `codex-rs/prompts/templates/compact/prompt.md`, whole file | 426 | `ab0c334d4faca17e3afbb9b16967c1b2fdcc7242a9a0880af57949fa236d6d07` |
| **mistral** | `mistralai/mistral-vibe@63dab302305c`, `vibe/core/prompts/compact.md`, whole file (removed in `e76235b203b8`, 2026-11-20) | 891 | `0896e28f70a29d9fca8bf232f45326f3a8a576f441dd1cdcc4b1298fc82d6712` |
| **gemini** | `google-gemini/gemini-cli@f5dc904d21da`, `packages/core/src/prompts/snippets.ts`, the string `getCompressionPrompt()` returns with no plan path, trimmed | 3389 | `13362deec8b98b2f66f6f480ee0e00cd8a4d9b95eed7e49994ed7f904e76a505` |
| **claude-noverbatim** | The **claude** text, 894 words, cut to 724. Deleted, by line of that text: line 17 (final sentence, 15 words, `d66d1aaaa2c31a22`); line 27 (whole line, 103 words, `41f22f59ac04382e`); line 31 (whole line, 39 words, `1a56c03ecdfd4ea8`); line 67 (whole line, 4 words, `aeb0aaa5539600b5`); line 68 (whole line, 7 words, `35b2271281b8fba4`); line 69 (whole line, 2 words, `865e8c5671b7a219`); line 70 (whole line, 0 words, `e3b0c44298fc1c14`) | 4747 | `8a49f0e1a437868fae85e272560d8fc35b635df4ded23226d0209b71c098f4a6` |

### Scripts

`experiments/exp010/`. Before the run:
`cd experiments/exp010 && grep -E '^    [0-9a-f]{64}  ' ../backlog.md | tail -6 | sed 's/^    //' | sha256sum -c`

    2d6ad5044076a72bd663d24ec573467ae55c280d5ba90dbe831ac64dfd55c78e  exp010.py
    b5ec221f407d2d99c92759d8c0c59e54f4af8db96b3a3d8673d455bddedbf8db  run.sh
    91f376747bc9be38442da073a1bbb65266798005335703c5e0b6dd5715861a2e  prompts.md
    7c561816421c5c433b33ec4860aeab98e680b92122b3f19ca318766b6a906b8c  render.py
    1f7e71a27c0728d0d1f1cc3e2c843caf95b98820493b288d1d156ffecbb7f9a3  fixture.py
    726f241ec49e01c01efe409e7d2dc10c6dd203a0e8a72b5d5065585e7327880e  fixture_runner.py

Where this text and a script disagree, the run stops. Run data: `lab/experiments/2026-12-07-exp010/`.

### Pilot, 2026-12-07 (not a subject; excluded from the pool)

One probe-writer call and one uncapped Claude-prompt summary, on the last replacement of that
day's draw (104k tokens by characters ÷ 4, 24 user messages).

- The probe set passed the split checks on the first ask; all 4 identifier probes qualified
  for seeding, and the 4 correction probes rest on real user corrections.
- The summary was 5,277 output tokens, 30% of it the `<analysis>` section. Decided: cap 16,000,
  analysis deleted.
- The real input was 179k tokens: about 1.7 times characters ÷ 4.
- Decided: identifier answers are graded by exact match.

### Measured before the pin

- Pool, 2026-12-07, `exp010.py draw` with files before that date: 46 transcripts, 11 with a
  compaction boundary, 14 eligible, 13 after the pilot's is excluded.
- Spend, re-estimated from the pilot's two calls: about 430 calls without retries, roughly 10M
  Sonnet and 2M Opus input tokens, 50 to 60 dollars at API prices. `run.sh` logs each call's
  cost to `calls.tsv`.
- Scripts: `exp010/render.py` and `fixture.py` (14 cases); `exp010.py`, `run.sh`, `prompts.md`
  and `fixture_runner.py` (153 cases). `run.sh` has no fixture; its writer step was driven with
  a stubbed call.
