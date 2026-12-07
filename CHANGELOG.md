# Changelog

All notable changes to the agent-ready-projects framework. Adopters can check their project file's `agent-ready-projects` version against this log to see what's changed.

<!-- Maintainer release process (issue #14):
     When promoting a `vX.Y.Z (candidate, unreleased)` block to a dated release,
     also tag the release commit:

         git tag -a vX.Y.Z <commit> -m "vX.Y.Z"
         git push origin vX.Y.Z

     `-a` because a lightweight tag carries no tagger, date or message, and
     `git describe` and release tooling treat the two differently. Push the
     SINGLE ref, never `git push --tags`: that publishes every local tag,
     including wip-* and private scratch tags, permanently. (This block said
     `git push --tags` until v1.21.0, contradicting `templates/release.md`
     Step 6 — which is the copy adopters follow.)

     If the release grows templates/, state it in the dated block as
     "Adopter-facing size: +N bytes" and why; lint rule 19 checks the number.

     Tags let adopters `git checkout vX.Y.Z` to inspect a pinned version and
     `git diff vX.Y.Z..vX.Y+1.0 -- templates/` to preview an upgrade. -->

## v1.57.1 (candidate, unreleased)

**PATCH.** `audit-context` Step 4's checker, `tests/fixtures/reference-integrity/refcheck.py`, gave wrong findings on Windows (#395). No consumer has to act.

### `refcheck.py` on Windows

- **Nested references resolve.** The tree listings were written with the operating system's path separator, so on Windows `docs\guide.md` never matched a reference written `docs/guide.md`. Every listing entry is now written with `/`, and so are the doc-relative paths the report shows. The reporter's run went from 36 findings to 13 with this change.
- **Documents are read as UTF-8.** They were read in the locale's encoding, which on Windows is a code page, so a UTF-8 project file with non-ASCII text was reported as not read. Setting `PYTHONUTF8=1` is no longer needed. Paths passed to and from `git` are UTF-8 as well. A document in another encoding, such as cp1252, is now reported under DOCUMENTS NOT READ on Windows, as it already was elsewhere.
- **The report no longer stops on a character the console cannot encode.** Such a character is printed as an escape.
- **The liveness self-test can see the separator defect.** Its seeded neighbour file is now nested one directory deep, so a listing with the wrong separator fails the self-test (exit 70). This needs a neighbouring repository in reach: with none, rung 4 is not seeded and the self-test cannot see it.

Not run on Windows here. The separator and the encoding are simulated on Linux by fixture cases T77 to T79. Output on Linux is unchanged: old and new gave identical reports on this repository and four others.

**Consumer notes.** No action required. On Windows, re-run Step 4: earlier findings below rung 1 may have been false.

## v1.57.0 (2026-12-06)

**MINOR.** `review-changes` Step 3.1 now writes a deterministic check in the change under review, instead of filling a triage table (#397). No consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire. Writing the check is a new behaviour, so rule 2 makes it MINOR, on the v1.56.0 precedent.

Adopter-facing size: −275 bytes (`templates/`, measured against v1.56.1).

### `review-changes`: Step 3.1 writes the check, without the triage table

Step 3.1 asked, for each finding, whether a deterministic check could have found it, and filled a "Mechanizable" report table. In the maintainer's five most recent logged rounds, that triage added no `live` row to the Mechanized table, and in one round it was skipped under time pressure. In those rounds, the findings that became checks were written in the same PR. So the step now says: write the check, or a fixture row for one that exists, in this change. A check too big for the change still goes to the gotcha log's Mechanized table as `proposed`, with the same placeholder marker; so does one in a repo with no lint or fixture harness. The report's "Mechanizable" section is gone; its summary line becomes "Mechanized" and counts checks written and rows proposed, or says "none". The Mechanized table's `rejected` status becomes optional, since no step writes it.

**Consumer notes.** No action required. The Mechanized table, `curate`'s read of it and Step 1's use of it are unchanged. An adapted copy can keep the old triage.

### Internal (not shipped)

- Lint rule 25 (`tests/lint/rests-on.sh`, #398): a `memory/` line that names the files it rests on is flagged when one of them changes after the line's date.
- Lint rule 8 (`tests/lint/size-ratchet.sh`, #400): while an undated candidate block is open, an unlocked shrink is a note; the lock is taken at release.

## v1.56.1 (2026-12-05)

**PATCH.** Four skills get shorter: reasoning moves from `curate`, `review-changes` and `update-drift` into their rationale files, and three steps that never caught anything are retired. All of it sits inside existing files. No consumer has to act and nothing new is added, so rule 2 of `templates/release.md` Step 2 fires, on the v1.54.1 precedent.

Adopter-facing size: −3224 bytes (`templates/`, measured against v1.56.0).

### `update-drift`: three passages leave the skill

Step 3's collapsed fallback for a transforming installer becomes one sentence and a link to `docs/rationale/update-drift.md` § Step 3, which already held the method; its worked example moves there too. The "Do not" list keeps only its install rule; the other four bullets restated Steps 0, 4 and 6 and the opening line. Step 0 drops an anecdote that no step reads. The skill shrinks by 865 bytes (`wc -c`).

**Consumer notes.** No action required. An adapted copy can keep the old text; no rule changed.

### `review-changes`: the round cap's reasoning leaves the skill

Step 5's round cap keeps its rule and drops the paragraph on why. That reasoning, and when to re-open the cap, was already in `docs/rationale/review-changes.md` § Step 5, which the template's header comment links.

**Consumer notes.** No action required. An adapted copy can keep the old text; no rule changed.

### `curate`: probe-writing guidance moves to the rationale

Step 0 sub-step 3 carried two blocks needed only when writing a probe: the four ways an annotation passes while its claim is false, and the guarded example for a negative claim. They moved to `docs/rationale/curate.md` § Writing a verify command, which the step already links. The step keeps "run it once", the exit-status rule, and that a negative or a count is a state claim. It keeps one line for the target guard and the proxy warning, which a run needs without the link. The skill body is 672 characters shorter (`wc -m`).

**Consumer notes.** No action required. An adapted copy can keep the old blocks; no rule changed.

### `review-changes`: the adversarial lens drops its design notes

Two paragraphs in the adversarial lens prompt explained to the author why the rule exists. They were judged unnecessary for the reviewer, so they moved verbatim to `docs/rationale/review-changes.md`. The lens keeps the rule: report a claim that cannot be measured yet, do not register it, and the author logs it. The skill is 593 bytes smaller.

**Consumer notes.** No action required. An adapted copy can keep the old paragraphs; the rule is unchanged.

### Three steps retired: they never caught anything

A retirement pass (`audit-context` Step 8) searched the record for what each step of `curate`, `review-changes` and `audit-context` had caught. Three had caught nothing, and each class stays covered elsewhere:

- **`audit-context` Step 6, framework version drift.** `update-drift` does the same check at every session start.
- **`audit-context` Step 1's project-file threshold.** `curate` Step 0 item 6 checks the same numbers every session.
- **`review-changes` Budget.** Stating a ceiling and recording the cost never caught anything, and most runs skipped it. Its two lens-choice rules move to Step 2 unchanged.

Each retired step leaves a tombstone: re-add it only with a catch to point at. Step numbers are unchanged.

**Consumer notes.** No action required. A project that relies on `audit-context` for version drift should run `update-drift`.

## v1.56.0 (2026-11-26)

**MINOR.** `review-changes` Step 1 runs a new script, `scripts/review-baseline.sh` (#333), and `curate` treats a future `Last audit:` date as stale (#309). Also: the verify runner runs each probe in its file's repo (#305), `curate`'s fallback checks work under ugrep (#378), and lint rule 12 scans commit messages (#247). No consumer has to act: without a clone, the skill fetches the script. So rule 1 of `templates/release.md` Step 2 does not fire. A new script adopters run and a new behaviour make this MINOR, on the v1.55.0 precedent.

Adopter-facing size: −1881 bytes (`templates/`, measured against v1.55.0).

### `verify-runner.sh`: a probe runs in its file's repo (#305)

The runner ran every `<!-- verify: -->` probe in the directory it was started in. Run from the main checkout on a worktree's `CLAUDE.md`, a stamp probe read the main checkout's stamp and passed; from a sibling repo, every `git rev-parse` probe checked the wrong repo. Each probe now runs at the root of the repo that holds its file, and a `RUNS IN` row names any root other than the current directory. A linked worktree or submodule is its own root. A nested git runs at the outer root only when an outer ignore rule names its directory, as `/memory/` does for a `memory/` with its own history. A wildcard rule, such as a dotfiles `~` repo ignoring `*`, does not climb, so a clone under it stays its own root. Inherited `GIT_DIR` and `GIT_WORK_TREE` no longer decide where a probe runs. A file outside git runs in the current directory, as before.

**Consumer notes.** Run from the repo root, as `curate` Step 0 says, nothing changes. A probe that relied on running somewhere other than its file's repo now runs there instead; rewrite it with an absolute path. A script that parses the runner's output sees a new `RUNS IN` row. With a clone, `git pull` it; without one, `curate` fetches the new runner.

**Internal.** `tests/fixtures/verify-runner/` seeds a worktree, a nested ignored git and a file outside git, plus a clone under a repo that ignores `*`. A mutant for the change of directory, one for the climb and one for climbing on a wildcard each go red.

### `curate` and `audit-context`: a future `Last audit:` date (#309)

One adopter's audit, run on 2026-11-03, wrote `Last audit: 2026-11-10`. A future date reads as fresh, so `curate` did not prompt for the next audit until a week later than it should have. `curate` now treats a `Last audit:` date in the future, or one that is not a date, like a missing one. `audit-context` now takes the date it writes from the system clock, not from the model's sense of the date.

**Consumer notes.** If your memory index holds a future `Last audit:` date, the next `curate` should ask for an audit. Both checks are instructions to the agent, not a script; no fixture or seeded run has measured them.

### `curate`: two fallback checks work under ugrep (#378)

`curate` Step 0 checks a downloaded `gotcha-headers.sh` or `hypothesis-due.sh` with `grep -q '^. "$log"$'` (#268, v1.55.0). In a Claude Code shell, `grep` runs ugrep, which reads the `$` before `log` as an anchor. So the check refused every whole download and the run exited 127. That fails safe, but the fallback could not succeed where the skill mostly runs. Both checks now escape it as `\$log`. Both now accept the real script and refuse an empty copy under ugrep 7.8.4, GNU grep 3.12 and busybox 1.37. Fixture B checks cut-off copies under GNU grep only.

**Consumer notes.** Only `curate` without a clone is affected. Reinstall it, or in an adapted copy change `"$log"` to `"\$log"` in the two `# No clone?` checks.

**Internal.** Lint rule 24 now fails on an unescaped `$` before the end of a check text, unless the check uses `-qF`. #189 had closed this class with a one-off sweep; the rule measured matches with GNU grep, so it passed. Fixture cases A17 and A18 seed a mid-pattern `$` and an end anchor. Rule 24 and fixture B still run GNU grep, so other ugrep differences pass unseen. Reverting the fix makes the rule report all four sites.

### `review-changes` Step 1 runs a script (#333)

Step 1's baseline and size bash moved into a new `scripts/review-baseline.sh`, so the skill no longer carries it. The skill runs it from a framework clone, or fetches it and checks the download's last line. The script prints the four size terms, the changed files, and `ROOTFALLBACK=` and `BASE=` as its last two lines. The skill reads `BASE` from them. An empty size term now prints `none`. Two cases that read as clean now stop or warn. A branch with no history in common with the baseline prints `BASELINE UNRESOLVED (NO MERGE BASE)`. A bare repository exits 2.

**Consumer notes.** `/review-changes` now needs `scripts/review-baseline.sh`, from a clone of this framework, or it fetches it (`adopt.md`). Without either, Step 1 stops at its `BASE` guard instead of reviewing. A project that edited Step 1's bash keeps its copy until it takes this version.

**Internal.** `tests/fixtures/baseline-fallback/` now runs the script, and the skill's caller lines under four caller shell modes. It adds rows for a missing script, untracked lines from a subdirectory, each size term and file listing, a bare repository and an orphan branch. Each of its seven ablations mutates the script and goes red. So did eleven mutants of the size terms and listings that two reviews ran. The editor comments from `docs/rationale/review-changes.md` moved back beside their code.

### Lint rule 12 scans commit messages (#247)

**Internal.** A private name reached a public branch in a commit message: the file was fixed and `git commit --amend --no-edit` kept the old message. Rule 12 now also scans the messages of `origin/master..HEAD`, and a new `.githooks/commit-msg` hook refuses a message that names a listed project of 6 or more characters. The hook skips `#` lines, which git strips; rule 12 still reads a `-F` message that keeps them. `tests/fixtures/private-names/` seeds a leaking commit, an amend that keeps it, a name only in a branch line and a missing list. PR titles and bodies stay unscanned, because CI has no name list. No adopter-installed file changes.

## v1.55.0 (2026-11-26)

**MINOR.** `curate` and `savepoint` commit only lines the session wrote (#318), and `curate`'s four script fallbacks check the download (#268). No consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire. `curate` gains a commit rule it did not have, which is new behaviour, so this is MINOR on the v1.51.0 precedent. The candidate block was headed v1.54.2.

Adopter-facing size: −47 bytes (`templates/`, measured against v1.54.1).

### `curate` and `savepoint`: commit only lines this session wrote (#318)

Two sessions shared one checkout, and one session's commit after `/curate` took the other's uncommitted lines in `memory/MEMORY.md`. A per-file rule does not stop that: `curate` edits the same file. `savepoint` Step 4 now reads `git diff HEAD -- <path>` before each commit and commits a file only when every changed line is the session's own; it lists the rest and asks. `curate`, which said nothing about committing, says the same in Step 6. It is an instruction, not a script: uncommitted lines carry no author.

To pay for it, `curate` Step 4 points at Step 3 for closing a finished work item instead of repeating it, and drops the note on the retired doc sync checks (#367, recorded under v1.54.1) and a closing line; the header and introduction are shorter.

**Consumer notes.** No action required. To carry it into an adapted copy, copy the **If you commit** paragraph in `curate` Step 6 and the paragraph starting "In any git" in `savepoint` Step 4.

### `curate`: the four script fallbacks check the download (#268)

`curate` Step 0 fetches a script with curl when there is no clone: `gotcha-headers.sh`, `verify-runner.sh`, `hypothesis-due.sh` or `autoload-size.sh`. An HTTP 200 with an empty body ran as an empty script and exited 0, which reads as a clean result. Each fallback now uses the file only if its last line is the script's; otherwise the path still points at the missing clone and the run exits 127, which `curate` already says is not a result. `release`, `review-changes` and `update-drift` have had the same check since #265/#266.

**Consumer notes.** If you use `curate` without a clone of this repo, reinstall it, or copy the four `# No clone?` lines into an adapted copy. With a clone, nothing changes.

**Internal.** Lint rule 24 (`tests/lint/fetch-validates.sh`) fails on an unchecked fetch, and on check text that does not match the script's last line or also matches an earlier one.

## v1.54.1 (2026-11-25)

**PATCH.** Two `curate` steps that caught nothing here are retired, inside existing files. No consumer has to act and nothing new is added, so rule 2 of `templates/release.md` Step 2 fires, on the v1.52.1 and v1.52.2 precedents. The candidate block was headed v1.55.0; the diff classifies as PATCH.

Adopter-facing size: −1758 bytes (`templates/`, measured against v1.54.0), all in `curate` and paid on every `/curate` run.

**Internal.** `CLAUDE.md` gains sentence and paragraph limits for new internal prose, from ASD-STE100, with no compliance claim (#369).

### `curate`: two steps retired for no catch (#367)

`curate` Step 0 sub-step 4 (index self-consistency) and Step 4's doc sync checks (project file Architecture, Key Commands, runbook) are retired. Each was preregistered on 2026-11-15 to be kept only if it caught something in 2 of the next 8 `curate` runs in this repo; after three runs neither had a catch, and the engineer chose to cut now rather than wait, and without the adopter ask (#308) that #367 proposed (H-036, H-037). The evidence is from this repo only. The work-item check, formerly 4.4, stays as Step 4, and the report's "Doc sync" line becomes "Work items". `docs/GUIDE.md`, the guide diagrams and the rationale follow.

**Consumer notes.** No action required: an installed `curate` keeps working. To carry the cut into an adapted copy, make three edits:
- Step 0: replace sub-step 4 with `4. **RETIRED** (index self-consistency, #367).` Keep the numbers of sub-steps 5 and 6, because other text cites them.
- Step 4: rename `## Step 4 — Doc sync check` to `## Step 4 — Work-item check`, delete items 1–3 and keep item 4.
- Step 6: delete the **Index self-consistency** line and replace **Doc sync** with **Work items**.

Re-add either check only with a catch to point at.

## v1.54.0 (2026-11-20)

**MINOR.** A new user-global skill, `savepoint`, for the cheap step between "task done" and clearing the context. No consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire; a new template is a new artifact, so rule 2 makes it MINOR, on the v1.40.0 precedent (`templates/review-profile.md`).

Adopter-facing size: +7398 bytes (`templates/`, measured against v1.53.0): `savepoint` +6701 (paid only when it runs), `README` +507, `project-file` +190 (one Before You Start row, paid every session).

**Consumer notes.** Nothing breaks. To adopt: install `.claude/skills/savepoint/SKILL.md` user-globally (Claude Code) or keep `templates/savepoint.md` as a task-boundary prompt; add the Before You Start row "A task is done, before clearing the context"; then run it once and approve the `## Savepoint` block it proposes for your project file. A current copy contains the strings `Handoff lives in:` and `never "safe to clear" on a commit that did not happen`.

**Internal.** The session-start ratchet baseline moved from `tests/lint/autoload-baseline.tsv` to the gitignored `memory/` (#362); this repo's `CLAUDE.md` gains its own `## Savepoint` block.

### New skill: `savepoint`, a cheap handoff between tasks (#363)

`templates/savepoint.md` (user-global; reference install `.claude/skills/savepoint/SKILL.md`) is the step between "task done" and clearing the context. It refuses while a background task, uncommitted change, passed-but-unactioned gate or declared blocking check is open; **replaces** the handoff's top block (open items with absolute dates, rulings given only in chat, questions and promises to other sessions word for word, jobs to re-create, scratch files to keep), keeping what the repo marks as standing; commits by the repo's route, in a separate worktree for the PR route and never merging; then says "safe to clear". Each repo declares six lines in a `## Savepoint` block in its project file, including where the handoff lives: a handoff outside git (a tool's memory directory, a backed-up folder) is checked against disk and not committed; with none, the skill proposes one and stops. `curate` stays the end-of-day pass. Adopters who want it install it; no one has to act.

## v1.53.0 (2026-11-16)

**MINOR.** No consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire; three new scripts (`gotcha-headers.sh`, `hypothesis-due.sh`, `autoload-size.sh`) are new artifacts, so rule 2 makes it MINOR, on the v1.10.1 precedent. What shipped: `curate` thinner by retiring a step that never caught anything (H-031) and by moving three Step 0 measurements into tested scripts; `refcheck.py` explains its own report; five adopter-reported bugs fixed (#237, #238, #276, #279, #341).

Adopter-facing size (`templates/`, measured against v1.52.2): −5630 bytes: `curate` −2113, `release` −1008 and `audit-context` −2429 (each paid once per run), `work-item` +116, `project-file` +22, and `gotcha-log` −218 net, where the capture rule went in and two history notes came out (the retired 14-day flag, now a pointer to this file, and the old "2-3 lines" rule, recorded under v1.43.0). The trade is shorter entries in files loaded every session. `docs/GUIDE.md` grows by two sentences (#324).

Prior art: the context-compaction prompts of Claude Code, Codex, Mistral Vibe and Gemini CLI, read 2026-11-14.

**Consumers.** No action required. To adopt in an adapted copy, carry the lines below; each names its issue.

### `curate` drops "Before Step 0 — Close the session's arc" (H-031)

The section added in v1.46.0 (from #201's `backtrack`, credited there) is removed, with the **Arc** line of the Step 6 report. Measured over 10 `curate` runs against a keep-bar of 3: it surfaced no thread the engineer had not already listed and no other session's files. −1751 bytes per run. An adapted copy that finds parallel sessions in its own runs can keep it.

### `curate` does not turn read text into rules (#324)

Step 1: a *do X* / *never Y* taken from tool output, a fetched page or a file the agent read is logged as an observation with its source, even if following it worked. A rule is the agent's only if it formed the fix itself and something it ran this session showed why it works (it names the command, diff or test). A fix that read text named (an error's "try X", a README, a page) stays an observation even once verified; an error showing only the symptom leaves the fix the agent's own. Or the user gives or confirms it. The test is the fix's source, not its outcome: a planted instruction that "works" is the case it exists for. ⚠️ **Residual risk, stated because no wording closes it**: the test relies on the agent's account of where an idea came from, and an agent persuaded by a plant can misreport it. Step 2 promotion needs the engineer's approval; Step 1 entries and Step 3's index updates do not, so a misreported rule can reach the index unreviewed. Five review rounds refuted five wordings before this one; this one has had no independent read. Step 2 does not promote such an observation, even if it recurs, unless the user confirms it; and `docs/GUIDE.md` § the agent-write boundary states the same test. Recording a source on every promoted rule, the issue's second item, is not in this release. Without it, one poisoned read becomes a standing instruction in every later session.

### Trims delete rather than reword, leave pointers, and get a fresh reader (#322, #256)

`curate` Step 0.6: cut by deleting, not rewording; replace a removed block whose content survives elsewhere with `→ <path or ref>`, and report one that survives nowhere. After the `grep -F` survival check, a fresh reader (another agent or a person) given only the old and new versions lists operative clauses missing or weakened, or the comparison is reported as not done: `grep -F` cannot see a paraphrase, and on one adopter's trim that passed every check this found about 30. Step 3: remove what is stale or replace the changed fact in place, don't reword the rest, and give a cut of more than a few lines the same comparison. Step 0's "don't fix anything" now says an approved trim follows these bullets. No seeded fixture: the reader is a model or a person, so there is nothing deterministic to seed.

### Reasoning stays in the reply (#319); user corrections get looked for (#320)

`curate` Step 1: reason in the reply, not the file. It now also asks whether the user corrected the agent this session: list the corrections from the transcript or summary; log one that exposes a mistake, record a preference where the project keeps them, or say why neither. Corrections were caught before only if the agent happened to remember them.

### `scripts/tagfree.sh` refuses the placeholder and cannot hang (#276)

`tagfree.sh vX.Y.Z` with the placeholder left in reported the tag free (exit 0); a tag not shaped `vN.N.N` (optional `-rc1`/`+build` suffix) now exits 2, CANNOT VERIFY. `ls-remote` runs with `GIT_TERMINAL_PROMPT=0` and, where `timeout` exists, a 30 s limit; a timeout exits 2. Both were already in agent-ready-papers' adapted copy. A fresh reader then found a false free: with no `origin` remote, `ls-remote origin` read a `./origin` directory as the remote. The script now resolves origin's URL first (exit 2 if none) and rejects a name `git check-ref-format` refuses (`v1.2.9-a..b`).

### `curate` Step 0 says CANNOT MEASURE instead of 0 (#238)

The read-surface command printed `0` when `memory/` and `docs/work-items/` are absent (a layout using a tool's own memory directory), which read as under budget. It now prints `CANNOT MEASURE`, and the step says to point the command at the project's real roots. +270 bytes.

### `curate` Step 1 files a gotcha where the log says (#237)

A new entry goes at the top of a log that says it runs newest-first, else above its **first** index heading (`^#+ (Promoted|Mechanized)`), else at the end. "Above `^#+ Promoted`" filed entries below the Mechanized table in a newest-first log whose Mechanized section comes first. The split check now counts both headings. +83 bytes.

### `refcheck.py`'s gitignored-directory example is stable (#341)

The "e.g." reference under RESOLVED INSIDE A GITIGNORED DIRECTORY was picked in hash order, so identical runs printed different rows and two reports could not be diffed. It is now the smallest hit. Fixture T76 checks the row across eight hash seeds; it fails on the old code.

### `refcheck` SPEC names the linked-worktree skip (#279)

`SPEC.md` now lists a fourth cause of `UNRESOLVED`: the target exists only in one of the repo's own linked worktrees, which the walk leaves out and the report lists under `LINKED WORKTREES NOT SEARCHED`. It also states the remaining gap (worktrees of a `--separate-git-dir` repo, or nested ones, are still walked). Documentation only.

### Capture happens when found, and before compaction (#326, #323)

`templates/gotcha-log.md` now says when Capture happens: when the problem is found, since a context compaction before session end loses it; write pending entries before one, and ask its summary to keep the user's corrections verbatim. The project file's gotcha-log row adds "log a fix when found". This goes where capture is described rather than in `curate`, which runs after any compaction; the issues' `templates/README.md` rows are not added.

### Savepoints quote the ask (#321)

`templates/work-item.md` Current Status: quote the ask the next step serves, verbatim from the user's message and dated.

### `curate` sub-step 6 runs `scripts/autoload-size.sh`; the verify runner flags two probe shapes

Sub-step 6 now runs a shipped script on the auto-loaded set (project file first, then the rest; `--instructed` files are listed, not summed). It sums characters against the 35k soft target, flags a project file over 15k or an empty one, and measures table padding (spaces beside pipes, delimiter dashes, fenced blocks excluded). Near or over budget (from 31.5k characters, a stated choice) it prints the order to work in: formatter padding, narrative footers, the trim rules, then the engineer. Exit 0 under the soft target, 1 at or over, 2 a file it could not read or count, never a short total. The over-budget bullets leave the skill; the trim rules stay, now including the protected-sections rule, because Step 3's trims use them under budget too. `curate` −463 bytes. `adopt.md` lists the script.

`scripts/verify-runner.sh` prints a note under a probe written `&& echo X || echo Y` (exits 0 either way) or as a recursive grep on an absolute or variable path with no `[ -d ]`/`cd … &&` guard, and a closing `! NOTE (N)` line. Notes, never dispositions. Sub-step 3 keeps its examples: a fresh reader showed they are needed when writing a probe, before the runner runs it. Zero notes across six repos' real probes.

Review: a fresh reader (old vs new `curate` plus the scripts' output) and two lens rounds; every finding fixed, each with a fixture row (autoload-size A1-A11, verify-runner N1-N3b).

### `refcheck.py`'s report explains itself; `audit-context` Step 4 −2.5k (#332)

Step 4's prose describing the report (the rung key, the section list, the worktree, shape and extension notes, why the third outcome stays separate) moves into the checker's output. Each legend prints only when its section has members, and the exit-2 reporting note only on an exit-2 run, so an audit pays for an explanation only when it has something to explain. Step 4 keeps what the agent acts on: the verdict is the outcome, an undecided reference is neither a defect nor a pass, keep every printed section in the report, carry `UNCONFIRMED` to Step 9, and the exit-status gate. On this framework's own run the output grows 282 characters (the rung legend); the skill shrinks by 2475 bytes, paid once per audit. A fresh reader comparing the old Step 4 with the new Step 4 plus the output found four losses (two dropped "report it" instructions, the gate idiom printed only on exit-2 runs, an overclaim); all four are fixed. The legends are now normative and asserted by fixture rows L1-L5b, which include absence checks where a legend must not print.

### `refcheck.py` prints a summary by default (#306)

`PATH SHAPES NOT EXTRACTED`, both `SKIPPED` sections and `LINK URLs NOT CHECKED` now print their header and count only, marked `(rows listed with --verbose)`; `--verbose` restores the full listing. `FINDINGS`, `UNCONFIRMED` and `RESOLVED BELOW RUNG 1` list in full either way (Step 4 keeps lower-rung resolutions visible, for wrong-twin spotting), and the verdict and exit codes are unchanged. On this framework's own Step 4 run the report drops from 3.5k to 2.0k characters, paid on every audit and every liveness re-run. Step 4 says the shapes section *counts*; its code-block comment repeated the next paragraph and is gone (−71 bytes). Fixture rows S1-S3 hold the default to `--verbose` and a mutant that summarises `FINDINGS` is caught; the existing rows run with `--verbose`. A caller that parsed the hidden rows needs `--verbose`. The trade: a wrongly placed `<!-- placeholder -->` or deletion marker was visible only as a listed skip, and by default is now only counted; `SPEC.md` records it.

### `refcheck.py` proves itself alive; `audit-context` Step 4 drops the manual seed

Every run of the Step 4 checker now seeds its own breaks in the same pass: a fabricated local path and, when a real neighbour is reachable, a throwaway neighbour repo with a random name holding one present and one absent path, which only a rung 4 that searched it resolves and misses correctly. It prints `LIVENESS` when all are ruled correctly, strips them from every section, and otherwise exits **70** (`CHECKER NOT ALIVE`), overriding the verdict; a seed that cannot be written also exits 70. Step 4 told the agent to do both by hand on every audit. Step 4's exit codes and Step 9's report name the 70 case. The seed is kept outside the audited tree, so a `TMPDIR` inside the repo does not fail a healthy run. Fixture cases T70/T70b/T71/T75 and mutants T72-T74 (rung 4 skips, searches nothing, lists nothing), each shown to fail with the behaviour removed; ablation A3's kill set widened from one row to eight, because the rung-4 seed now catches that mutant too.

A caller that treated any non-zero exit as failure is unaffected; one that matched exit codes 0/1/2 exactly sees 70 only when the checker is broken.

### `curate` sub-step 2 runs `scripts/gotcha-headers.sh`

The gotcha log's headings and Promoted rows, with the entry count reconciled against `**Problem**` lines, now come from a shipped script instead of a grep + awk + grep the agent re-derived. Exit 0 reconciled, 1 not (it names the lines), 2 nothing examined. Promoted rows inside a comment count, because adopters fill in the template's commented table: on 37 real logs the old extractor and the script agree on 36, and on the 37th the script finds the 7 rows the old one missed. Fixture `tests/fixtures/gotcha-headers/`. To adopt in an adapted copy: replace sub-step 2's extractor block with `bash "$GH" <log>`; a current copy contains `gotcha-headers.sh`.

### `curate` sub-step 5 reads `scripts/hypothesis-due.sh`, not the hypothesis log

+569 bytes in `curate`. It replaces reading the whole hypothesis log on every `curate` run: 25.4k → 5.1k on this framework's own log, 7.5k → 1.2k and 8.8k → 3.8k on two adopters'.

The new script prints each entry's heading, Review-by, trigger and status lines, the open and dormant counts, and flags a past date, a condition to check (alone or as "date or condition, whichever is first"), and a status that says triggered, so the agent reads only the entries that are due. A log it cannot read as one (no `###` heading, an unclosed comment or fence) exits 2 rather than reporting 0 open. It accepts the field spellings seen in the wild, including inline labels (`**Trigger.** … **Review by** 2026-12-31.`), which a first draft missed on a downstream log (11 of 12 entries reported as lacking a Review-by). A past date is flagged as a question, since a Review-by line can carry other dates. Fixture `tests/fixtures/hypothesis-due/`: 25 cases, 25 ablations; output byte-identical under mawk and busybox awk (gawk and macOS awk not tested). `adopt.md` lists the script with the other two `/curate` needs. The curl fallback runs the download unchecked, as the other two do (#268).

A clone or the curl fallback supplies the script, as for sub-step 2.

### `curate` Step 0 drops text that lives elsewhere

−364 bytes in `curate`, paid every session end. Deleted: "zero commands extracted is a defect", which `verify-runner.sh` prints itself; a sentence that pointed at the scoring rules a second time; three adopter anecdotes in sub-step 6, moved to the curate rationale. No instruction changed. A fresh reader ruled on a larger cut: the four ways a probe passes while false, the guarded-probe template, the fenced-examples rule, the padding bullets and the entity-pass note each change what an agent does when the rationale is not at hand, so they stay.

## v1.52.2 (2026-11-06)

**PATCH.** One `review-changes` change inside existing files: no consumer has to act and nothing new is added, so rule 2 of `templates/release.md` Step 2 fires, on the v1.10.1 precedent. `templates/` shrinks by 2360 bytes, paid on every `/review-changes` run.

**Consumers.** No action required. If you adapted your copy of `review-changes`, the bash blocks work with or without the comments. To take the saving, delete the reasoning comments inside them; a current copy no longer contains `# Every arm ends in a success`.

### `review-changes` drops the reasoning comments from its bash blocks

The comments explaining why the blocks are written as they are go to `docs/rationale/review-changes.md`, word for word and tied to the lines they described. An agent running the blocks does not read them for anything; the code and everything the blocks print are unchanged.

## v1.52.1 (2026-11-06)

**PATCH.** Two `curate` changes and one archive correction, all inside existing files: no consumer has to act and nothing new is added, so rule 2 of `templates/release.md` Step 2 fires, on the v1.10.1 precedent. `templates/` shrinks by 2021 bytes, nearly all of it paid on every `/curate` run.

**Consumers.** No action required to keep working. If you adapted your copy of `curate`, two edits in Step 0 carry the changes: the Promoted-table extractor should contain `sub(/ .*/,"")` and no `$(0)`, and "Writing a verify command" should contain `#writing-a-verify-command`. For a log with an archive beside it, moving that file into an `archive/` folder is what makes the read-surface saving show.

### Gotcha archive moves to an `archive/` folder (#274)

`templates/gotcha-log.md` and `docs/GUIDE.md` said to archive resolved entries to `gotcha-log-archive.md` beside the live log, but `curate` Step 0 excludes only `archive/` folders from its read surface, so the archive pass showed no saving. In one adopter, 130,794 chars with the archive beside the log against about 56k with it moved. The destination is now `gotcha-log-archive.md` in an `archive/` folder beside the log, and pointers between the two use repo-root paths. If your log is in `memory/` and you already archived beside it, move the file to `memory/archive/` and update the pointers. A log in `docs/` is outside that measurement, so nothing changes for you unless you want the tidier layout.

### `curate` no longer depends on `$(0)` surviving skill-argument substitution

`curate` Step 0's Promoted-table extractor used `$(0)`, whose survival rests on an undocumented substitution grammar. It now takes the heading level with `sub` and bare `length`, with no positional field. Same output on all 411 gotcha files in the maintainer's estate, 130 of them with a Promoted table, on mawk and busybox awk; gawk not tested. No adopter action beyond taking the skill update.

### `curate` links to the probe-writing rules instead of carrying them

`curate` Step 0 carried every rule for writing a `<!-- verify: -->` command, paid on each run but needed only when writing one. It keeps "run it once" and "print on success, fail with a non-zero exit", and links to `docs/rationale/curate.md` § Writing a verify command for the rest. An agent that cannot reach the link writes the probe, runs it, and says so in its report.

## v1.52.0 (2026-11-04)

**MINOR.** New guide pattern: delegated sessions. The session you talk to decides; workers with narrow briefs do the work. No existing consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire; a new documented pattern is rule 2.

Adopter-facing size: +166 bytes, the `audit-context` note below.

**Why it matters.** In three large adopter repos (25 sessions each), the median session peaked at 190k–270k tokens of context. The framework's own files were under a tenth of that; command output alone was roughly a third to a half. Curating persistent context cannot reach that. Moving the work out of the session you talk to is meant to; whether it does is being trialled.

**Consumers.** No action required.

- **Delegated sessions (`docs/GUIDE.md` § "Delegated Sessions: Decide Here, Work Elsewhere").** The new section describes moving the work into worker sessions. It covers two boundaries: a decision charter between the user and the lead session (what is always the user's, plus one batched report per session), and a brief between the lead and each worker (goal, the Before You Start rows to read, what's ruled out, what to return). It also covers when not to delegate. The problem is measured. Whether delegation lowers peak context is still being trialled, and whether it improves results is a hypothesis. A lead approves only after an independent review, the outcome EXP-007's rule set: 3 of 21 proposals approved by the lead held a false claim or lost a warning. Briefs name where each output must land. The "Two Kinds of Context" and "Session strategy" paragraphs and the `README.md` TL;DR now link to it.

**Also fixed.** `refcheck.py` no longer reads a linked worktree of a repo with a plain `.git` directory as a second copy of its files (#277).

**Why it matters.** One session's temporary worktree could turn another repo's audit from CLEAN to DEFECTS with a false `COLLISION`, and the audited repo's own worktrees misfired the same way.

**Consumers.** No action required. A new `LINKED WORKTREES NOT SEARCHED` section names what was left out, so a reference that exists only on such a branch now reads as unresolved rather than resolved. Submodules, bare layouts, copies of a worktree and other repos' worktrees are still walked. So are worktrees of a `--separate-git-dir` repo, or nested in a linked worktree: those can still report a false `COLLISION`, as before. `templates/audit-context.md` and its skill install gain a short note on that section; an adapted copy should contain the string `LINKED WORKTREES NOT SEARCHED`, and works without it.

## v1.51.0 (2026-11-03)

**MINOR.** `curate` now says when `audit-context` is due, and four skills run shipped scripts instead of carrying long embedded code (`scripts/md-structure-check.sh`, `scripts/pin-scan.sh`, `scripts/tagfree.sh`, `scripts/stampcheck.sh`). No existing consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire. The `Last audit:` nudge is new behaviour, so this is MINOR, as v1.50.0 was. Adopter-facing size: `templates/` shrinks by 8,919 bytes since v1.50.0, most of it code that moved into `scripts/`.

**Consumers.** No action required. An adapted skill that kept its embedded code keeps working; each entry below names the marker string for the new form. A skill run without a clone of this framework fetches the script it needs. Until an audit writes the memory index's `Last audit:` line, `curate` lists `audit-context` under Action needed.

- **`review-changes` Step 1.5 runs a script instead of carrying its awk program (`templates/review-changes.md`, `.claude/skills/review-changes/SKILL.md`, new `scripts/md-structure-check.sh`).** The program moved byte-identical; run over the 118 markdown files in this working tree (gitignored `memory/` included) plus four seeded defects, old and new print identical output. The skill pipes its changed-file list to the script, which prints findings and the count of files examined; its known false positives and blind spots moved to the script's header. `review-changes` shrinks by 4,727 bytes, paid on every review. Two past defect classes go with the embedding: skill arguments substituted into the awk (#77), and a copied block that did not parse (#105). Adopters need a clone of this framework, or fetch the one file (the curl line is in the step), as `/curate` already does for `scripts/verify-runner.sh`. An adapted `review-changes` that kept the old program keeps working; marker string for the new form: `md-structure-check.sh`.
- **`update-drift` Step 0 runs `scripts/pin-scan.sh` instead of carrying its matcher and reconciliation blocks (`templates/update-drift.md`, `.claude/skills/update-drift/SKILL.md`).** The three matchers and the `(file, framework)` reconciliation moved unchanged. **Parity**: over the 87 project files `find ~/repos -maxdepth 5 \( -name CLAUDE.md -o -name AGENTS.md \)` found on one estate, old blocks and script agree once the script's new `--- reconciliation` label line is set aside: 61 identical, and 26 differing only by a new `SINGLE OPERAND` line (the skill already called a single-operand run a finding; the script now says so). **Other changes**: a failed matcher exits 2 instead of only printing `MATCHER FAILED`; operands are a quoted array, so a path with a space no longer breaks a matcher, and one starting with `-` gets a `./` prefix; given only the project file, it adds `docs memory .claude templates`; the zsh `setopt` line goes, since the script runs in bash. The call ends in `|| echo "pin-scan exit $?"` so `set -e` cannot close the shell, and the fetch fallback checks the download's last line, as in `release` and `review-changes`. `tests/fixtures/drift-handoff/` runs the script, adds a case that an unstamped mention is listed, and adds an ablation for the exit status. `update-drift` shrinks by 1,451 bytes. An adapted `update-drift` that kept the blocks keeps working; marker string for the new form: `scripts/pin-scan.sh`.
- **`review-changes` Step 1.5 rejects a fetched checker that is empty or cut off (`templates/review-changes.md`, `.claude/skills/review-changes/SKILL.md`).** With no clone, the step downloads `scripts/md-structure-check.sh`. An HTTP 200 with an empty body ran as an empty script, printed nothing and exited 0, so a broken table read as a clean change, with no file count to give it away. The download is now used only if its last line is the script's; otherwise the step runs a missing file and exits 127, which it already documents as "no check ran". The fetch also gets a 10-second timeout, which on expiry ends the same way. Measured once by hand, not by a fixture: with a stand-in `curl` that writes an empty body, and a repo holding a three-cell row under a two-cell table, the old block printed nothing and exited 0, and the new one exits 127. Same fix as `release` Step 3's fetch. +154 bytes.
- **`release` Step 3 runs `scripts/tagfree.sh` instead of carrying the 37-line `tagfree` function (`templates/release.md`, `.claude/skills/release/SKILL.md`).** Logic unchanged (`return` became `exit`); the old function and the script print the same line and exit status on six states (no tag given, local tag, remote-only tag, a branch named like the tag, free, remote unreachable). The step keeps the guarded call and the rule that exit 2 is STOP. With no clone it fetches the script, as `review-changes` Step 1.5 does; if that fails, or fetches a file whose last line is not the script's (an empty or cut-off 200 would otherwise run and pass), it prints `CANNOT VERIFY` and exit 2, not 127. The script cannot hit the substituted-argument trap (#77) that made the function write its argument braced. `release` shrinks by 1,070 bytes. An adapted `release` that kept the function keeps working; marker string for the new form: `scripts/tagfree.sh`.
- **`curate` Step 0 runs `scripts/stampcheck.sh` instead of carrying the 39-line `stampcheck` function (`templates/curate.md`, `.claude/skills/curate/SKILL.md`).** Logic unchanged (`return` became `exit`); the old function and the script give identical output and exit status on five states (match, drift, no stamp, `FRAMEWORK` unset, unknown tag). One fix rides along: a missing skill printed `CANNOT VERIFY` before a later skill's `DRIFT`, and the runner scores on the first line, so the drift read as undecided; undecided lines now print last. The documented probe is guarded, so a missing clone yields CANNOT VERIFY, not exit 127. The bullet keeps the rule (derive the version from the stamp, compare with the reference install) and names the probe command. `curate` shrinks by 2,121 bytes, paid on every curate. An adopter whose probe calls a pasted `stampcheck` function keeps working; marker string for the new form: `scripts/stampcheck.sh`.
- **`curate` says when an audit is due (`templates/curate.md`, `templates/audit-context.md`, `templates/memory-index.md`, both skill installs, `docs/GUIDE.md`).** `audit-context` was monthly by calendar, and nothing reminded anyone: across 31 adopter repos on one estate, 13 had no commit naming an audit since August or earlier, and 7 had none at all. `audit-context` Step 9 now sets `Last audit: YYYY-MM-DD (<verdict>)` after the memory index's first heading on every completed run, whatever the verdict, so a project whose audits always end *coverage incomplete* is not nagged forever. `curate` Step 6 lists the audit under Action needed when that line is missing, `never`, or more than 30 days old, and never runs it. The index template starts at `Last audit: never`. To stay within the size budget, `templates/audit-context.md` loses the header paragraph that restated its first line, and its "Complements `/curate`" sentence goes from both copies; the index template's "Monthly: audit everything" goes, since `audit-context`'s first line now carries the cadence. Adopter-facing size: `templates/` -12 bytes; the skill installs grow, `audit-context` by 96 bytes and `curate` by 120, because the cut header paragraph only ever lived in the template. An index without the line, including one in a gitignored `memory/` on a fresh clone, gets the nudge until an audit writes one. New behaviour, so MINOR. Marker string: `Last audit:`.
- **`README.md` and `docs/GUIDE.md` version lines read 1.50.0 (#246).** Both had said 1.46.0 since v1.46.0, so v1.47.0 through v1.50.0 all shipped with the old number. Lint rule 21 (`tests/lint/template-stamp.sh`) now checks both lines the way it checks template stamps. Seeded case B1 in `tests/fixtures/template-stamp/` and ablation A4 prove it catches a stale line.

## v1.50.0 (2026-10-27)

**MINOR.** `review-changes` no longer runs the full battery on a large diff that touches only LOW files, and the review profile gains an optional `Reviewer model` section. No existing consumer has to act, so rule 1 of `templates/release.md` Step 2 does not fire. Both are new behaviour, so this is MINOR, as v1.43.0 was when it added optional profile sections. Adopter-facing size: +592 bytes: the gate row and the Step 2 sentence (+240), and the new profile section (+352).

**Consumers.** No action required. A profile without `Reviewer model` works unchanged, and lenses run on the session's model, as before. An adapted `review-changes` takes the change by three marker strings. In the magnitude gate's `> 200` row: `unless no file is MEDIUM, HIGH or Unclassified and no carve-out applies`. In Step 2: `Reviewer model`. In Step 1: `four optional, additive sections`.

- **`review-changes` magnitude gate (`templates/review-changes.md`, `.claude/skills/review-changes/SKILL.md`).** Every diff over 200 lines got the full battery, whichever tier its paths fell in. In one adopter, 278 lines of research notes cost four lenses and ~230k subagent tokens. A diff with no MEDIUM, HIGH or Unclassified file now gets one adversarial pass at any size, unless a carve-out applies. ⚠️ **What it gives up:** the size rule was the only backstop for a profile that tiers normative files as LOW. Keep LOW for files where a defect costs a re-read.
- **`Reviewer model` (`templates/review-profile.md`; read in `review-changes` Step 1 and Step 2).** This optional section sets a model per lens, keyed by lens name, with a `default` entry. Step 2 runs each lens, the single pass included, on the model named for that lens, else on `default`, else on the session's model. The framework's one comparison could not tell a mid-tier model from the strongest one apart, because both caught every seeded defect. The section says so.

## v1.49.2 (2026-09-26)

**PATCH.** A refinement of an existing step only; nothing new to adopt, so the third row of `templates/release.md`
Step 2 applies, per the v1.10.1 precedent. `curate` Step 1 now says where a new gotcha entry goes and how to check
the insert did not split another entry. Adopter-facing size: +131 bytes, that instruction.

**Consumers.** No action required. An adapted `curate` takes the change by its marker string
`grep -cE '^#+ Promoted'` must not change.

- **`curate` Step 1 says where a new gotcha goes (#233).** "Append a new entry" gave no position, and the template log
  ends in its `## Mechanized` section. An insert that found `## Promoted` as a substring matched a quotation in an entry
  body and split that entry in this repo's log; the Promoted-table read then returned 0 rows. New entries now go above
  the Promoted heading, found as a line start (`^#+ Promoted`), and `grep -cE '^#+ Promoted'` must not change. A split
  raises it; the header and `**Problem**` counts do not catch a split, since each still rises by one. Step 0's two
  v1.45.0 retirement notes are shortened; both keep their "do not re-add" guard. Adopter-facing size: +131 bytes.

## v1.49.1 (2026-09-26)

**PATCH.** A change to an existing artifact only; nothing new to adopt, so the third row of `templates/release.md`
Step 2 applies, per the v1.10.1 precedent. `audit-context` Step 2 stops recommending the memory index for a routing
pointer whose trigger can fire before the index is read. Adopter-facing size: +209 bytes, the Step 2 exception.

**Consumers.** No action required. An adapted `audit-context` takes the exception by its marker string
`unless the trigger's situation can arise before anything has loaded the index`.

- **`audit-context` Step 2 (#228).** "Navigational → memory index" gains an exception: when the trigger's situation
  can arise before anything has loaded the index, the routing pointer stays in the project file and the index copy
  is the one dropped. Dropping the project-file copy stranded a trigger in this repo, where the index loads only
  when the project file routes to it.

## v1.49.0 (2026-09-26)

**MINOR.** Adds behaviour and no existing consumer has to act, so rule 2 of `templates/release.md` Step 2 fires, as it
did for v1.48.0: `review-changes` Step 1.5 reports a shape it missed, under a new message, and `curate` Step 6 reports
constraint rows. One rationale figure changed unit. Adopter-facing size: net negative; see the offsetting thin below.

**`review-changes` Step 1.5 now catches the one-token emphasis form (#158).** A code span holding `**` inside a bold
run that closes on the same line reports, as `a code span holding ** in a bold span closed on this line`; the two-token
report now counts per bold run. Measured, not argued: prettier 3.8.1 corrupts that shape, and over 5,812 markdown files
the program went from 1 hit to 25, of which prettier 3.8.1 corrupts 20 when each line is formatted on its own. A span
holding `**` anywhere is now risky, not only one with `**` at either end, so `a**b` counts. A bold phrase spanning two
lines is the remaining blind spot, now named in Step 1.5's note in place of the one-token form.

**`docs/rationale/review-changes.md`'s review-cost figures were a reviewer's final context size, not its spend (#222).**
The maintainer ledger recorded the total the agent tool reports, which is the last turn. The rationale now says so and
gives spend measured from transcripts (~655k → ~476k → ~157k input-token equivalents per reviewer, across the round cap
and the skill thinning). The savings point the same way in spend; the magnitudes did not carry over.

**Offsetting thin (requested by an adopter session).** v1.47.0→v1.48.1 grew the four global skills by 4,614 bytes with
nothing cut. Reasoning that sat inline in code comments and prose, paid on every run, moved verbatim to
`docs/rationale/` behind a link: `review-changes` Step 1.5's awk comments, `update-drift` Step 0's matcher-adaptation,
known-holes and do-not-simplify reasoning, the comments in `curate` Step 0's stamp-check block, and one measurement in
`audit-context` Step 4. Every instruction stays in the skill; only the reasons moved. The four skill bodies are 4,508
bytes smaller than at v1.48.1, 106 bytes above v1.47.0 (`wc -c` on each `SKILL.md` against `git show <tag>:`). `curate`
Step 6 now also reports the constraint-row count (#183).

**Consumers.** `review-changes`, `update-drift`, `curate` and `audit-context` changed: refresh a global install, or re-copy the Step 1.5 program into an adapted one
(marker string: `holding ** in a bold span`). Expect new Step 1.5 hits on lines that a formatter at or below prettier 3.8.1
would corrupt; fix them by moving the code span out of the bold. If you budget reviews from the rationale's numbers,
measure spend from your own transcripts instead.

## v1.48.1 (2026-09-25)

**PATCH.** Changes to existing artifacts and documentation only; nothing new to adopt, so the third row of
`templates/release.md` Step 2 applies, per the v1.10.1 precedent. `audit-context` Step 4 names its three documents as
its whole scope, `docs/seeded-defects-and-ablations.md` gains a section on recording refusals, and the maintainer suite
gains its first cross-step fixture. Adopter-facing size: +382 bytes, the Step 4 scope sentence.

**Consumers.** No action required. An adapted `audit-context` takes the scope rule by its marker string
`Those three and no others`.

- **`audit-context` Step 4 scope (#117).** Names its three documents as the whole scope: a changelog, session log or
  ADR narrates, and running the checker on this framework's `CHANGELOG.md` (v1.36.1, 32 sibling repos reachable) reported 86
  findings, mostly quotations.
  A gotcha-log archive is not passed either. The gotcha log stays the one narrative document in scope.
- **First cross-step fixture (#113, maintainer infrastructure).** `tests/fixtures/drift-handoff/` extracts
  `update-drift` Step 0's matcher block (which defines `m()`) and its reconciliation block (which calls it) and runs
  them in one shell against a failing grep engine: the consumer must report `MATCHER FAILED`. Ablation A1 restores
  the consumer as `a92d33a` shipped it, which the #211 review found broken while each block was correct alone, and
  T1 catches it.
- **`docs/seeded-defects-and-ablations.md` (#123).** New section, "Recording what you decided not to do": record a
  refused behaviour as a seeded negative case that fails if the behaviour returns, with the reason in its comment.
  A refused idea with no behaviour to assert still needs a sentence where a reader will look.

## v1.48.0 (2026-09-25)

**MINOR.** Adds behaviour, and no existing consumer has to act, so rule 2 of `templates/release.md` Step 2 fires, as
it did for v1.47.0 (planned as a PATCH, reclassified from the diff). New: a **Superseded** outcome and loud matcher
failures in `update-drift`, a truth pass and a survival check in `curate`, an archive destination in `gotcha-log`, and
an INFO listing of project-local skill copies in the installer's `--check`. One shipped bug is fixed: under mawk,
`review-changes` Step 1.5 did not recognise a fence indented 2-3 spaces. Adopter-facing size: +6656 bytes, all new steps
and their stated limits; nothing was thinned this release.

**Consumers.** New adopters get everything. Existing adopters: installed skills keep working. Refresh the global
installs with `scripts/install-global-skills.sh` once `v1.48.0` is tagged. An adapted copy takes each change by its
marker string: `update-drift` — `MATCHER FAILED` and `command grep` (Step 0), `Superseded` (Step 2); `review-changes` —
`substr(bare, 1, 1) == " "` (the mawk fix) and ``match(rest, /`+/)`` (#159); `curate` — `checked YYYY-MM-DD` and
`grep -F` each; `audit-context` — `Name the unit`; `release` — `name the adopter-installed file`; `gotcha-log` —
`gotcha-log-archive.md`.

- **`update-drift` Step 2 (#156, #148).** A new **Superseded** outcome, for a change a later release in the same gap
  changed again. The Decline row now says to cite the upstream issue where one exists, not a version: a
  version-pinned note goes stale on the upstream's cadence, and nothing on the adopter's side notices. With no issue, the version is the only handle.
- **`update-drift` Step 0 (#137), and `curate` Step 0.** A subdirectory with its own project file and stamp is a
  separate adopter. Report it and run the skill there.
- **`update-drift` Step 1 and `release` Step 1 (#147).** A diff confined to the `framework:` stamp line is not an
  adopter-facing change, since every release bumps it. `update-drift` gives the command that tells the two apart.
- **`update-drift` Step 0 (#211).** The matchers run through `command grep`, so a shell function or alias running
  another engine cannot substitute it, and a grep exit of 2 prints `MATCHER FAILED`, in the matcher block and the
  reconciliation alike, instead of reading as "no pins" or shrinking the stamped side. ugrep 7.8.4 rejects matchers 1
  and 3 as too complex; the old `2>/dev/null || :` hid that. Absent operands are dropped before the search, so exit 2
  cannot come from one, and no operand at all stops the block rather than letting `grep -r` search the whole tree.
- **`update-drift` Step 0 known holes (#134).** A stamp split across lines escapes every matcher; only the
  reconciliation finds it.
- **`review-changes` Step 1.5 (#159).** The emphasis mask now pairs backtick runs by length, as CommonMark does,
  so a double-backtick span quoting the corruptible shape is one code span and no longer reports. Risky tokens in
  double-backtick spans inside real bold still do (fixture `t12`, ablation `A12`). Rule 14 ships no exemptions now;
  its fixture tests the mechanism on a seeded row.
- **Lint rule 20 (#160, maintainer infrastructure).** `bash -n` over every shell file under `tests/` and `scripts/`,
  where two of #160's four quoting breaks landed and rule 11 never looked. Seeded fixture `tests/fixtures/shell-parse/`.
  It parses only: a backtick pair in double quotes parses as a command substitution and is not caught.
- **Lint rule 21 (#171, maintainer infrastructure).** The scaffolding templates' `framework:` stamps must match a
  dated top `CHANGELOG.md` block, else the highest reachable tag, and that tag's own templates must carry its version.
  The v1.41.0 slip (stamps bumped after the tag) fails the first check before tagging and the third after.
- **`scripts/install-global-skills.sh --check <root>` (#145).** The estate scan also lists each project-local copy of a
  project-local skill (`release`, `test-verify-memory`) with its `agent-ready-projects vX.Y.Z` stamp, as `INFO`:
  never compared, never an issue, exit code unchanged. Those copies are the ones that load, and one drifted 20
  releases because nothing in the estate mentioned it.
- **Lint rule 20** now parses symlinked scripts too, skips a link to a directory and reports a dangling link as
  dangling (review findings).
- **Lint rule 22 (#195, maintainer infrastructure).** Every `~/` or `<repo>/.claude/skills/<name>/` install path in
  `docs/GUIDE.md`, `templates/README.md` and `adopt.md` must agree with `GLOBAL_SKILLS` / `LOCAL_ONLY` in the
  installer, and every shipped skill must be named. Scope words with no path are not read.
- **Lint rule 23 (#168, maintainer infrastructure).** In `docs/vv/verification-log.md`, a source whose step table
  records PARTIAL, NEEDS WORK or FAIL may not be rated VERIFIED, and no claim ID it names may be ESTABLISHED in the
  claim registry. Run on the pre-fix files it reports the Gloaguen block and S2-1, S2-3, S2-4.
- **`review-changes` Step 1.5 (#163).** The frontmatter comment no longer claims its residual cost is false
  positives only. Key-shaped prose (`Note: ...`) after a leading `---` silently loses every line up to the next
  `---`, and unrecognised frontmatter holding a fence loses the rest of the file. Both are named as blind spots and
  pinned in the fixture (`b14`, `b15`); no fix ships, since three are already recorded as refuted.
- **`curate` Step 2 (#183).** Constraint rows in the Promoted table (those stating current behaviour) are re-read
  for truth, not only counted, with `checked YYYY-MM-DD` noted in the Promoted-to cell; pattern rows state no fact
  and are exempt.
- **`curate` Step 0 sub-step 6 and Step 3 (#114).** Before trimming the project file or rewriting the memory index,
  name the facts it may not lose (version line, Hard Constraints' operative clauses, anything a verify probe reads)
  and `grep -F` each afterwards; a missing one is a finding, not an under-budget success.
- **`review-changes` Step 1.5: a fence indented 1-3 spaces is recognised under mawk.** The strip was
  `sub(/^ ? ? ?/, ...)`, which mawk 1.3.4 (Ubuntu's default awk) reads as one space, so a 2-space-indented fence
  was scanned as markdown. Now a `substr` loop; fixture `n14`. Found by review of #163's pins.
- **`templates/gotcha-log.md` Retire phase (#178).** A retirement destination: once a grep mostly returns resolved
  entries, move those resolved and dated before the current month to `gotcha-log-archive.md` beside the log.
  Select on the `[RESOLVED` prefix, never move `[OPEN]`/`[PARKED]`, keep the tables, and check that no heading or
  body line is lost.
- **`templates/gotcha-log.md` entry guidance (#179).** What to cut from a long entry (emphasis, self-narration,
  restatement) and what to keep (wrong and right values, mechanism, names, detection, the if/then rule).
- **`curate` Step 0 sub-step 6 and `audit-context` Step 1 (#179).** Both name the unit with every number: `curate`
  counts characters, `audit-context` bytes (higher by the non-ASCII share, 0.4-1.9% measured here), so one file can pass one and fail the other at 35k.
- **Lint rule 17 widened (#160, maintainer infrastructure).** A `#` welded to a word after `shopt`, `export`,
  `readonly`, `declare`, `local`, `typeset`, `trap`, `cd`, `umask` or a non-line-initial `set` is reported; `bash -n`
  passes all of them, including `arr=(a b)# x`. Quote-aware, and quiet on `=#`, `$#`, `${#` and a `#` inside a word. Fixture T11, N4, T12, A5.
- **`release` Step 1 (#192, H-015).** Before writing `Closes #N` for an issue filed against a skill, name the
  adopter-installed file that changed. It is a question to look, not a gate.
- **`curate` Step 0 sub-step 6 (#143).** Files the project file tells the agent to read every session are listed on
  their own line with their sizes, without claiming they are always read.
- **`gotcha-log.md` Promote phase (#182).** Word a promoted pattern without its first instance's domain, and check
  for an existing row first.

## v1.47.0 (2026-09-25)

**MINOR.** Adds behaviour, and no existing consumer has to act. `refcheck.py` prints a new section listing references
that resolve inside a gitignored directory (#154) and no longer crashes beside an unreadable directory. `curate`
proposes an archive pass above about 300k and flags a project file over about 15k characters. The project-file
template opens its Hard Constraints with a real rule. Rule 2 of `templates/release.md` Step 2 therefore fires. The
2026-09-25 handoff planned this as v1.46.1; it was reclassified from the diff at release. The adopter-facing size
fell: `templates/` is 18,981 bytes smaller than at v1.46.0, mostly from the thinning in #205.

**Consumers.** New adopters get everything. Existing adopters: installed skills keep working. Refresh the global
installs with `scripts/install-global-skills.sh` once `v1.47.0` is tagged. An adapted `curate` gains the archive pass
by taking the new Step 0 measurement line (`! -path '*/archive/*'`) and the paragraph after it.

### Lint rule 19 — a release that grows the adopter-facing surface says so (H-022)

Rule 8's size budget could always be raised, and was, 43 times, so it never limited growth. Rule 19
checks at release instead: when the top block is dated, the bytes of `templates/` are compared with
the previous release tag, and any growth must be stated in that block as `Adopter-facing size: +N
bytes`, with N exact. Maintainer tooling; adopters are not affected.

### `templates/audit-context.md`, `templates/update-drift.md`, `templates/release.md` — bodies thinned

audit-context 22.4k → 16.8k characters, update-drift 23.6k → 15.3k, release 21.2k → 15.2k. Code
blocks and step numbers are unchanged; narratives and issue histories moved to `docs/rationale/`.
Two instructions changed: audit-context's Unconfirmed bucket now points at Step 9, where it lives
(it said Step 8); release again says which version to propose for a first release.

### `templates/project-file.md` and `templates/curate.md` — adopter bloat measures

Adopter repos grow the way this one did. agent-ready-papers carries a 35k project file, 404k of memory and a 96k
gotcha log, against a 6.4k template. Three measures:

- **`project-file.md` Hard Constraints** starts with a real rule instead of a placeholder: lead with the point, no
  narrative. That file is loaded every session, and narrative is what grows it.
- **`curate` Step 0 sub-step 6** flags a project file over about 15k characters on its own, even when the auto-loaded
  set is under budget.
- **`curate` Step 0, above about 300k**, also proposes an archive pass: resolved gotchas, closed hypotheses, old
  session files and done work items move into an `archive/` folder beside them. The read-surface measurement now
  excludes `*/archive/*`, and was checked against a seeded tree (a folder merely named with "archive" is still
  counted). It proposes and does not move, in keeping with Step 0's "don't fix anything".

### Every fixture's ablations are UNSCORED over an already-failing run (#161)

v1.46.0 gave step15-tables this guard. The other 15 fixtures' `ablate` helpers (16 helpers) now get a one-line gate:
the suite's failure state is snapshotted at the first ablation, and if any seeded case had already failed, each
ablation prints UNSCORED instead of running. That is the suite-level rule the issue proposed: an ablation's PASS
means something only over an otherwise-green run. Seeded by breaking released-heading's candidate test: T1 fails,
and A1, which would have printed PASS beside it, now prints UNSCORED. Hand-written ablations outside a helper
(dollar-digit's A8, for one) are not covered. Maintainer tooling.

### `refcheck.py`: references that resolve inside a gitignored directory are listed (#154)

A generated build tree (`.next/`) answers lookups on the author's disk and not in CI: a false resolution, or a false
COLLISION when it holds a second copy. Git cannot tell that apart from project state kept out of git on purpose
(`memory/`), and a fix keyed on "ignored" was reverted on 2026-09-14 after it turned 27 findings into 87. So this
lists instead of ruling. A new section groups every rung-1, 1b and 2 resolution (and every collision candidate) that
landed inside a gitignored directory under the shortest ignored ancestor. The reader decides which is build output.
There are no new findings and the exit code is unchanged. `git check-ignore` skips tracked files, so a tracked
`dist/` is not listed, and outside a git work tree the section says it did not check. Seeded T68 and N62–N64; N62
fails when the tracked-file exemption is ablated. Rung 4 (sibling repos) is not covered. Review found that one
landed path outside the work tree made `check-ignore` fail the whole batch, which blanked the section under a false
"not a git work tree". It also found that a run with nothing resolving skipped the git check entirely. Repo-ness is
now decided once, up front, and out-of-tree paths are left out. Seeded N65.

### `refcheck.py` no longer crashes on an unreadable directory beside the audited repo

Without `--sibling-root`, the checker looks for neighbouring repos in the audited repo's parent and grandparent
directories. One unreadable directory there (common in `/tmp` on a shared or CI host) raised a `PermissionError`
traceback before any document was read. An unreadable directory now counts as "not a repo". This was found because
CI, which does not run as root, failed a new #154 case three times while it passed as root. Reproduced as an
unprivileged user: the previous checker crashes and the new one reports CLEAN. Seeded N66, which skips when run as
root.

## v1.46.0 (2026-09-25)

**MINOR.** Cuts what adopters pay per run: `curate` goes from 56.9k to about 25k characters and
`review-changes` from 43.5k to about 27k, and curate's verify runner now ships as
`scripts/verify-runner.sh`. Curate also gains a first section, adapted from @jwasys's #201, that
closes the session's arc before curating. Also ships twelve adopter-reported fixes (#202). No
existing consumer has to act, and there is a new artifact (the script) and a new behaviour (the
arc section), so rule 2 fires. Precedent: v1.40.0, when audit-context began running `refcheck.py`
from a clone, was MINOR.

**Consumers.** New adopters get the thinner skills; nothing else to do. Existing adopters: an
installed curate keeps working unchanged. To upgrade it, keep a clone of this framework, or let
the skill fetch the script (its Step 0 sub-step 3 has the line). An adapted copy of curate needs
two edits: replace the inline four-backtick runner block with the call to
`scripts/verify-runner.sh`, and add the `## Before Step 0 — Close the session's arc` section. A
current copy contains both of those strings. Global installs: refresh with
`scripts/install-global-skills.sh` once `v1.46.0` is tagged.

### `templates/curate.md` — a new first section: close the session's arc

Before Step 0, curate now goes back to the session's opening ask, takes stock from git state rather
than memory, marks each thread closed / partial / open / not yours, and lands only what the ask
covers. It commits only where the project says to, turns off anything left running, and sends open
threads to the active work item (or the index's Current State); a closed arc is recorded in the
session file. It also flags changes the session did not make,
which may be a parallel session in the repo. Adapted from the `backtrack` skill @jwasys proposed in
#201, folded into curate instead of shipping as a sixth global skill.

### `templates/curate.md` and `templates/review-changes.md` — bodies thinned

curate 45.5k → 23k characters, review-changes 43.5k → 27k, paid on every run. Code blocks and step
numbers are unchanged; narratives and issue histories moved to `docs/rationale/`. One instruction
changed: curate names exit 127 (runner not found).

### `templates/curate.md` Step 0 — the verify runner ships as `scripts/verify-runner.sh`

**Adopter action:** `/curate` now runs the claim checker from this framework's clone,
`$CLONE/scripts/verify-runner.sh`, the same way `audit-context` Step 4 already runs `refcheck.py`.
Keep a clone, or let the skill fetch the script from GitHub (its Step 0 has the line); `adopt.md` STEP 6 says so too. The example now names `docs/hypothesis-log.md`, which the old one passed. The skill body lost its 150-line inline copy, about 10k
characters paid on every `/curate` run. The script is byte-identical to the block it replaces.
`tests/fixtures/verify-runner/` now tests the file and fails if an inline copy comes back.

### Skill templates say what to diff an install against, where the reader looks (#187)

Comparing an installed skill with `templates/<name>.md` leaves a residue that no tag clears (18 of 23 changed lines
at v1.42.0 were the header turning into frontmatter), so it always reads as drift. Three independent readers took that
wrong turn in one day, one of them a cold review lens. The five skill templates with a reference install now say, in
the header beside the install instruction: diff against `.claude/skills/<name>/SKILL.md`, never this file. The rule
dates from #99 and v1.35.0; what is new is where it is stated. Header comment only; the installed body is unchanged.

### `templates/curate.md` Step 0.5 — a probe needing a literal `|` builds it with `printf '\174'` (#186)

The escape rule for `|` depends on whether the claim sits in a table. Moving a row into a bullet silently turned one
adopter's escaped `\|` into GNU BRE alternation, and the probe matched every line and could never fail. The new
writing rule gets the character out of the line. Measured caveat: this works in BRE and with `-F`, but under
`grep -E` the built `|` is alternation again.

### `templates/curate.md` Step 0.5 — `stampcheck` checked 3 global skills, not 4 (#200)

The probe hardcoded `want="audit-context curate update-drift"` and a denominator of `3`. v1.40.0 made
`review-changes` the fourth global skill, so **a drifted `review-changes` install passed clean** —
reproduced against the shipped probe: `3 global skills byte-identical to v1.45.1`, exit 0.

**The list is now derived, not restated**: read from `GLOBAL_SKILLS` in
`scripts/install-global-skills.sh` *at the stamped tag*, and the count is taken from it. An older
stamp is checked against the skills that were global at that version. New CANNOT VERIFY outcomes:
no installer at that tag, and an installer that assigns `GLOBAL_SKILLS` more than once — so a list
extended by `+=`, `export`, or a second assignment on the same line refuses rather than passing on
its first half. ⚠️ Not every shape: a loop reading a second variable (`for s in $GLOBAL_SKILLS
$EXTRA`) still passes on the first. The probe also ran clean under zsh with its default options:
`"$P:s…"` was a zsh modifier, and a bare `$want` does not word-split there.
**Adopters who copied the probe**: replace the whole function. `want=` now needs `$P`, so
swapping that one line in place breaks it.

### `scripts/install-global-skills.sh` — the release guard refused installs under Git Bash (#198)

The work-tree-root arm string-compared `git rev-parse --show-toplevel` to `pwd -P`. Git Bash prints
one directory as `C:/x` from the first and `/c/x` from the second, so a clean tree sitting on its
release tag was refused and `--force` became the only way through. The arm now asks git directly —
inside a work tree, with an empty `--show-prefix` — and compares no path strings. Seeded as
`N16-toplevel-spelled-differently` in `tests/fixtures/installer-release-guard/`, which fails
against the old guard; P7 (a checkout nested in another repo) still refuses, and fails when the
prefix arm is ablated. ⚠️ Not run on Windows: the seed simulates the mismatch with a git shim.

### `refcheck.py` (audit-context Step 4) — a documents repo lost most of its references silently (#199)

The extension whitelist was calibrated on code repos. An extension outside it never reaches a rung,
so it is neither reported nor counted: one adopter keeping correspondence, invoices and LaTeX had
25 references invisible against 15 visible, and a `.tex` file cited three times as evidence did not
exist. Three changes:

- **Sixteen document extensions join the whitelist**: `pdf docx doc xlsx xls eml msg ics tex bib
  cls sty odt ods jpg jpeg`, the set the adopter measured (16 findings, 0 false positives, on their
  repo). ⚠️ Not measured on a code repo: `msg` and `doc` could collide with identifiers such as
  `err.msg`. That would show up as a visible false finding; `IDENTIFIER_EXT` is the remedy once a
  collision is measured, per its own comment.
- **`--ext a,b` widens it per run.** It rebuilds every regex compiled from the list and then checks
  that the new extension reaches the extractor. Setting the list alone would have left the run
  reading like a working one, which is what the adopter's wrapper hit. A malformed value exits 64;
  an already-listed one is a no-op (it once appended an empty alternative that made every `name.` a
  phantom finding, caught in review and seeded as N56).
- **`REFERENCES NOT EXTRACTED` counts the cost**, printed before the findings: backticked spans
  in the audited documents that end in an unlisted extension and are path-shaped (a `/`, or an
  extension present in the tree). This repo's own `docs/GUIDE.md` shows two `.mdc` references that
  had never been checked.

The exit contract is unchanged: an unextracted reference is counted, not ruled on. Seeded as T62
and N53 (one pair per extension), T63-T65, N54, N55 and N56. Each change was ablated and turned exactly
its own case red. T25's "outside the whitelist" link moved from `.pdf` to `.xcf`.

### Lint rule 18 — a release tag whose CHANGELOG.md block is still a candidate (#197)

`v1.45.1` was tagged with its block still reading `(candidate, unreleased)`. `tests/lint/released-heading.sh`
checks that every `v[0-9]*` tag (prereleases excluded) has a `## <tag>` block and that the block is not a
candidate. It skips where no tag exists, which includes CI. Maintainer tooling; nothing an adopter installs.

### Lint rule 11's fixture gains ablations (#196)

`tests/fixtures/block-parses/` had none, and the lint catalog claimed two. It now has three: the parse disabled,
block files named by ordinal alone, and the not-executable marker honoured anywhere in a block. Each mutant must
still report an unclosed-fence control. Maintainer tooling.

### Lint rule 8's spill warning no longer says adopters read `docs/rationale/` (#194)

Rule 13 exists because adopters never get that directory. The warning still reports a shrink that moved bytes
rather than removing them; it no longer tells the author that the move bought adopters nothing. Maintainer tooling.

### `refcheck.py` recognises every spelling of "this file must not exist" (#155)

Only `! test -f x` was skipped as asserted-absent. `[ ! -f x ]`, `test ! -f x`, `[ ! -e x ]` and `! [ -f x ]`, the
same assertion spelled differently, were reported as broken references on every audit. The pattern now matches the
assertion rather than one spelling. Seeded N57–N61, one per form, all failing against the previous checker, and
T66, the control the issue asked for: a positive probe on a missing file stays a finding. A widening that skips any
`-f` turns T66 red. The `find`-plus-empty idiom is not covered, as the issue suggested splitting it out. Review found the wider pattern also matched an
example *quoted* in a code span, which excused a real broken reference to the same path on that line. A span
holding the negation operator is now masked first. Seeded T67.

### Lint rule 8: `--update` records a moved-bytes payment instead of erasing it (#157)

`--update` is what the rule tells you to run on a shrink, and it rewrote the spill line with no trace when part of
the shrink had only moved into `docs/rationale/`. It now writes the transfer into the permanent baseline note and
prints it, which is the guard `--raise-budget` already had. Seeded P7 (the transfer is recorded) and N6 (a genuine
shrink's note claims none). P7 fails against the previous script. Maintainer tooling.

### `docs/seeded-defects-and-ablations.md` — an ablation that never lands (#138)

A mutation that fails to apply leaves the check unmutated, and its PASS looks exactly like a real one. Four
instances, three from adopters applying this page. The page now names the class and three guards: prove the mutant
applied, prove it ran, and anchor the extraction needle and print its match count.

### step15-tables: ablations over an already-failing program are UNSCORED, not PASS (#161, this fixture)

The unmutated program is now scored with the same rule every ablation uses. If it already gets a case wrong,
every ablation reports UNSCORED and the suite fails. Reproduced with the BOM strip broken: the old fixture printed
`PASS ablation A2` beside n9's FAIL in the same log, and the new one marks all ablations UNSCORED. ⚠️ Only this
fixture's helper. Other fixtures with their own `ablate()` still have the class, so #161 stays open.

### `curate` verify runner: a timeout is named as the runner's limit, and counted (#152)

At the default 30s one adopter's green estate read 37 errors, and at 90s it read 1, because its probes ran `pytest`.
A timed-out row now gives the limit it hit, and a separate line counts the timeouts and says to raise
`VERIFY_TIMEOUT`. The summary line's format is unchanged. The step also tells the reader to count the rows received
against the summary: the runner's counters always agree with each other, so only the reader can see a capture that
lost rows (77 of 109 once, under tmpfs pressure). Fixture M1b.

### `update-drift` Step 0 reconciliation: hyphenated framework names, and matcher 3 counted (#134)

Two gaps in the block that reconciles mentioned frameworks against found stamps, both reproduced on one project
file. **A hyphenated name was cut at its first hyphen**, so `agent-ready-foo-bar` merged into `agent-ready-foo` and
one framework disappeared from the count. And **the stamped list ran only matchers 1 and 2**, so a pin that only
matcher 3 (`commit <sha>`, added for this issue in v1.43.0) finds was reported as unstamped. Names now match
`agent-ready-[a-z]+(-[a-z][a-z]+)*`. Segments of two or more letters are required so that a `-v1.2.0` suffix stays
out of the name. Matcher 3 now feeds the stamped list. An unpinned mention is still reported (checked as a control). Review found the stamped list credited a stamp to the
*first* name in the match. In `agent-ready-foo agent-ready-bar commit d89ec62` that made the unpinned `foo` read as
stamped and flagged the pinned `bar`. The stamp now goes to the last name before it. ⚠️ Residuals, both measured: a
suffix shaped like a name segment (`agent-ready-projects-style`) adds a noise row but masks nothing, and a name and
version split across two lines is still invisible to every matcher.

### reference-integrity `SPEC.md`: which marker to use when forced, and what a marker costs (#177 points 1–2)

Two paragraphs after the quoted-path known cost. First, prefer naming the form without the filename, which is the
only rewrite that ends the regress; otherwise use `<!-- placeholder -->` and say "quoted, not referenced" beside it.
Second, a marker on a known checker bug's symptom removes that bug's detector, so record the replacement detector
beside it. Point 3 (report a wrong marker at every rung, not rung 1 only) is a checker change and stays open.

## v1.45.1 (2026-09-14)

**PATCH.** No existing consumer has to act, and there is no new artifact — both changes are
refinements to existing ones. Precedent: v1.10.1, documentation-only → PATCH. (A draft of this
block said v1.46.0; it was written before the bump was classified from the diff.)

### `templates/review-changes.md` — 5,760 bytes of maintainer provenance removed from a body adopters load

**A skill body is a direct per-invocation token cost.** Invoking a skill injects the whole body as
one user message — measured at 74,178 characters in a single transcript record for `curate` — so
every byte is paid by every adopter on every invocation. 49,516 → 43,756 bytes, −11%.

**What moved, and what did not.** Provenance moved to `docs/rationale/review-changes.md` behind a
URL: which draft was refuted, what was measured on which awk variant, the estate counts. Every
rule, every ⚠️, and every "read before loosening" stayed in the body.

**The executable content is unchanged, and the evidence is the ablation set, not a corpus.** The
awk code is byte-identical (60 lines each after tokenizer comment-stripping) and
`tests/fixtures/step15-tables/run.sh` gives identical output against both versions, with all 11
ablations still failing exactly their named case. ⚠️ **A corpus run over 107 markdown files was the
first evidence offered and two independent lenses refuted it**: ablating the program — dropping the
`\r` strip — leaves its output over those files unchanged. It was true and it proved nothing.

⚠️ **A review round found seven places where a warning kept its wording and lost its teeth**, all
restored: the `xargs` hang mechanism and its BSD hedge, *"Step 1.5 having its own `ls-files` is no
substitute: it checks markdown, not tiers"* (the sentence that stops the next editor deleting a
call as a duplicate), the frontmatter blind spot this changelog asserts is listed in the skill, the
prettier version scope on the one-token emphasis form, a count that drifted inside a *provenance*
trim (one widening attempt silenced a file, not two), and a scope widened by deleting two words.
**Trimming provenance is safe; trimming the evidence a rule rests on is not, and the two look
identical in a diff.**

### `templates/review-profile.md` — a cheaper HIGH tier, offered as an option and explicitly not as the default

The framework's own repo now runs HIGH as one adversarial lens plus two conditional ones
(guarantee-preservation on a declared guarantee surface, shell-correctness on a shell change). The
note offers that to adopters with the measurements behind a URL, and says why it is not the
default.

**The first draft made it the default. A review round refuted it**, and the note carries the
reasons:

- **It inverts the ladder.** MEDIUM is two lenses; a HIGH path that is neither shell nor a declared
  guarantee surface would get one — so the skill's own instruction to escalate shipped content from
  MEDIUM to HIGH would *lower* its depth, and the always-full-depth carve-outs (`.gitignore`,
  renames, mode changes, any loosening) would resolve at HIGH to what a changelog edit gets.
- **Two lenses are HIGH-gated and a one-lens HIGH row retires them silently.** The draft dropped
  **shell-correctness** without saying so — the lens this changelog records as one of the two that
  each found a blocker no other lens found on the four-lens round the note cites as its own
  counter-evidence. The carve-out had protected the guarantee lens on a bookkeeping argument and
  dropped the one with the catches.
- **The evidence cannot carry a default**: n=2, same author, same day, same reviewer model, and the
  recall of both runs is unmeasurable by construction, because the round cap that shipped alongside
  means no second round will ever classify what they missed.

⚠️ **Two ways the headline saving is soft, stated in the rationale rather than the template**: the
"~840k per release before" figure is not re-derivable from the ledger, and roughly 17% of the drop
belongs to the v1.44.0 round cap rather than the lens cut.

## v1.45.0 (2026-09-14)

**Pruning.** The framework had an accumulation layer and no retirement mechanism — every
instrument it ever added to control growth was itself additive. `templates/curate.md` had reached
75,534 bytes, read by every adopter on every session, carrying four checks that had never caught
anything. MINOR: one new documented behaviour, and nothing an existing consumer must act on.

### `curate` — four checks retired, 75,534 → 54,941 bytes

Every Step 0 sub-step was audited against this framework's whole record — gotcha log, changelog,
hypothesis log — asking one question nobody had asked in the year it ran: **what has this ever
caught?**

- **0.1 dead references — RETIRED.** Zero catches. Its entire record was its *own* defects: six
  false-positive classes, four more found while fixing those, `process.env` and absence-assertions
  both reported DEAD. ⚠️ **The class is still checked** by `audit-context` Step 4, which is
  adopter-facing and measured against a fixture with seeded true positives. What went is the
  second, unmeasured checker. The cadence drops from per-session to monthly, and `curate` Step 5
  now always runs as the per-session spot-check.
- **0.2 stale-memory mtime — RETIRED.** Measured file age, which is not staleness.
- **0.4 ground-truth drift — RETIRED.** Never had a table to examine.
- **0.6's entity pass — RETIRED.** A pairwise read of the whole index that never found a
  contradicting pair, including in the dog-food run that shipped it. The identifier grep stays.
- **0.3's 14-day lingering flag — DROPPED.** It fired on ~100 of 107 entries every run in a log
  where one entry had ever been marked resolved. ⚠️ **Adopter-visible**: `templates/gotcha-log.md`
  told you an unmarked entry gets chased. Nothing chases you now — marking the heading is entirely
  on the author, and the template says so.
- **KEPT, on evidence**: the verify runner, the hypothesis surface, the size budget.

⭐ **The rule this produced**: *a check whose only appearances in the record are its own false
positives is not an immature check — it is a check with no subject.* The tell is available on day
one and costs one grep. Every individual fix to that extractor was correct; nobody ever asked the
aggregate question.

### `audit-context` — Step 8, retirement

The mechanism the framework never had. Every audit now asks what each check has caught, retires
the ones with nothing, and leaves a tombstone naming what would justify bringing it back. It also
requires recording **which step found a finding** — without attribution the question is
undecidable later and the default becomes keeping everything.

⚠️ **That is why this audit was not run on `audit-context`'s own steps.** Unlike `curate`, its runs
were never logged with attribution, so the record cannot say what they caught. Retiring on absent
evidence is the error the whole exercise is about.

### 🔴 The retirement pass left four dangling promises, and one was serious

Found by a single adversarial lens, at roughly a fifth of a battery's cost:

- **`curate` Step 5 skipped itself** on *"skip if Step 0 already ran a full freshness check"* —
  true only while Step 0 carried the extractor that was just retired. Left alone it would have
  taken path checking inside the skill from twice per run to **zero**, silently. Step 5 now always
  runs.
- **Step 6 still demanded a disposition for the retired entity pass**, under a report-all-three
  imperative — forcing either a fabricated number or a re-run of the very pass being retired.
- **The 300k-corpus fallback still named the deleted extractor** as a runner to fall back on — the
  instruction for the largest repos, pointing at nothing.
- **`templates/gotcha-log.md` still promised the 14-day flag.** *Fixing a defect does not immunise
  you against it one file over*, again.

Plus six internal renumbering misses and ten external citations of the old sub-step numbers across
nine files — including `templates/test-verify-memory.md`, whose whole job is testing the runner it
was mis-citing.

### Also

`tests/fixtures/dead-reference/` deleted — a check whose subject went, not a check deleted to
afford a budget; `tests/run-fixtures.sh` records the deliberate deletion at `MIN_GATES`, per its
own header. The dead-reference extractor's rationale is preserved in `docs/rationale/curate.md`
with a retirement header, as the best worked example this repo has of the failure that motivated
Step 8.

## v1.44.0 (2026-09-14)

Review depth cut on the maintainer's decision that the framework costs too much to run. MINOR:
one new documented behaviour on an adopter-facing skill, and no existing consumer has to act.

### `review-changes` — a round cap

- **Two rounds maximum**, with a third only when round 2 found **the same defect a second time**
  — a class rather than a one-off. A round is now defined in the file (one pass of the lens set,
  however many lenses it contains); it never was, and the subsection next to it is about lens
  counts, so "two rounds" was readable as "two lenses" and would have collapsed the battery the
  tier table mandates at HIGH.
- ⚠️ **The trigger's remedy is a census before it is a round.** This framework needed three rounds
  to stop finding instances of one defect and what ended it was a one-line enumeration.
- **The skill's existing warning is kept, not deleted to afford the cap**: a cap ships the
  defects fixing introduces instead of catching them. The trade is stated with that cost.

### 🔴 The review of this change found the argument for it was backwards

The first draft asserted **"cost per acted finding is flat across rounds"**. The number was
computed correctly and the population was wrong: it aggregated across unrelated targets. Within a
single target the ratio *rises* — on the one recorded four-round sequence it roughly triples by
round 4. That is the opposite reading, and it is the one that supports the cap. **A claim that
argued against the rule it was cited for shipped as its justification, in the file that tells
adopters to re-derive rather than quote.** Corrected, with the per-target command beside it.

⚠️ **And three byte-trims were defects.** The cap pushed the file over its size ratchet and the
bytes were taken from the surrounding prose. One trim reversed a measurement's meaning — removing
*"every lens found the top blocker while"* left disjointness as the evidence for breadth, which
the deleted clause existed to refuse and which `docs/rationale/review-changes.md` explicitly
rejects. One dropped the guard against reading a benchmark round's zero as evidence that fixing
is safe. One left a dangling antecedent. All restored, and **the budget was raised deliberately
instead**: a ratchet is a prompt to justify a cost, not an instruction to find the bytes nearby.

### Not shipped, maintainer-local

`CLAUDE.md` and `memory/MEMORY.md` were cut substantially, and `CLAUDE.md`'s review tier dropped
to LOW. Adopters consume none of it. The one correction that reaches a tracked file:
`tests/lint/README.md` said rule 11's block was broken for eight releases; it was nine
(v1.31.0–v1.36.1, bounded — v1.30.0 and v1.37.0 both parse).

## v1.43.0 (2026-09-14)

Fifteen issues across four adopter-facing surfaces, every one a check that returned a wrong
answer with nothing signalling it. MINOR: several new documented behaviours and one genuinely
new artifact, and no existing consumer has to act.

### `audit-context` Step 4 / the reference-integrity checker

⚠️ **`tests/fixtures/reference-integrity/refcheck.py` is Step 4's RUNTIME, not an oracle**, and
has been since v1.40.0 when that step began telling adopters to run it. Three surfaces still
described it as never-installed — which was the disposition rule six open issues had been
triaged under (#185).

- **#175** — `.mts`, `.mjs`, `.cjs`, `.cts` added to the extension whitelist. A broken reference
  to `vitest.config.mts` reported CLEAN because it was never extracted.
- **#165 / #176** — a bare compound-extension noun (`` `.d.ts` ``) is no longer reported as an
  unresolved path. A `COMPOUND_EXT` denylist seeded with `d.ts` alone; the shape-based rule was
  measured against the reporter's own 33-repo table first and **also silences `.meta.json` and
  `.key.json`**, both real filenames.
- **#177 (point 3)** — every excused placeholder now names the rung that excused it. Rungs 3 and
  4 previously excused a path with no reason printed, so a wrong marker was invisible.
  Adjudicating below rung 1 is deliberately NOT the fix: that is what #56 removed.
- **#122** — a new `PATH SHAPES NOT EXTRACTED` report section names six shapes that are outside
  the extractor's population (brace, bracket, root-absolute, home-relative, Windows, UNC), each
  labelled. They are not findings; nothing there is known to be wrong, only unchecked.

⚠️ **#154 was implemented and REVERTED before shipping.** Extending `PRUNE` does not reach the
defect it was filed for — rung 1 is a bare existence check that never consults the walk — and a
git-based population contradicts `SPEC.md`'s rung-2 rule, taking this repo from 27 findings to
87, 54 of them `memory/*` files that are gitignored-and-present by design. Detail on the issue.

### `review-changes`

- **#145** — Step 1 now lists untracked files and counts their lines. No `git diff` variant
  lists a file git has not seen, while the magnitude gate carved out "any new file in a HIGH
  path" — a class the step could not observe.
- **#153** — a diagnostic for HEAD already contained in `$BASE`. The baseline resolves, no
  fallback fires, and the BASE-dependent term is legitimately empty, so unreviewed commits
  reported as a clean review. Excludes the equality case, or it fires on every default-branch run.
- **#164** — the octal BOM strip does not fire under one-true-awk in a UTF-8 locale. A comment
  fix, not a code fix: the direction is safe and all three alternatives were checked and declined.
- **#166** — `templates/review-profile.md` gains **Project lenses**, **Project additions to the
  shipped lens prompts**, and **Project procedure kept with the profile**; Steps 1 and 2 read
  them. The v1.40.0 split assumed a project's half is data, and an adopter who had added lenses
  lost one silently.
- **#188** — `docs/seeded-defects-and-ablations.md` gains the adjacency class: a guard that
  measures something NEXT to its claim returns a plausible number, which is why it ships where a
  guard measuring nothing would not.

### `update-drift`

- **#134** — a third matcher for the connector-carried commit pin (`(vv/, commit d89ec62)`), the
  form a human actually writes. Letters are allowed between the name and the connector, never
  between the connector and the hash.
- **#135** — a `bash -n` rung: extract a changed fenced block and parse both the version you are
  leaving and the one you are taking. The only arm of this that does not depend on the framework.
- **#136** — never hardcode the version a probe corroborates; derive it from the stamp. Ships a
  stamp probe, which existed nowhere before, with a three-outcome verdict.

### `release` and `gotcha-log`

- **#136, second half** — `templates/release.md`'s tag precondition carried
  `… && echo "TAG EXISTS — STOP" || echo "free"`, which exits 0 on **both** branches. Replaced
  with a function whose exit status carries the verdict: 0 free, 1 taken, 2 undecidable.
- `templates/gotcha-log.md`'s entry-length rule said "keep it to 2-3 lines" while `curate` called
  that the old rule and unenforceable. Now the measured one: ~700-1,200 characters is normal,
  ~3,000 is the signal.

### Consumer notes

**No action required.** Everything here is additive or a correction; a profile written before
v1.43.0 has none of the three new sections and that is not an error.

**If you carry an adapted copy of a skill**, do not re-copy — grep for these and add what is
missing: `HEAD IS CONTAINED IN` and `ls-files --others --exclude-standard` in `review-changes`
Step 1; `prose commit pins` and `bash -n` in `update-drift` Steps 0 and 3; `stampcheck` in
`curate` Step 0.5; `tagfree` in `release` Step 3.

**If you copied `templates/gotcha-log.md`**, its entry-length rule changed — a copied template
never updates itself, so this correction reaches only those who re-read it (#190).

⚠️ **`refcheck.py` fixes now reach you.** If you run `audit-context` Step 4 against the
framework clone, pull it.

### Versioning rationale

Rule 1 does not fire: no existing consumer must act. Rule 2 does — new documented behaviours
(matchers, rungs, report sections) and one new artifact (the stamp probe). MINOR, following the
v1.10.1 precedent that new patterns and behaviours are MINOR while corrections alone are PATCH.

## v1.42.0 (2026-09-14)

**Adopters were being told to install skills in a way that silently does not work, and three inventories never mentioned the skill whose job is telling you that you are behind.** MINOR: new documented conventions to adopt — a marker syntax where `audit-context` had none, a version-control rule for Layer-4 logs, and install instructions for `update-drift` that existed nowhere an adopter reads. Nothing is removed or renamed and no existing consumer breaks, so rule 1 does not fire; the precedent is **v1.28.0 / #68**, a shipped surface that named none of the skills, fixed by naming them, released MINOR.

⚠️ **Adopter action — one reinstall, and it matters more than usual.** `curate`, `audit-context`, `update-drift` and `review-changes` are user-global; run `scripts/install-global-skills.sh` **after this tag is pushed and verified**. If you installed any skill by copying `templates/<name>.md` to a `SKILL.md` path — which is what `docs/GUIDE.md` told you to do until this release — **that skill has never loaded.** It fails by doing nothing, so nothing reported it. Check with `head -1 ~/.claude/skills/<name>/SKILL.md`: a current install starts with `---`, a broken one starts with `#`.

⚠️ **Do not re-copy `templates/gotcha-log.md`** — it is an append-only journal holding your real entries. The changes to it are a version-control note in the header comment and a corrected Mechanized example; a current copy contains `GIVE THIS FILE A HISTORY` once, and `<!-- placeholder -->` on the example table's `proposed` row (that row only — a marker on a path that resolves is itself a finding). Apply those two by hand.


**Also in this release: the v1.40.0 scope residue swept, committed 2026-09-12 and never given an entry.** These landed after the v1.41.0 tag, so an adopter reading the v1.41.0 notes will not have seen them.

- **`templates/project-file.md`'s "Before committing" row fires a skill that refuses (#172).** The v1.40.0 profile split moved `review-changes`' risk tiers into a per-repo `.claude/review-profile.md`, and the skill now **stops** where none exists rather than reviewing everything at LOW. The row that fires it never learned. It now names the requirement and points at `templates/review-profile.md`.
- **A stale digit in that same file**, in the one artifact loaded every session: it claimed *"five permanent broken references"* where the true count changes every time a row is added. Replaced with a no-digit form.
- **Version stamps unstuck.** `README.md` and `docs/GUIDE.md` carried **1.28.0** — thirteen releases stale — and `templates/project-file.md` and `templates/coordination.md` carried v1.40.0.
- 🔴 **Lint rule 1's never-exempt set is now DERIVED from `.gitignore` negations, not listed.** A hardcoded list was written first and refuted three lines above the edit by the file's own comment: a static allowlist drifts the first time a path is added, and it had — `.claude/review-profile.md` was negated in v1.40.0 and the list never learned. Fixture case `T14` seeds a negation the rule has never heard of; the rejected literal passes `T13` and **fails** `T14`.

**#173 — `docs/GUIDE.md`, `README.md` and `adopt.md`'s install list never mentioned `update-drift`, the one skill whose job is telling you that you are behind.** (Not every surface: `templates/README.md` has mapped it since v1.18.0 and `templates/project-file.md` since v1.28.0 — `git grep -l 'update-drift' HEAD -- README.md adopt.md docs/ templates/` is the check.) `git log -S'update-drift' -- docs/GUIDE.md` returns **no commits at all**: the string had never once appeared in the full reference, across the 28 releases since the skill shipped in **v1.18.0** (`awk '/^## v/{n++} /^## v1\.18\.0/{print n-1; exit}' CHANGELOG.md`). `README.md` — the on-ramp, read before the guide — omitted it too, at every tag. ⚠️ **A first draft of this entry said "three releases" and called `docs/GUIDE.md` "the only one that omitted it"; both were wrong**, in an entry whose own thesis is that inventories go stale unnoticed. Two review lenses caught the span independently and a third caught the "only one".

What ships, on four surfaces:

- **`docs/GUIDE.md`** — an install paragraph in the rhythm section, a **global** row in the "Where a skill lives" table, and a **Start of session, after a framework you pin ships a release** row in the Documentation Rhythm table. That last one closes the section's own argument: *"Why these five"* reasons from every skill attaching to a row, and the fifth skill had no row. `templates/project-file.md` — the file adopters copy — has carried that row since v1.28.0, so the guide was behind the template it ships.
- **`README.md`** — item 16 in "Growing from there", plus inventory bullets for `update-drift.md` **and** `review-profile.md`, which the same table had been missing since v1.40.0.
- **`adopt.md`** STEP 6 — `update-drift` added to the user-global install list, to the Before-You-Start pointers it tells you to write, and to the other-tools fallback.
- **`templates/update-drift.md`** — the `SAVE AS` comment gains the *do not copy this file verbatim, its frontmatter is inside this comment* clause that `curate` and `audit-context` have carried since **v1.15.0** — three releases before `update-drift` shipped, and never back-filled onto it. Its absence is not decorative: nothing on the adopter's path warned them, and the first draft of this very release wrote the wrong install instruction into `docs/GUIDE.md` because of it.

🔴 **The review found that first draft's install line was the defect it was documenting.** It said *install [`templates/update-drift.md`] as `~/.claude/skills/update-drift/SKILL.md`* — and that file's frontmatter lives inside its `SAVE AS` comment, so a literal copy **never registers, silently**. `tests/lint/run.sh` records it in the comment beginning *"Rule 3 checks that each template CARRIES installable frontmatter"* — an adopter repo found holding all three skills that way, none of them ever loaded, for months. (Anchored on the phrase, not a line number: that file is under active edit.) It also contradicted rule 1 of the section it linked to (*install global skills from the tracked copies in `.claude/skills/`*), 39 lines below. **The same defect was already shipped one paragraph over** for `review-changes` — since **v1.13.0**, through every release since (`git show v1.13.0:docs/GUIDE.md`); v1.40.0 changed that skill's *scope*, never its source. Fixed here too, because fixing a defect does not immunise you against it one file over.

**A Layer-4 log needs a history, and the framework never said so.** `templates/gotcha-log.md` prescribes the file, tells you *don't delete — it's history*, and is silent on whether that history exists. `git grep -rniE 'archiv|retire' HEAD -- templates/ docs/GUIDE.md README.md` returned **42** hits **before this change** and not one named a version-control disposition; a positive would have read *"track it"* or *"give it a local history"*. ⚠️ **Run against the working tree it now returns 44 and two of them do** — the two this change adds. The claim is about the state being fixed, so it is pinned to `HEAD`; a draft wrote it present-tense, which is the published-command-that-contradicts-you shape confessed three paragraphs above.

The questions a gotcha log is eventually asked are about **change**, not about its current text — *did a retire pass rewrite these headings on the way to closing them*, *when did this entry's status really move*, *was every entry present before a split present exactly once after*. A log with no history answers none of them, **ever**, and silently: it looks identical to one that can.

**One adopter and this repo hit it from opposite sides, ten minutes apart.** The adopter who filed #178 could measure their own archive-vs-live split because their log lives in a tracked `docs/`; this repo could not run the settling command on its own log at all — `git ls-files memory/` → **0**, `git log -- memory/gotcha-log.md` → **0 commits** (both still true from the repo root; a **local-only** history has since been created inside that directory — see `CLAUDE.md`) — which blocked #178's own verification and left **unrunnable** the arithmetic gate that would have settled #180's temporal half. ⚠️ A draft said the missing history *killed* that temporal half; it did not — a selection confound in the adopter's archive did, and this repo produced its own entry-date split (51% → 64%) with no history at all. **The gate is the thing that needs `git log`, and it is the thing that could not run.**

⛔ **And the obvious remedy is a trap, with a number.** Tracking an ignored log publishes whatever is in it, and **the check that would catch that has never read it**: a private-name denylist enforced over tracked files does not scan ignored ones, because ignored files are not in its population. Measured here before deciding: **11 of the 34 names rule 12 checks (the list holds 38; four are reported UNCHECKED as too short or generic) appear somewhere under its ignored `memory/` directory**, and lint rule 12 had never read a byte of it. So the guidance names the local-only form — `git init` inside the ignored directory, never a remote — which answers the same questions and publishes nothing. `docs/GUIDE.md`'s retirement section carries the reasoning; the template carries the rule.

**#174 — the `⊘` placeholder marker shipped in v1.41.0 was decorative, and the remedy is the reverse of the one filed.** The issue proposed teaching the checker the glyph. Measured instead, in this repo's real tree rather than a fixture — **this is the BEFORE state, 2026-09-13**, from `python3 tests/fixtures/reference-integrity/refcheck.py --sibling-root ~/repos . memory/gotcha-log.md` (condensed; the real output carries a third column). All four now bucket as `declared-placeholder`, and that log is gitignored, so no reader can reconstruct this:

```
tests/lint/count-commands.sh    UNRESOLVED           <- ⊘ only
tests/lint/opt-comment.sh       UNRESOLVED           <- ⊘ only
tests/lint/raise-ordinal.sh     UNRESOLVED           <- ⊘ only
tests/lint/save-as-header.sh    declared-placeholder <- <!-- placeholder -->
```

A `⊘`-marked path is reported **identically to an unmarked one**. So three of this repo's own `proposed` rows were standing false findings for a release, each one written by an author who believed the finding suppressed — **which is worse than no marker at all, because it stops the author looking.**

`<!-- placeholder -->` is already implemented, already in `SPEC.md`, already the fixture's best-covered marker (**14 seeded cases**), and **works inside a table cell** — verified against this repo's own Mechanized table, and now seeded (below) — which is the shape the Mechanized table needs. So `templates/review-changes.md` Step 3.1 now prescribes it and the glyph is withdrawn. ⚠️ **Converting the rows was not the fix — two review rounds found the instruction and the example still teaching the old form.** The gotcha log's own header still said *a proposed row's check path carries a leading ⊘*, so the next row written by following it re-created the class; and `templates/gotcha-log.md`'s shipped Mechanized example showed an em dash in the Check cell while its `live` example path carried no marker at all — **a standing false finding of the class being fixed, shipped in the template that defines the table.** Both corrected. That is a *smaller* adopter surface than implementing a second marker form, and #177 names the cost of the alternative: *a third form to get wrong*.

**`templates/audit-context.md` Step 4 names a marker syntax for the first time.** It said **mark them** and never said how — it deferred the rules to `SPEC.md` and to a checker that is an oracle, never installed. An adopter running the audit as prose therefore had no marker to apply and no way to clear a residue the step tells them to clear. It now gives the form, says it is span-scoped so it must sit on the line it excuses, and says it works in a table cell.

🔴 **The obvious simplification was proposed, measured, and refuted — record it so it is not re-proposed.** The Mechanized table already has a `Status` column saying `proposed`, which *means* the file does not exist yet; a markdown row is one line, so "skip unresolved paths in a row whose status is `proposed`" is exactly as line-local as the marker and needs no token, no placement rule, and no escaping. It looked like a deletion rather than an addition, which is the direction this repo prefers.

**It is a loosening, and the measurement is one row.** Counting extractable paths per `proposed` row in this repo's own log: **1, 3, 1, and 7**. The seven-path row names `templates/review-changes.md`, `docs/GUIDE.md`, `templates/README.md` and `scripts/install-global-skills.sh` — all real, all resolving — beside the one path that does not exist. The marker excuses exactly that one; a row-wide skip would silence **six real files**, so a later rename would be reported by nothing. That is precisely the neighbour-silencing `SPEC.md` bounds the marker against (*"the marker is span-scoped so it cannot silence a neighbour"*), arrived at from the opposite direction.

**So span-scoping is not incidental — it is the feature**, and the cost of it is the placement rule that took three drafts. A narrower version (skip only the *Check* cell's path) needs the checker to know which cell is which, which means parsing the table header: more machinery than the marker, not less. ⚠️ **The prior art agrees with the shape and not with the token.** `# noqa`, `// eslint-disable-next-line`, `# type: ignore`, `# shellcheck disable` are all inline suppressions with unused-suppression detection — which `STALE PLACEHOLDER MARKER` and `COVERS NO PATH` independently reinvent. But every one of them is a **line comment in the host language**, which is why none of them can terminate the construct it is written inside. Ours can, and did.

⚠️ **Three seeded cases, and the first draft of the guard did not work.** `T46` asserts a `⊘`-marked path is still *reported*; `N42` and `T47` are the table-cell pair the prescription needs — the marker in the path's own cell is skipped, a marker parked at the **end of the row** does not excuse the path in an earlier cell. Before this the fixture carried 23 markers and **zero on a table row**, so the placement both skills now prescribe was unseeded.

🔴 **`T46` was seeded in the wrong position and a review lens refuted the claim made for it.** The glyph sat *before* the path; the claim was that anyone implementing it without changing the prescription gets a red suite. **Measured false**: teaching `PLACEHOLDER_RE` the glyph — the obvious one-character implementation — left T46 **green**, because the shipped marker is backward-scoping, and an unrelated row went red with a *wrong diagnosis* instead. The glyph now sits where the working marker sits, and that same ablation turns T46 red. ⚠️ **Two further drafts were wrong about what the misplaced marker does**: it does not report the accused path stale — the path resolves at rung 2, where a marked path skips the local rung, so the marker is **silently consumed and nothing reports the misplacement at all.** Worse than the drafted story, and the seeded case now asserts the measured one.

⚠️ **The mutants are run by hand, not committed** — nothing in this harness can reach a main-fixture case row, which the fixture already says of itself elsewhere. Saying so is the point: a described ablation presented as a committed one is the thing that file exists to refuse.

🔴 **The install-source defect was in SIX skill templates, and it took three review rounds to stop finding more (#184).** Round 1 found it in the paragraph being written. Round 2 found the third instance *in the same list the first two were fixed in*. Round 3 found the fourth — `templates/release.md`'s own header, which by then **contradicted a line round 2 had just written into `docs/GUIDE.md`** — plus `templates/test-verify-memory.md`. **Each round fixed the instances it was shown and none of them asked how many there were.** The question that would have ended it on round 1 is one command: `for f in templates/*.md; do sed -n '3p' "$f"; done | grep 'SAVE AS'`, then count how many carry the do-not-copy clause — it was **four of six**, and is now six of six. `templates/release.md` carries its frontmatter inside a `SAVE AS` comment exactly like the other two, and `docs/GUIDE.md`'s **Releases.** paragraph was still sourcing the install from it. All five `docs/GUIDE.md` install paragraphs now name a clone's ready-made `.claude/skills/<name>/SKILL.md`, and all six skill templates carry the clause in their own headers. ⚠️ `templates/test-verify-memory.md` gets only half of it — it has no reference install to prefer — and whether it should have one is an **open decision**, not a settled one: `tests/lint/skill-sync.sh` and `CHANGELOG.md` v1.20.0 both say in terms that it is *"a separate question"*. A draft of this line wrote *by design*, settling in an adopter-facing template what the repo's own record twice declines to settle. So the half of the clause about the defect is all that applies. ⚠️ **The `review-changes` instance is not v1.41.0's**: `git show v1.13.0:docs/GUIDE.md` already sources it from the template, so the defect is **thirty-seven releases old** (`awk '/^## v/{n++} /^## v1\.13\.0/{print n-1; exit}' CHANGELOG.md`) and v1.40.0 changed only that skill's scope. ⚠️ **A draft of this sentence said twenty-eight** — `update-drift`'s number, copied onto a different subject, in the entry whose subject is numbers that stop matching what they count.

🔴 **`templates/review-changes.md`'s own `SAVE AS` line still said project-local** — no `~/`, no USER-GLOBAL marker, no do-not-copy clause — while `docs/GUIDE.md`, `templates/README.md`, `adopt.md`, `CLAUDE.md` and `scripts/install-global-skills.sh` have all made it user-global since v1.40.0, and the guide says a project-local copy is now *inert*. An adopter obeying the file's own header installed a shadowed skill that never loads. **No lint rule can see this**: rule 3 checks only that `name:`/`description:` are present, and rule 6 excludes the `SAVE AS` block from its comparison by construction, so both copies agree while contradicting five other surfaces. Now corrected and marked INERT-if-local.

**`adopt.md` shed three more stale enumerations, all of the same shape as #173 itself.** Its raw-URL list named two of the four global skills; its *do not copy* warning named two of the four templates; and the pointer sentence told adopters to add rows that `templates/project-file.md` already ships. ⚠️ **Round 2 carved out one of those rows and left the other three**, so the sentence then warned against the duplication it was still prescribing — the same fix-one-instance shape as the headers above, in the same batch. STEP 6 now says to **check** that table and add nothing: the template ships a row for all five skills, each with its paste-the-template fallback. Each stale enumeration is now parameterised (`<name>`) or deferred to the file that owns it. ⚠️ **Lint rule 7 is blind to the duplicate-row class**: it derives its canonical trigger only from the row targeting `memory/MEMORY.md`.

**Scope: global, and the guide's own test is what says so** — *count the references to paths that exist in one repo only*. The command is `` `grep -o '`[^`]*`' templates/update-drift.md | grep '/' | sort -u` ``; it returns eleven tokens, ⚠️ **and the first draft of this sentence shipped it with the backticks backslash-escaped, where it returns 0** — inert escapes inside a code span, and GNU grep reading `` \` `` as a start-of-buffer anchor. A published check that returns a negative for instrument reasons, in the paragraph arguing from that check; and a positive would be one naming a directory in the **adopter's** tree and nowhere else. There is none — every token is a convention path, a `<framework>`/`<name>` parameter, or a path in the *framework's* tree, which is this skill's subject rather than its host. ⚠️ **Two absolutes in the first draft did not survive**: the skill does name `~/repos/<framework>/`, offered *if one exists* rather than required, and *"a per-repo variant would have nothing to vary"* is refuted by the skill's own Step 0, where the directories to sweep are chosen per repo — at run time rather than baked in, which is what actually licenses one global copy.

**Bump: MINOR, on the v1.28.0 / #68 precedent rather than on re-derivation.** `templates/release.md` Step 2 rule 2 asks whether there is a *new artifact* to adopt, and there is not — `update-drift` shipped 28 releases ago and every file here already existed. v1.28.0 is the near-exact case: a shipped surface (`templates/project-file.md`) that named none of the five skills, fixed by naming them, released MINOR. ⚠️ **A review lens cited this precedent as v1.29.0 and it is v1.28.0** — `git describe --tags --contains fe746d3` → `v1.28.0~2`. ⚠️ **That entry also says the guide *"prescribes an eight-row documentation rhythm"*; the row added here makes it nine.** True when written and left standing as history — but a future grep for the phrase will find a ninth row, so it is named here rather than silently outrun. **Adopter action: none forced.** `scripts/install-global-skills.sh` has installed `update-drift` since v1.18.0, so anyone who ran the script already has it; this release is what tells the adopters who read the docs instead.

**Budget: net UP 1,707 bytes across the release** (241,524 → 243,231). **Six raises against four payments.** The payments were real duplication — paragraphs restating a `description:` field three lines beneath them, one of them also stale, and a sentence standing twice in one step. ⚠️ **But every raise after the first was a CORRECTION found by review, not new content**: a positionally ambiguous rule that permitted a worse failure than the bug it fixed, a template pointer dead in every adopter repo, a shipped example contradicting the rule being added. That is a different pattern from the one H-022 predicts — the hypothesis is that an always-available hatch is always taken *for growth*; here it was taken to pay for getting things wrong. **Both readings end with the budget up, and the entry should not pretend the second is better.** Re-derive after the last edit that can move it, never carry it forward: `grep '^# BUDGET' tests/lint/size-baseline.tsv` against the same line at `origin/master`. ⚠️ **This figure has now been rewritten six times, once per round** — every round changed a template, and the sentence measures the templates. **That is the strongest single argument in this entry for mechanizing the number instead of writing it**, and it is why the sentence now names the command rather than carrying the digit forward.

**`CLAUDE.md` grew 314 characters** (36,418 → 36,732; `git show origin/master:CLAUDE.md | wc -m` against `wc -m CLAUDE.md`), putting the auto-loaded set at 37,856 of its 40,000 hard cap. Well inside the cap, and still over the 35,000 **soft** flag `templates/audit-context.md` Step 1 owns — which the 3,997-character reclamation pass earlier in **this same unreleased batch** did not clear either. ⚠️ A draft credited that pass to v1.41.0; `git show v1.41.0:CLAUDE.md | wc -m` and v1.39.0 and v1.40.0 all return **38,600**, so `CLAUDE.md` did not move in any of them. Recorded because a change that grows an already-flagged file should say so.

Maintainer-local, same issue: `CLAUDE.md`'s two prose inventories of `.claude/`'s tracked children said `skills/` only, while the tree also tracks `review-profile.md`. Both now name both, and the *What is intentionally not shipped* row carries the command — that table's stated job is being honest about what a `git clone` contains, so an omission there is against its purpose. ⚠️ **Lint rule 1 caught the first draft of that fix**: it wrote the children as `` `skills/` `` and `` `review-profile.md` ``, which resolve from no root.

## v1.41.0 (2026-09-12)

**`review-changes` gains a promotion path from a review finding to a deterministic check (#127).** Filed by an adopter alongside #126, and named by this repo's own H-020 as *"the whole answer"* to review cost. The framework already has a promotion path for gotchas — a recurrence becomes a written pattern, with an Occurrences column to catch a promotion that did not take. **There was no equivalent for review findings**, so every session paid full lens price to re-discover shapes that were already known and often trivially scriptable.

What ships:

- **Step 3.1 — Mechanization triage.** Runs inside synthesis, on findings already in context. Spawns no subagent. Per finding: could a deterministic check have found this? Yes → name what it greps, parses or runs and the file it lands in. No → say why in four words. **A blank is not an answer**; it is indistinguishable from a finding nobody triaged.
- **A destination.** `templates/gotcha-log.md` gains a **Mechanized** table. Separate from Promoted rather than folded into it, because the destinations differ in kind: a gotcha becomes prose an agent reads, a review finding becomes a check that runs.
- **A `### Mechanizable` section in the Step 4 report**, with the same never-omit rule the Unclassified section carries.
- **`curate` reads the new table** (Step 2), so a `proposed` row that nobody builds and a `live` check that stopped firing both surface. Added after review found the table had no reader at all — a write-only destination, which is the "a config that is never loaded looks identical to one that is correct" failure this repo has logged before.

**`proposed` vs `live` is the load-bearing distinction**, and it is the issue's own caution. Naming a check is not writing one. A row goes `live` only once a seeded positive has made the check go red — never on the author's read of it — because *a check that has never caught anything is indistinguishable from one that does not work*.

🔴 **`curate`'s Promoted-table extractor was broken by this change and is fixed in it.** `awk '/^#+ Promoted/,0'` is a range to end-of-file, so appending any section after Promoted pulls it into the same read: **11 rows returned where 7 exist**, four of them from a five-column table with different semantics. The replacement is bounded at the next **same-or-shallower** heading — level-aware, not `/^#+ /`, because entries nest as `###` under `## Promoted` in real logs and exiting at any heading returns **zero** rows there, which is the silent-empty direction. Both failures were measured before and after; the naive fix was written, tested, and discarded for the second one.

⚠️ **The yield of this step is UNMEASURED, and the table it ships with was seeded retrospectively.** The rows in this repo's own Mechanized table come from triaging findings already in the record, not from a round executing Step 3.1. **The first live run is the measurement.** #127 is explicit that it is *"Not measured: whether mechanizing shapes actually reduces future round cost"*; nothing here changes that.

🔴 **The first proposed check was REFUTED by the review that reviewed it, and that is the most useful thing in this release.** The retrospective triage named one class — *a case count stated as a literal in a fixture header goes stale when a case is added* — and proposed the check *"must express the count as a command, not a digit."* The adversarial lens tested that against the live instance and it fails: `tests/fixtures/reference-integrity/README.md` states **27 T-cases and 28 N-cases** where the run file holds **38 and 35**, and it **already carries the re-deriving command immediately beside the stale digits**, plus a sentence warning that any number in prose there is dated. A check spelled "must carry a command" passes that file while its numbers are wrong. **The predicate is therefore not "is a command present" but "does the stated number equal what the command returns"** — run it and compare. The row is re-scoped accordingly and stays `proposed`. ⚠️ **The lens also refuted the row's population**: of six enumerated sightings, at most one occurred in a fixture header or README (#97 double-counts sighting 1; #162 is the review ledger, outside the class). Corrected to **one live instance in the stated population**, with the rest recorded as the wider class they belong to.

⚠️ **Adopter action.** Re-install `review-changes` (global since v1.40.0, so one install covers every repo) and `curate` (global; it carries the extractor fix, which matters to any adopter whose gotcha log has *any* section after Promoted). **Do not re-copy `templates/gotcha-log.md`** — it is an append-only journal holding your real entries, and re-copying destroys them. **Append** the `## Mechanized` section to the log you already have.

⚠️ **Budget: the ELEVENTH raise** (`grep -c '^# RAISED' tests/lint/size-baseline.tsv` → 11; a draft of this entry said tenth, in the release whose subject is stale literal counts). A shrink was attempted and not found, and the attempt was narrower than first claimed: review-changes.md's 12 prose paragraphs over 700 b are instruction, but its two largest blocks are **fenced bash of 8,441 b and 2,438 b — 26% of the file** — which the search did not address. **H-022 direction: NEITHER bucket.** Confirm needs three or more raises for new content *without* an attempted shrink; refute needs shrinks *found*. One raise, shrink attempted, none found — neither. ⚠️ **H-022 already carries a paragraph headed *"Direction, and it is NEITHER bucket — two drafts of the raise note claimed opposite ones."* This entry was the third draft to claim a bucket the rule does not license, and the third caught by a review lens rather than by re-reading.** That recurrence is worth more than the bytes.

⚠️ **What rule 8 cannot see.** It measures bytes of adopter-facing surface; #127's benefit is tokens per review round. From `memory/review-ledger.tsv`, re-derived 2026-09-12: per-round sums run **121k to 485k tokens**, the largest being the four-lens #133/#140/#149 round at **485,021**. ⚠️ **The widely-quoted 557,442 figure appears nowhere in the ledger** — it is an adopter's session recorded in a comment on #126, not this repo's, and two drafts of this entry cited it as ours. **This release's own review round cost 359,568 tokens across three lenses** and found five blockers, which is the cost side of the same argument stated honestly.

## v1.40.0 (2026-09-10)

### `review-changes` becomes a user-global skill, with a per-repo profile

🔴 **The problem this fixes was measured on an adopter, not imagined.** `review-changes` shipped
project-local because its risk-tier table and guarantee lens named files in the adopting repo's
tree. That made every adopter's copy a **re-mapped fork**, which `/update-drift` structurally
cannot check: it compares project files by *stamp* and user-global skills by *bytes*, and a
re-mapped project-local copy is neither. The method this file offered instead was to eyeball the
diff — and the same sentence conceded that "eyeballing a 577-line diff is not a method".

**Measured on an adopter (2026-09-10):** its copy had drifted to 768 lines against 475 here, and was
missing the **second half of the #64 fix from v1.26.1 — eleven releases back**. Its Step 1 file-list
command carried no `"$BASE"...HEAD` term, so the tier table, the Unclassified section and the report
header saw only unstaged + staged work: on a pushed-but-unmerged branch the header read `0 files
changed` while the magnitude gate one section later read `3`. That is #64's Round 3 recurring in a
fork nobody could diff. The adopter had run `/update-drift` and it reported everything current,
correctly, because that file is outside what it can see.

**The split.** The skill body is now generic and names no project's files. Each repo carries
`.claude/review-profile.md` (new `templates/review-profile.md`) holding its risk tiers, guarantee
surfaces, test baseline and project-specific carve-outs.

- **`review-changes` moves to `GLOBAL_SKILLS`** in `scripts/install-global-skills.sh`. One installed
  copy serves every repo and is re-copied on each release like `curate`, `audit-context` and
  `update-drift` — so drift becomes byte-detectable by the check that already exists.
- ⛔ **The skill STOPS when a repo has no profile.** There is no safe default: with none, every path
  falls through to LOW, which is indistinguishable from a review that ran and found the change
  unimportant. Refusing is cheap; a silently-LOW battery on a HIGH change is the one failure this
  skill exists to prevent.
- ⭐ **The tier/guarantee invariant is now checkable inside one file.** "Every path named in the
  guarantee lens must sit in the HIGH row" previously spanned the skill (table) and the lens
  (guarantees), which adopters rewrote *independently* — so the invariant broke silently, and a
  guarantee that can never fire renders as a clean pass. Both halves are in the profile now.

**Adopter action required.** Copy `templates/review-profile.md` to `<repo>/.claude/review-profile.md`
and move your tier table and guarantee list into it — they are already written, in your local skill
copy. Then delete `<repo>/.claude/skills/review-changes/` and install the global via
`scripts/install-global-skills.sh`. ⚠️ **Check the two halves against each other while you move
them**: a guarantee whose path tiers below HIGH has been dead for as long as it has been there.

### `audit-context` Step 4 shrinks by 82%: the spec moves beside the code

Step 4 was **30,486 characters — 71% of that skill** — and it specified, in prose, an algorithm
`tests/fixtures/reference-integrity/refcheck.py` already implements. Every audit loaded all of
it and then ran the script anyway.

- Step 4 is now **5.5k**: the invocation, a five-line gloss of the rungs so the report reads
  without the spec, the three-outcome verdict, the report sections, and the liveness rule
  (seed a break before trusting a short findings list).
- The rules move to **`tests/fixtures/reference-integrity/SPEC.md`**, beside `refcheck.py` and
  the `run.sh` that seeds the defects each one exists to catch — which is where someone
  *changing* the checker looks. ⚠️ Two copies of one algorithm can disagree; the file says so
  and names the script as authoritative.
- The skill body drops **43,173 → 18.3k chars**. `docs/rationale/audit-context.md` is unchanged
  and keeps its own role (superseded drafts and refuting measurements) — the split here is
  spec-versus-invocation, not argument-versus-decision.

Size baseline re-locked after the reduction so it cannot drift back.

### Also

- **Size budget raised 257,614 → 260,183 bytes** (+2,569), recorded via `--raise-budget`, for
  `templates/review-profile.md`. Per *adopter* the change is a reduction: a 768-line re-mapped local
  skill becomes a 472-line global one plus a ~50-line profile.
- `templates/README.md`, `docs/GUIDE.md` and `adopt.md` updated for the scope change. The GUIDE's
  "Where a skill lives" row for `review-changes` said **"project-local, never global"** with a
  rationale that the split has now removed; it is corrected rather than deleted, since the reasoning
  was right for as long as it held.

## v1.39.0 (2026-09-07)

⚠️ **The bump moved from PATCH to MINOR while this entry was being written, and the reason is the v1.10.1 precedent read literally**: documentation-only changes are PATCH; **new behaviour is MINOR**. The #144 work this section opened with was a message and a prose fix, so PATCH was right for it. The adopter batch below adds new *behaviour* to two shipped skills — a BOM strip, a two-stage frontmatter decision, and two new skip arms in `curate`'s extractor — and an adopter pinned at v1.38.0 who upgrades gets different dispositions on inputs they already have. That is a MINOR, and calling it a PATCH would have understated it in the one file adopters read to decide whether to upgrade.

⚠️ **Adopter action: re-install `curate` and re-copy `review-changes`.** Both shipped skills changed — `git diff v1.38.0..HEAD --name-only -- templates/ adopt.md README.md docs/GUIDE.md` returns `docs/GUIDE.md`, `templates/curate.md`, `templates/review-changes.md` and nothing else. `curate` is user-global, so a stale global copy is the one every repo loads; `review-changes` is project-local by design, so each repo carrying it needs its own re-copy. An adopter who does neither keeps the defects below — including a frontmatter skip that silences whole well-formed files.

**The adopter batch: four reported defects on two shipped skills, every one reproduced here before it was touched.** #150 parts 2–3, #151, #142, and the decidable half of #141. Each was measured against a **5,168-file, nine-repo estate** rather than against this clean tree, per the hostile-repo rule — ⚠️ but see the BOM paragraph: for one of them the estate population is **zero**, so that measurement is a control on the others and not evidence for it.

⚠️ **#150 part 2 was NOT fixed. It is now documented, and the reason is three refuted fixes.** A fenced block indented four spaces is scanned as markdown, because `sub(/^ ? ? ?/, "", bare)` strips at most three leading spaces and four is the ordinary shape inside a list item. Every attempt to widen that bought a worse class, each found by the review round rather than by the estate:

| attempt | what it bought |
|---|---|
| strip all indentation | an 8-space marker inside a python block became a *close*; a balanced real file reported `unclosed` |
| bound the close relatively (`ind <= find + 3`) | a top-level indented **code block** containing an unpaired marker opened a fence and **silenced the whole file**, losing a lossy row the shipped version reports |
| add CommonMark's no-info-string rule for closes | correct per spec, and moved **18 files** in the estate (8 stopped reporting, 10 started), none cheaply adjudicable |

The class being fixed has **zero instances in the 5,168-file estate**, and it is a *visible* false positive; two of the three fixes traded it for silence. Reverting restores output **byte-identical to the shipped version across all 5,168 files**. So the step now documents the class in "Known blind spots" — which is what part 2 asked for, since it noted the class was in neither list — and **T11 pins the false positive as a test**, so a fourth attempt has to argue with a fixture rather than with prose.

**A leading `---` is a valid thematic break, and the frontmatter skip ate whole well-formed files (#151 part 1).** The skip opened on line 1 alone, so a file beginning `---` then a blank line then a heading reported *"no check ran on any line"* while a genuine lossy row went unexamined — the **silencing** direction, which is the one a denominator guard must not have. Line 1 now only *arms* the skip; the first non-blank line decides, since real frontmatter opens with a YAML key.

⚠️ **Three corrections to the fix as filed, each measured.** Confirming on line 2 alone reports Obsidian's own frontmatter as a malformed table (Obsidian writes `---`, a blank, then the key); it does the same to the **10 estate files** that open with a `#` YAML comment; and it does the same to a quoted key. So blank lines **and YAML comments are scanned past** rather than deciding, and a quoted key counts as a key. Populations, stated because a no-change result over an empty one proves nothing: **1,166** estate files open with a bare `---`; **1,162** carry a plain key on line 2; **4** change behaviour, **2** of them the Obsidian shape and **2** the same blank-then-key form in `.specify` templates — all benign.

⚠️ **The residual cost is a FALSE POSITIVE, not lost detection, and the first draft described it as the latter.** A frontmatter whose first deciding line is a block sequence, a `%YAML` directive or a key containing spaces is not recognised, and its closing `---` can then report as a delimiter row — the #52 class the skip exists to prevent. `#` cannot be made to decide, because a YAML comment and a markdown heading are the same bytes, and the heading case is what #151 is about. Both directions are now in "Known blind spots". Seeded as **T10** (asserted with an exact message, since the pre-fix behaviour also printed something — the wrong thing), **N10**, **N11** and **N12**, with ablations **A7**, **A8**, **A10** and **A11**.

🔴 **The BOM fix shipped broken to `master` and CI caught it — the clearest case yet for why CI is a different instrument and not a slower copy of the local run.** The first form was `substr($(0), 1, 3)`, which counts **bytes** in mawk and **characters** in gawk under a UTF-8 locale, where a BOM is one character. Local: 15 fixture suites and 13 lint rules green, plus a review lens asserting the guards *"behave identically under mawk, nawk and busybox awk"* — an unmeasured absolute that omitted gawk **because there is no gawk on this machine**. CI has one, went red on the push, and took six ablation kill-sets with it. Now `sub(/^\357\273\277/, "")`: a regex matches the same bytes under either reading and hard-codes no length in disputed units. ⚠️ **The fixture cannot catch this locally by construction** — it runs the extracted program in the ambient locale — and its `N9` comment now says so, because a green local run is not portability evidence for that row.

**A UTF-8 BOM defeated the skip outright (#151 part 2).** `NR == 1` cannot match `\xef\xbb\xbf---`, so the exact false positive the skip exists to remove came back. Stripped now, in octal rather than `\x`, which is a gawk extension. ⚠️ **The estate holds zero BOM files** — a count reported from a tree that is not in this repo, so no reader here can re-derive it; a positive would have been a path printed by a scan for a leading `EF BB BF`. So a real-tree run cannot tell this fix from a disabled one. ⚠️ **And `N9` is the whole evidence, not `N9` and `A9`: this release's own CI log shows `A9` PASSING on the run where the strip was broken.** `ablate()` scores a case by empty against non-empty, so when the unmutated program already reports on `n9` the mutant reports too and the sets match. `gh run view 34091734140 --log` on `64f737b`: `FAIL n9_bom_fm.md reported [...]` beside `PASS ablation A9 drop the BOM strip fails exactly [n9_bom_fm.md]`. **An ablation cannot fail when its own kill-set is the case that is already reporting** — the scope clause matters: the same run shows `A1`/`A4`/`A5`/`A7`/`A8`/`A11` failing *because* `n9` leaked into their sets. `A9` shows `N9` is load-bearing *given* a working strip, and nothing more.

**Two stale hedges and one false claim (#150 part 3, #151 part 3).** Frontmatter *at* line 1 no longer reports, so it is out of the false-positive list. The lone-CR hedge warned about the noisy half and not the quiet one: with the fence as the file's first construct a correctly closed fence reports as unclosed, but **with a heading above it the file goes entirely silent**, losing a row the identical LF file reports. Both measured. And v1.36.1's note that Step 1.5 *"catches this exact shape"* was **false for the rule it states** — the guard needs two risky tokens and the one-token form is what prettier 3.8.1 corrupts. The note now says backstop, not coverage.

⚠️ **The emphasis guard was NOT widened, and the measurement is recorded so the decision can be revisited rather than re-derived.** Relaxing it to one token costs **33 new hits over 5,168 files**: **19** sit in adopter *installs* of this same skill across 8 repos, where the shape is described in prose — ⚠️ **zero of them are in this repo**, so a run here measures 2 new hits, not 33, and the estate is the only instrument that sees the rest. Of the **14** outside those installs, **11** carry the risky token inside a bold run opened on the same line — the genuinely corruptible shape — while **3** are cross-line bold continuations, the broadening this guard already rejected. That is a precision change to a judgement instrument and belongs in its own issue with its own fixture, not folded into a message fix.

**`curate` reported an assertion of ABSENCE as a dead reference (#142).** `audit-context` Step 4 has skipped that class since v1.15.0; the extractor had no equivalent arm, so **two shipped checkers gave the same input opposite dispositions** — reported by an adopter who hit it twice, the second time in the text they wrote to record the first. The arm now covers all three shapes, and **three spellings of the negation** rather than the one its sibling still handles (#155).

⚠️ **Span-scoping is the load-bearing half, and the first draft got it wrong in the one place the sibling checker had already measured.** Two things are needed. A fragment is skipped only when **every** occurrence of it sits inside a marker — otherwise the same path struck once and referenced live once is silenced, which is how a real deletion hides. And each marker binds **its own span, never its line**: the first draft matched `**Deleted**:` to end-of-line, so *"`docs/retired.md` — use `docs/replacement.md` instead"* silenced the live replacement too. `audit-context` states that rule with its own measurement (line-scoping dropped 4 references on 2 lines in one adopter repo, 3 load-bearing), so the draft **re-created the exact divergence #142 exists to remove**, on the case the sibling had already paid for. Both are seeded true positives now, with `absence-arm-unscoped` and `deleted-marker-line-scoped` proving each row can fail.

⚠️ **The "three spellings" claim was a comment, not a measurement, for one round.** Only `! test -f` was seeded; collapsing the alternation to that one spelling left the whole suite green. `test ! -f` and `[ ! -f` are seeded now, and `negation-one-spelling` ablates them. Prose absence (*"no `docs/GUIDE.md` counterpart here"*) stays undecidable and is documented as a convention: drop the backticks.

**#141 is fixed only where it is decidable, and the refusal is the finding.** `ExecStartPre=wait_for_edh.sh` reached DEAD because the cross-repo arm keys on a first segment an unqualified token does not have; a `key=value` token with no `/` is now skipped. ⚠️ **The proposed sibling-uniqueness gate was refused on a measurement.** `tests/fixtures/dead-reference/` already carries the seeded true positive that decides it — a bare `package.json` that must stay DEAD — and the gate would pass that row **only because the synthetic estate has no sibling `package.json`**. The real estate has **3**, and **35** siblings hold a `README.md`. So the fixture would go green while the fix broke that exact class in the field: a fixture asserting the hole is correct, caught before shipping rather than after. #141 stays open.

**`docs/GUIDE.md` gains the `effort:` frontmatter note.** In the 2.1.263 bundle the key sits in the same frontmatter string table as `allowed-tools` and `disable-model-invocation`, and an effort enum occurs elsewhere in the binary. ⚠️ **That is an adjacency in a string table, not a schema this repo has exercised**, and the two facts come from different places — so the key ships as probable and the value list as unconfirmed. The consequence that *is* checkable: a pin becomes part of the bytes `install-global-skills.sh --check` compares — **against the tracked working-tree copy, not a release tag**. ⚠️ A first draft had this backwards in both files. Releasing does not *clear* a pin's drift, it *causes* it: on an unreleased tree the tag branch excuses the mismatch as `nothing to refresh yet`, and only once the tag moves does `--check` report drift, until the global is reinstalled.

**The templates budget was RAISED TWICE in this release — the eighth and ninth raises in this ledger.** ⚠️ **"Against one shrink" is dropped from this count deliberately**: `grep -c '^# ratcheted down' tests/lint/size-baseline.tsv` → **5**, and H-022 never defined whether a ratchet-down is a shrink for its denominator. Say raises, which is counted, not shrinks, which are not. Re-derive rather than read this paragraph: `grep -c '^# RAISED' tests/lint/size-baseline.tsv` → **9**, and `git show v1.38.0:tests/lint/size-baseline.tsv | grep '^# BUDGET'` → **249600** against **257,614** at the release commit, so the release-level delta is **+8,014**, not the +7,317 of any one raise. The eighth (2026-09-06) is +7,317 b, re-derived per file with `git show HEAD:<path> | wc -c`: `review-changes` +4,028, `curate` +3,289, then ratcheted down to 257,360. The ninth (2026-09-07) is **+275 b** and its trigger was **CI, not a lens** — the comment recording that the BOM strip must be a `sub`, on the shipped surface, because there is no gawk on this machine to re-derive the reason from. Then **ratcheted back down three times, to 257,614**, when the review below paid for its own correction out of the comment it was correcting, rather than taking a tenth raise — the second time in nine raises the hatch was available and declined (H-022). ⚠️ **Two drafts of this paragraph were stale in the same way, an hour apart.** The first said *"the eighth raise … all dated 2026-09-06"* and did not mention the ninth at all, written before the CI fix and never re-derived after it. The second quoted **257,635**, correct when typed and false within the hour because the ratchet that paid for the next fix moved it; a third draft quoted an intermediate that no artifact now holds, which is worse — unverifiable rather than merely stale. **A number is stale the moment the thing it measures is edited again, including by the edit that cites it.** ⚠️ **Two drafts of this paragraph got H-022 wrong in opposite directions**, which is worth more than the raise. The first called it *"evidence FOR"*; the second called it *"refute-leaning"*. H-022's rule is: *"Three or more raises for NEW CONTENT without an attempted shrink confirms it. Zero raises, or raises confined to correctness fixes **with shrinks found for the rest**, refutes it."* A shrink was **attempted and refused** — `curate.md`'s five largest passages are instruction, not archaeology — so no shrink was *found*. The refute condition has two conjuncts and only one holds; the confirm condition does not hold either. **This raise falls in neither bucket, and saying so is the honest entry.** ⚠️ H-022's own revisit trigger — *"any release in which `--raise-budget` is used twice"* — has fired, and this raise alone exceeds the previous seven combined.

Paid on the other budget: `CLAUDE.md` **−190 net** (39,749 → 39,559 b). ⚠️ **Two drafts of that ledger note carried wrong numbers, and the second is the more instructive.** Draft 1 said **−344**, which is the gross of the five `templates/` rows alone (all eight are 1,090 b) and not a net change at all. Draft 2 said **−271** — *correct when written, and stale within the hour*, because `CLAUDE.md` was edited again afterwards. That is through-line bullet 7 happening inside the paragraph that cites it: a number copied to a second surface stops being checkable against its source. Re-derive at commit time; never recall. Eight Key Paths rows went: **five** duplicated their Architecture-tree entry — two verbatim, two where the tree line additionally carried a version, and one (`templates/project-file.md`) where the tree line is the *shorter* paraphrase, so a little description was lost rather than deduplicated — **two** were merged into rewritten tree entries, and **one**, `tests/lint/skill-sync.sh`, was dropped with its fixture pointer restored to the tree line in the same change.

**`CLAUDE.md`'s fixture counts become commands, having been wrong before this change touched them.** It claimed *"40 rows, 16 ablations"* for `dead-reference` while the file at **`v1.38.0`** held **35** and **15** — #93's class, fourth instance, found by measuring rather than by reading. ⚠️ **A draft of this sentence said "at HEAD", and HEAD moves**: `7dd50d3`, in this release, took the same two commands to **46** and **21**, so a reader running them at v1.39.0 matches neither number. A count pinned to a moving ref is the defect this paragraph is about, committed in the sentence reporting it.

**The unclosed-frontmatter guard understated what it lost (#144).** Reported by an adopter. `review-changes` Step 1.5 printed *"unclosed YAML frontmatter — NO table in this file was examined"*. The `infm { next }` that swallows the file sits above the fence-tracking and emphasis blocks as well as the table block, so **all three checks are lost, not one**. Measured on one body written twice, the frontmatter opened at line 1 and closed, then the closing `---` typo'd as `----`:

| closing `---` | findings |
|---|---|
| present | 3 — a lossy table row, an emphasis span, an unclosed fence |
| typo'd | 1 — the frontmatter message |

It now reports **"no check ran on any line of this file"**. ⚠️ Not *"no line was examined"*, which is the adopter's own field-tested wording and is still an overstatement: the `\r` strip does run on every line. What is measurable is that no *check* runs — every finding `printf` sits below that `next`, and END's fence rule reads a variable set only inside the skipped block. This is the Hard Constraint on absolutes in descriptions applied to a fix for a message that was wrong in the same way.

**The neighbouring enumeration made the same understatement.** Step 1.5's prose said *"Hits come in three shapes"* and named the table, header and fence cases, omitting the emphasis finding shipped since #50 and the frontmatter guard itself — nine lines below the message being corrected. Now five, named.

**Seeded**, since a message is a claim: `tests/fixtures/step15-tables/` gains **T8** (unclosed) with **T9 as its control** — the same body with the delimiter closed, asserting three findings of three different kinds, so T8's single line is a measured loss and not an empty body. Ablation **A6** is the only one in that suite testing a *message* rather than a firing.

⚠️ **Four defects in this change were found by review, none by the suite, and two were created by the fixing.** Recorded because the pattern is the point:

- The first fix wrote `typo'd` into a comment inside the single-quoted awk program. **Lint rule 11 caught it** — an adopter copying the block would have got a shell error.
- The first draft paid for its size growth by moving prose into `docs/rationale/review-changes.md` **and pointing the skill at it** — re-creating the dead-pointer class that `beb37da` had removed from these exact files hours earlier in v1.38.0 (#139). `git grep -c docs/rationale -- templates/ .claude/skills/` returned 1 in each file where HEAD returned nothing. CLAUDE.md's #41 shape, one file over, same day.
- The first rationale draft said an **"unopened"**-and-never-closed frontmatter triggers the guard. An unopened frontmatter never sets `infm`; every check runs normally. Refuted by measuring it.
- The first assertion used `grep -qF` — a **substring** test — and the first ablation mutated the very literal that assertion grepped for, so it could not fail by construction. A message *appending* a false narrowing to the true one passed the whole suite green. The assertion is now an exact comparison and A6 appends rather than replaces, which is what makes it a measurement instead of a tautology.

**Lint rule 13 — no maintainer-only path on an adopter-installed surface (#139, promoted per #127).** The dead-pointer class regressed **within a day** of the deletion-only fix that cleared it, in the same two files, and cost a full review round to find. That is the promotion criterion: a finding that recurs is paid every round, a check is written once. `tests/lint/maintainer-path.sh` scans `templates/` and `.claude/skills/` — tracked **plus untracked-not-ignored**, because rule 12 shipped with a tracked-only population and passed clean over its own fixture.

⚠️ **The denylist is one entry, and that is a measurement, not caution.** Over the current surface `CHANGELOG.md` has 17 hits, plus `tests/lint/run.sh` and `tests/fixtures/` — all legitimate, since an adopter has their own changelog and the guarantee lens names files in the adopter's tree by design. A broad "maintainer path" rule would report every one. Add an entry only with a measurement showing it is never legitimate there.

The class is at **0** in this repo, so a run over the real tree cannot distinguish a working rule from a disabled one. `tests/fixtures/maintainer-path/` seeds it: 3 positives (template, reference install, and an **untracked** file), 4 negatives including the two legitimate classes above and a declared exemption, exit-code cases for findings / clean / **empty population**, and 2 ablations whose kill sets are measured.

**Also**, and stated as measured rather than as remembered: across this work `templates/review-changes.md` **grew** and `docs/rationale/` grew more. ⚠️ **A draft of this paragraph claimed the template "shrank 206 bytes"** — 206 was an intra-session intermediate, not a net against the parent commit, where the file grew. That is the fourth fabricated byte count in this session and the second inside a paragraph about honest byte accounting. Re-derive rather than trust: `git show <ref>^:<path> | wc -c` against `git show <ref>:<path> | wc -c`, and `tests/lint/size-baseline.tsv` records both the per-file rows and the `# SPILL` total in the same commit. `CLAUDE.md`'s counts for this fixture become **commands**, having been wrong before this change added to them.


🔴 **Step 5's own statistic was stale on the shipped surface, and the instrument behind it was missing a whole session.** `templates/review-changes.md` prints the command that re-derives its numbers; running it refuted the prose beside it — the skill said **14 introduced / 178 findings / 52%** where the ledger gave 15 / 190 / 54%. ⚠️ **Then the ledger itself turned out to be the bigger defect**: the session that ran five lenses on the evening of **2026-09-06** and committed them as v1.39.0 the next morning appended **none** of those rows, including the round-2 pass whose **nine findings were nine-of-nine `introduced`** — the largest single contribution this statistic has ever had. Reconstructed from the subagent transcripts (exact `calls` and `seconds`; `tokens` taken from the transcript rather than the task notification every other row used, which the row notes disclose along with the ±4% that costs). Re-derived once, from the completed ledger: **24 introduced against 13 missed — 65% of those pairs — and 24 against 219 counted findings, 11%.** The shipped figure moved from *half* to *most*. **A ledger that skips the session with the worst result flatters the thing it measures**, and the skill quoting it had been wrong through v1.38.0 as well.

**`docs/seeded-defects-and-ablations.md` gains the failure mode this release found: an ablation cannot fail if its kill-set is already failing.** A typical ablation scores *reported* against *silent*; when the unmutated check is already reporting on the seeded case — because the guarantee is broken — both original and mutant report, the sets match, and the ablation prints PASS **because** the thing it guards is broken. The CI log has the FAIL and the PASS four lines apart. Two rules follow, and they are adopter-facing: **read an ablation's PASS together with its own seeded case**, and **read ablation results only over an otherwise-green suite**. This is the sibling of the co-seeded-control rule already on that page, and the sharper one.

## v1.38.0 (2026-09-06)

**MINOR.** Three blocker fixes on adopter-facing surfaces, all found by review of the fixes for the *previous* three blockers, plus seven issues filed from adopter reports the same day. Checkable rather than counted: `git diff --name-only v1.37.0..v1.38.0 -- templates/ README.md adopt.md docs/GUIDE.md`.

⚠️ **Adopter action: re-install the user-global skills, and re-copy `review-changes` if you carry it project-local.** An adopter who does not is not broken — they keep the defects below, one of which lets a review report a clean result on unreviewed content.

🔴 **The headline: `review-changes` could certify a clean result on wholly unreviewed content, and had been able to for eight releases.** The baseline fallback set `$BASE` to the root commit, but `"$BASE"...HEAD` diffs from `merge-base(BASE, HEAD)` — which **is** the root — so the root's own content was excluded while the message announced *"reviewing the whole branch instead"*. Measured: a repo whose entire change is its first commit returns empty from **all four** Step 1 commands while `git show --stat HEAD` lists the file, and Step 1's terminator then says "nothing to review". `git init` plus one commit is the shape our own docs suggest for trying the skill out. The Step 1 guard could not catch it, because `$BASE` **did** resolve. Reported by an adopter's adversarial lens (#149).

### The review of this release found 25 defects in it, five of them blockers — and two were created by the fixes being reviewed

Four cold lenses, one round, on three fix-commits that had already passed twelve lint rules, fourteen fixture suites, CI and the author's read. **485k tokens, 168 tool calls, ~54 agent-minutes**, recorded as four rows in the review ledger.

⭐ **The measurement that changes the policy**: **all four lenses found the top blocker**, so the "lenses return disjoint findings" claim carried from a single earlier observation is *not* the mechanism — and **adversarial found two blockers alone while shell-correctness found one alone**. A two-lens round ships a blocker whichever two you pick. What breadth buys is the defects nobody predicted. `templates/review-changes.md` Step 5 now says that instead.

**The three blockers in the fixes:**

1. ⚠️ **The `#118` cross-repo remedy took three drafts and the first two shipped wrong in opposite directions.** Rung 4's candidate window is `lines[i-1:i+2]`. Draft 1 scoped the remedy by the line's *content* (*"a line carrying no unqualified reference"*) — satisfiable exactly while still turning a **resolved** neighbour into `AMBIGUOUS`. Draft 2 scoped it by distance from *any* reference — which put the name outside its **own** reference's window, so **the remedy stopped working at all**. Draft 3 states both halves: on or beside *this* reference, at least two lines from any *other* unqualified one. Seeded T42 and T43, so neither wording can return silently (#133).
2. ⚠️ **`UNRESOLVED` had three causes, not two.** `_tree` filters `PRUNE` — which holds `target` and `dist` — and `rglob` does not follow directory symlinks, so a file that **exists** in the named sibling was reported gone or moved. A confident wrong answer about the filesystem, which this step's own code calls worse than a miss. It now asks `(sib / tail).exists()` first and reports present-but-unindexed as its own cause (#140, #154).
3. ⚠️ **The `ROOTFALLBACK` marker added for #149 failed OPEN across shells**, and one ablation **could never fail** — its must-die pattern was the unmutated outcome, and an identity mutation passed it. The marker is now printed as well as set, the terminator keys off the printed token, and `ablate` gains a `!pattern` form. **The first repair of that ablation was vacuous the same way**, in the fixture written to fix that shape.

**And two more the fixture could not see, because it ran in the wrong environment:** under `set -eo pipefail` the empty-repo abort never fired — `git rev-list` exits 128, `tail` exits 0, pipefail killed the shell before the guard, printing nothing. The fixture ran without `-e`, so it had certified an ordering it could not test. Every row now runs in four shell modes.

### Corrections to things this project had already published

- 🔴 **v1.37.0's Step 5 statistic was wrong on a shipped surface.** It said *"of the findings classified as to origin … 14 of 28, against 6 misses"*, with 33% of "all 43 counted findings". The ledger classifies **11 rows / 138 findings / 13 misses**, and 43 was the four-real-work-round subtotal presented as the whole. **52% belongs to those four rounds and nothing wider; whole-ledger it is 8%**, because most rows are seeded-benchmark runs whose `introduced` is 0 **by construction** — ⚠️ so the exclusion ran in the *flattering* direction, not the conservative one. Found by an adopter whose **doc-accuracy lens verified every figure as ACCURATE** against `docs/rationale/review-changes.md`, where the same numbers were stated identically, while their adversarial lens refuted them against the TSV: **internally consistent, externally wrong, self-corroborating copy**. The claim now ships with the `awk` that re-derives it — in `$(N)` form, because lint rule 9 caught a bare `$1`/`$9` the argument substituter would have eaten (#77).
- ⚠️ **Every dead `docs/rationale/` pointer is out of the adopter-installed surfaces** — 3 from `curate`, 2 from `review-changes`. They resolved in this repo and in no adopter's tree, so lint rule 1 read them as live in the only place it runs. Four estates reported or stripped them. `git grep -c 'docs/rationale/' -- templates/ .claude/skills/` returns nothing at this tag (#139).
- **"over-reporting is the safe direction for a review tool"** stood twice more in the file whose runtime message had just been corrected to say the opposite. **"a synthetic four-repo estate"** was three.

### Maintainer infrastructure

- **New fixture `tests/fixtures/baseline-fallback/`** — the Step 1 block is *extracted* from the template, and every row runs in four shell modes. `MIN_GATES` was still 13 while 14 suites ran, so this release's own new fixture could have been deleted with the suite staying green; it is 14 now.
- **Lint rule 10 parsed only single-quoted `ablate` arguments**, which is why the vacuous ablation shipped unseen. It reads both quote styles now, seeded four ways. ⚠️ One draft of a seeded row was itself wrong — a real mutation expected to be reported.
- **`write_baseline` replaced its note with the next one**, so two of five raise reasons had vanished while the header promised they were "recorded below". Notes accumulate now, and the lost reasons are restored.

⚠️ **The size budget was raised five times in one session and shrank once**, and the one shrink only happened because #139 forced a deletion. The fourth raise's reason says *"the last one that should ever be waved through"*; a fifth followed. **A budget whose escape hatch is always available and always taken is a log, not a gate** — registered as a hypothesis rather than fixed by guess, because every raise here paid for a correctness fix, which is the case a budget should yield to.

## v1.37.0 (2026-09-05)

**MINOR.** Twelve issues closed (#107 #108 #109 #110 #116 #118 #119 #120 #121 #124 #125 #131) and new behaviour on every adopter-facing surface — checkable rather than counted, because a count of *four* stood in this header while more had already changed: `git diff --name-only v1.36.1..v1.37.0 -- templates/ README.md adopt.md docs/GUIDE.md`. New files too: `docs/seeded-defects-and-ablations.md` and five `docs/rationale/` pages.

⚠️ **The headline is not the bug count, it is what the bugs cost to find.** This release's own review found **thirteen defects, four of them blockers**, in work that had already passed twelve lint rules, thirteen fixture suites, CI and the author's read — and one of the fixes for those was wrong in the opposite direction within the hour, caught by CI rather than by the local run. The base rate this repo keeps re-measuring is unchanged.

⭐ **The finding that changes policy**: `memory/review-ledger.tsv` shows **half of classified review findings were defects the previous round's own fixes created**, not misses. So the cost of the review loop is driven by the defect rate of *fixing*, and a round cap on its own ships the introduced defects. `templates/review-changes.md` gains **Step 5** for that.

### The review of this release found thirteen defects in it, four of them blockers

Two independent cold lenses, one round, on the whole session diff (1,082 insertions, 25 files, 14 commits) — a doc-accuracy lens and a correctness lens, run cold rather than as forks precisely because a fork inherits the blind spots that produced the diff. **Everything below had already passed twelve lint rules, thirteen fixture suites, CI, and the author's read.** The two lenses returned **disjoint** findings, which is the second measured instance of that this session and the reason the new Step 5 forbids collapsing lenses into the author's context to save tokens.

**Both blockers were claims that contradicted the change shipped beside them:**

1. **A refuted number left standing above its own correction.** The `introduced`-vs-`missed` table was introduced by *"5 rounds, 28 findings"* while the paragraph below it — and three places in `docs/rationale/review-changes.md` — said **4**. The correction had been written; the headline had not been updated to match. **That is this repo's signature defect, appearing in the entry that documents this repo's signature defect.**
2. **A fix announced but not made.** This entry said the duplicated 35% padding figure had been *"removed from the skill"*. Both the 35% and 61% figures were still there when review checked. The entry described a convention violation, prescribed the fix, claimed it, and shipped without it. Now actually removed — `grep -c '35%\|61%' templates/curate.md` returns 0.

**The second lens found two more blockers, and the first is a regression this release introduced:**

3. ⚠️ **The `#108` source-extension list broke real runtime state.** `.ts`, `.js`, `.php`, `.c` and `.h` were in it, and its comment claimed the only residual gap was a generated `data/schema_pb2.py`. **That claim was unmeasured and wrong.** Three ordinary real-world paths regressed from `runtime state` to a bare `UNRESOLVED`: `var/cache/prod/App_KernelProdContainer.php` (Symfony's compiled container), `data/segment0001.ts` (MPEG transport stream, not TypeScript) and `cache/bundle.js` (bundler output). Worse, their heads — `var`, `data`, `cache` — exist locally, so **#118's new hint cannot fire for them either**, and the adopter gets the unactionable row #118 was written to reduce. **An extension whose meaning depends on the ecosystem is not evidence of source.** The list now holds only extensions with no common data or build-artifact meaning; N37 seeds all three, and restoring the broad list fails it while leaving T32 green.

4. ⚠️ **Rule 1's no-work-tree skip exempted `.claude/skills/`, which the comment three lines above says is never exempt.** `.claude/skills/` is *negated* in `.gitignore`, so it is tracked and present in a tarball — a dangling pointer under it is a real break whether or not git can be asked, and it scanned clean. **And the coverage line printed "exempt (absent AND gitignored)" when no `check-ignore` had run**, asserting a test that did not execute. The skip is now scoped to `memory/` alone, and the line reads `UNVERIFIED — rule SKIPPED` when it is.

⚠️ **The fix for blocker 4 was itself wrong, and CI caught it — not the local run.** Refusing to exempt the whole `.claude/` arm under the skip re-created #125's original symptom for a different path: a **false FAIL on `.claude/settings.json`**, which *is* gitignored and legitimately absent, and which is precisely what the skip exists for. The arm splits in two — `.claude/skills/` is never exempt because it is tracked; everything else under `.claude/` is. **Both halves were got wrong once**, in opposite directions, within one hour.

⚠️ **And two ablations went inert as a side effect**, each refusing rather than passing: A5's mutant anchored on `^printf`, which the new if/else indented, and A3's expectation widened because its unanchored mutant strips every skip counter. *"Changed nothing"* is the report that makes an ablation worth having — a mutant that silently applies to the wrong line still says PASS.

**One more, from the same lens:** `_` had been added to the whole-token boundary class, which **ate markdown emphasis** — `_alpharepo_`, ordinary italics around a repo name, stopped marking the sibling it names. A repo name containing an underscore is rarer than italics around one, so `_` is a separator again. N38 seeds it.

**Three accepted and documented rather than fixed**, because each is a real trade rather than a defect: an intra-sibling `COLLISION` short-circuits before later siblings are examined (both outcomes say *no single provenance*, which is the actionable part); skipping same-repo PR runs means `refs/pull/N/merge` is never tested, which is safe only because this repo merges locally — ⚠️ **and would be wrong twice if these ever became required checks**, since a required check that never runs sits pending forever; and `--raise-budget` used to rewrite the `# SPILL` line, **erasing a same-commit moving-bytes payment before anyone could see it** — a raise silently laundering exactly the move #131 exists to surface. That last one is now reported before the baseline is rewritten.

**Seven more:**
- **`+1,653` was `+1,652`**, stated twice, and re-derivable two ways (`git show 1181cae:… | wc -c`, and the ratchet's own baseline delta).
- **"twelve gating fixture suites" beside a new "thirteen"** in the same file — fourteen directories, one declared not-a-gate. The release that fixed a rule-catalog undercount left a stale count next to it.
- **The bullet arguing that the index must be budgeted in *characters* gave its only evidence in tokens** — "127 lines and ~46k tokens" against a cap stated in chars, without saying it was several times over.
- **Two of four external citations in the new adopter doc had no source**, and the entry claimed they were "recorded with URLs in `memory/`", which is **gitignored** — unreachable for the audience the doc is for. All four now carry links inline, with a line saying none is this framework's own measurement.
- **An unmeasured superlative on three surfaces** — *"the part of this framework with the most measured catches"* — now hedged to *"the most catches on record"*.
- **`"Every example below is a real check that was green while broken"`** included a template family that was never run at all: a neighbouring failure, not that class. Reordered and relabelled.
- **`ablat` appears in 0 files under `docs/`** was left in the present tense in the entry announcing the page that changed it to three.

⚠️ **And #128 had updated the naming tables but not `adopt.md`**, which is normative under the same Hard Constraint — it still enumerated the pre-fix conventions. Worse, `docs/GUIDE.md` carried the load-bearing qualifications (Claude Code is not an adopter; Windsurf's rule directory is legacy; some tools read both files) **inside an HTML comment**, invisible in the rendered guide, where the table now read `AGENTS.md` flat. Both fixed; the qualifications are now visible prose.

### The budget could be paid by moving bytes to a surface it does not measure (#131)

Found by an adversarial review of this release's own first change, and then **exercised six times in the same session before it was fixed** — which is the argument for fixing it rather than noting it.

Lint rule 8 measures `templates/`. The sanctioned way to pay for growth is to move argument out of a skill into `docs/rationale/<skill>.md`, per the split convention. **`docs/` is not in the population**, so that move discharges the budget without reducing what an adopter reads: it relocates bytes across the boundary the rule happens to measure. Measured here: `templates/review-changes.md` +1,652 while `docs/rationale/review-changes.md` went **1,150 → 7,059**.

**Option 3 from the issue shipped: report the transfer, gate nothing.** `docs/rationale/` is now a second, reported-only population recorded as a `# SPILL` line in the baseline. When the surface shrinks while that population grows, the run says so: *"the surface shrank while docs/rationale/ grew: some of this payment MOVED bytes rather than removing them. Adopters read both."*

⚠️ **Deliberately not folded into the budget.** The split exists for a real reason and the costs genuinely differ — a skill body is paid **every invocation**, a `docs/` page only when someone follows the pointer. Pricing them equally punishes the split; pricing the second at zero is what a moving-bytes payment exploits. A discount rate would be a threshold picked rather than measured, and this repo has scars from those. Reporting invents no number.

**Seeded P6 with two controls, and the controls are what make it a check** — N5 (a genuine deletion with `docs/rationale/` untouched stays quiet) and N6 (rationale growing alone is not a transfer). Without them, "warn whenever a template shrinks" and "warn whenever `docs/` grows" would each score perfectly. Ablated: removing the report kills P6 and leaves both controls green.

⚠️ **Two of this repo's own guards fired on this change while it was being written**, and both are recorded because each is a check working:
- The new `spill()` added a second `find … -type f | sed`, so an existing ablation's mutation was no longer unique and the helper **refused to apply it** rather than mutating whichever function it hit first. An ablation applied to the wrong function still reports PASS while testing something else.
- A first draft of the new ablation passed a bare `'!'` as its pattern, so `grep -qF -- ""` matched everything and it reported *"mutant changed nothing"* for a mutant that changed exactly what it should. **An empty needle is a check that cannot fail** — lint rule 10's own subject, one file over.

### The size budget measured one file of a set, and the index in the wrong units (#109, #110)

Both reported by adopters, both from real instances, and both are the same failure at different angles: **a budget that measures part of a population reads green while the population is over.**

**#109 — one file of the auto-loaded set.** Step 0.8 checked the project file alone. Claude Code auto-loads the project file *and* a user-level memory index. Measured on an adopter: 31,613 + 9,941 = **41,554 chars, over the 40k hard cap**, while this step read 31,613 and reported *"comfortably under the 35k soft target"*. It had been wrong for roughly a fortnight, on every session, and was caught only because that adopter had recorded the pair by hand in an earlier audit — nothing in `curate` would have surfaced it. The step now sums **every file the tool loads without being asked**, and requires the set to be listed before it is measured, naming anything deliberately not counted.

**#110 — the index budgeted in lines while the cost is in characters.** `templates/memory-index.md` warns at ~200 lines, and a line count cannot see cell width: an adopter's index was **127 lines and ~46k tokens** — the single largest thing loaded each session — comfortably inside the line budget. Two auto-loaded files budgeted in non-comparable currencies means the denser one escapes. The line warning is now stated as a readability hint; the character budget is the cost. **And the footer-trim rule now applies to every auto-loaded file, the index included** — index rows for old sessions balloon into paragraph-length re-summaries of the very files they point to, and the existing reasoning transfers verbatim.

**Paid for by moving measurement archaeology out**, per the split convention: the prettier ignore-file cwd table and both table-padding measurements now live in `docs/rationale/curate.md`. ⚠️ **That move duplicated figures into both files** — the 35% and 61% padding shares — and *"nothing is duplicated between the two; if a claim appears in both, one of them is wrong"* is the convention's own rule. ⚠️ **A first attempt to remove them said so in this entry and did not do it**: both figures were still in the skill when review checked, so the entry announced a fix that shipped unmade. The skill now carries the *shape* of the finding and points at the rationale for the numbers; `grep -c '35%\|61%' templates/curate.md` returns 0. Budget raised +611 after those two payments took it down from +1,381.

### An ambiguous rung-4 match on a marked path had no legal move (#107, #118)

**#107** — a `<!-- placeholder -->` on a path that suffix-matched *several* siblings was reported as a stale marker whose own text said no single provenance exists. Every state was a finding: marked reports, unmarked reports a collision, and the prescribed *"qualify it instead"* is impossible against six candidates. An adopter re-triaged and re-dismissed the same row on every audit — the recurring cost the placeholder skip exists to remove.

Rung 2 already makes the opposite choice deliberately (#56: a suffix match *"is not evidence of intent"*, so it decides without adjudicating). **The argument is stronger at rung 4**: if six siblings match, that is not evidence the author meant any one of them, and the marker is then an accurate statement of intent. A marked path with no single provenance is now **enumerated as a declared placeholder** rather than reported. ⚠️ **Scoped to the marked arm** — the unmarked ambiguity report (#120) stays, because there it is actionable.

⚠️ **This required overruling an existing seeded decision, which is recorded rather than done quietly.** N19 asserted the row must appear in **FINDINGS**, on the principle that *"an ambiguity that vanishes is worse than one resolved wrongly."* That principle is untouched and is still enforced — the row must appear in the enumerated declared-placeholder section — but *which section counts as reported* changed. N19's first half, which forbids asserting a single neighbour, is unchanged and is the half that must never loosen.

⚠️ **The re-scoped N19 then produced a false negative from an unset variable**: it read `$PLACEHELD`, which is defined 35 lines further down, so it reported "not reported at all" for a row that was present. Computed locally now. A negative produced by an empty variable is exactly the broken-instrument shape this repo files issues about, and it appeared inside the fix for one.

**#118** — see the section below; both landed against the same arm.

### Rung 3 excused a source file because of the directory it sat in (#108)

Reported by an adopter running `/audit-context` with **seeded positives** — the right way to find this, and the reason it was findable at all. Two fabricated *source* names under `data/` were both classified as runtime state and the run printed `VERDICT: CLEAN — no findings (exit 0)`:

```
data/nope_not_real.json.py    -> "runtime state"   (excused)
data/fabricated_source.py     -> "runtime state"   (excused)
```

**The step's prose already carried the rule** — *"runtime state is data — a source file … is still source, and its absence is still a real break"* — so this was the check disagreeing with its own spec, in the direction that loses sensitivity. A source extension is no longer excused by the directory signal.

⚠️ **The prose was sharpened too, because it was ambiguous for exactly this case.** Its carve-out named a source file whose *name* contains "cache" or "state"; the failure was a source file **under a state directory**, which is the *other* positive signal. An agent following the text could reasonably have excused it. It now says the carve-out applies on either signal, name or directory. **So this is not an oracle-only fix** — the adopter-installed file changed, which is the question `CLAUDE.md` requires answering before closing a skill issue (#92).

⚠️ **Extensions, not a content test.** A generated source file that genuinely is runtime output — `data/schema_pb2.py` — now reports instead of being excused. That is the safe direction: a false finding is visible and arguable; an excused real break is neither.

**Seeded as T32 with N34 as the control.** N34 asserts that genuine state under the same directory still resolves — without it, deleting rung 3 outright would have scored perfectly on T32. Ablated both ways: reverting the carve-out fails only T32, disabling rung 3 fails only N34. `check_legacy()` is deliberately untouched, since it reproduces v1.15.0 so the changelog's "before" numbers stay re-derivable; its arm is written `elif`, which is what distinguishes the three call sites and is why a first attempt that matched all three was caught by its own assertion rather than by review.

### The lint could not run outside a git work tree, and said the wrong thing about why (#125)

Rule 1 exempts an absent maintainer-local path only when `git check-ignore` agrees it is ignored. **Outside a work tree — a tarball export, a vendored copy, `.git` removed — that command fails for a reason with nothing to do with the path**, no exemption is granted, and the maintainer-local references become FAILs. The `2>/dev/null` that keeps `fatal: not a git repository` out of the output is what made it silent: four "missing file" FAILs indistinguishable from four genuinely missing files.

The rule now reports itself **SKIPPED** rather than guessing — the disposition rule 12 already takes for an absent name list, and rule 2 for an absent `memory/`. ⚠️ **A skip is a loosening and the trade is stated**: a tarball consumer gets less checking and no failure. The alternative, a static allowlist of maintainer-local paths, stops asking git but drifts silently the first time a path is added.

**Rule 10 had the same disease and a different symptom.** `git ls-files` enumerates nothing outside a work tree, so it reported *"checker could not run (exit 2)"* and took the whole suite red. It failed loudly, which is why it was never the filed bug — but a tarball consumer still could not run the suite. It now falls back to `find`. The populations differ (`find` includes untracked files) and that is the safe direction: an untracked ablation runner is still an ablation runner.

⚠️ **A first draft printed the skip line without incrementing the counter**, so the run summary said *"1 rule(s) SKIPPED"* while two rules had skipped — the exact under-report that counter exists to prevent, introduced by the change that added a skip. **The line and the count are two separate claims.** Seeded as N4 in `tests/fixtures/clone-lint/`, which asserts both.

⭐ **Adding N4 made an existing ablation stronger, and the fixture said so.** A3's mutant is unanchored, so it strips *every* skip counter; it began killing N4 as well as N1. Widening its expectation was the honest response — both cases assert the same guarantee, that a skip is announced **and** counted. Anchoring the mutant to one rule would have looked tidier and tested less.

### CI mechanics: an unpinned action, a double run, and a silent job (#124)

Three items left undone deliberately when #115 landed, none of which blocked the gate.

1. **`actions/checkout@v4` is a moving tag.** Now pinned by digest `11d5960…` with the resolving command in a comment beside it, and the `# v4.4.0` annotation checked against `repos/actions/checkout/git/ref/tags/v4.4.0` rather than assumed.
2. **`push:` + `pull_request:` double-ran a same-repo PR branch**, and the two concurrency groups differ so neither cancelled the other. Both jobs now skip `pull_request` when the head repo *is* this repo, because `push` has already covered that commit; **a fork's PR still runs**, and it is the only case `push` cannot see. Unfiltered `push` stays deliberate — this repo merges locally, so filtering to `master` would leave branch work ungated. ⚠️ A tag push still triggers its own run, left alone knowingly: the release protocol tags a commit CI has already tested, so it is redundant rather than wrong.
3. **The fixtures job wrote no step summary**, so the one thing a reader needs surfaced — that `review-bench` is a *declared non-gate* rather than a suite that passed — lived only in the raw log. It now says so, and, like the lint job, gates on the runner's own terminal line: `tee` creates the log before the script runs, so the file existing proves nothing.

**And the lint summary's prose was made to survive a third skip.** It asserted *"Both skips above are expected"* — a hardcoded count that #125 had just made falsifiable. It now names the two expected rules and says explicitly that any other skip should be read as a defect.

### Rung 4 gave two kinds of confident wrong provenance (#119, #120)

Both produce the outcome `audit-context` Step 4's own text calls the worst available — *"A confident wrong answer is worse than a miss, and it is what makes a reader stop trusting the step."*

**#119 — a hyphen defeated the whole-token rule.** Bullet 5 requires a sibling's name to match as a whole token; the boundary class was `[A-Za-z0-9]`, so `-`, `_` and `.` read as *separators*. Prose naming one repo therefore marked a different repo sharing a hyphen-delimited component, and a reference resolved against a neighbour the prose never mentioned. `-` and `_` now count as part of the name. **`.` deliberately does not**: counting it would stop a sentence ending "we use alpha." from marking `alpha`, which is the common case. The knowing cost is a miss — "alpha-based" no longer marks `alpha` — and a miss is the safe direction.

**#120 — the unmarked arm never reported cross-sibling ambiguity.** It stopped at the first named sibling with a hit and stated it as fact, while the **marked** arm reported the ambiguity on identical input. The asymmetry ran backwards: *marking* a reference made the tool more careful about it, and leaving it alone — overwhelmingly the commoner form — got a guess resolved by sort order. Line 99 of the step already required ambiguity reporting of both arms. Both now do it.

⭐ **The fixture's own X10 comment had recorded both bugs, from the other side, without either being filed as such**: *"a token that appears in 13 lines of this fixture's prose, since a hyphen is a token boundary and every mention of `sibling-repo` contains it. It sorted first and the rung-4 loop breaks on the first hit."* A neighbour leaked into the search, a probe document flipped from a reported break to a clean resolution, and **nothing failed**. X10 was written to assert the neighbour *count* — treating the symptom — while both causes stayed live for months in a sentence describing them exactly.

**Seeded and ablated, in an isolated estate** so the added siblings cannot change the main run's neighbour count and trip X10. T30 (#119), T31 (#120), and **N33 as the control** — a sibling named whole-word in bare prose must still resolve, without which "never mark anything" would score 2 of 2. Reverting each fix fails exactly its own case and leaves N33 green.

⚠️ **Lint rule 12 caught a private project name being committed, in this change.** The reproductions were lifted verbatim from the issue bodies, which name real repositories in a private estate; this repo is public. Renamed to synthetic (`alpharepo` / `beta-alpharepo`) before the commit. **That is rule 12 doing precisely the job it was built for, one release after it was built**, and it fired on the author of the change rather than on some future contributor.

### A fixture needle that matches two findings tests neither (#116)

`tests/fixtures/reference-integrity/` declared T12 as `"...|src/models/temporal.py"` — the needle was a **path, not a reason**, so any other seeded case referencing that file satisfied T12 without T12's own subject being reported at all. Measured on the withdrawn #76 branch: with a second document naming that path, disabling the arm T12 exists to test still produced `PASS T12`. **The fifth instance of this collision in one fixture.**

T12 and T13 now assert their reason strings, which differ from each other (`STALE PLACEHOLDER MARKER` vs `PLACEHOLDER SHAPE THAT RESOLVES`) and from T19/T21's rung 4. **Proved live by ablation**, not by the suite turning green: disabling the rung-1 mislabel arm now fails both.

**The recurrence is fixed, not just the instance.** The runner now asserts that no two T-cases share a needle, and that each needle matches **exactly one** reported line — because a needle satisfied by a second finding cannot distinguish its own subject, which is the shape all five instances had. Both arms were ablated: duplicating a needle fires the first, reverting T9 to its old path needle fires the second.

⚠️ **The guard refuted its own author on first run, and the comment it refuted was already written.** A draft of that comment claimed *"every needle matching exactly once"*. Only exact duplicates had been measured (0 of 23); match counts had not. The guard found **three** more instances immediately — T4, T9 and T14, taking the running total from five to eight. T9 had a clean fix. T4 and T14 do not: their extra matches are the *same reason* reported from a different seeded document, and a doc-qualified needle would key on the report's column padding, which moves with path length — the hazard T29 already failed on. **They are DECLARED weak in the runner rather than silently tolerated**, per rule 11's principle that an exemption is declared, not guessed. A declared row buys nothing for its own discrimination; it is a marker so the next person does not rediscover it as instance nine.

### The method's most-measured invention finally ships to adopters (#130)

`ablat` appeared in **18 files under `tests/`, 1 template, 1 `CLAUDE.md`, and 0 files under `docs/`.** The part of this framework with the most measured catches — seeded-defect fixtures, and ablations that prove a check can still die — reached adopters not at all, while the layered-memory story that leads every adopter-facing surface remains an open hypothesis (H-017).

**New: [`docs/seeded-defects-and-ablations.md`](docs/seeded-defects-and-ablations.md).** Tool-agnostic, no harness required. It teaches the two instruments, opens with four checks *from this repo* that were green while broken (a rule matching 0 of 4 references for its whole life; a template-vs-install comparison passing for eight releases over a shell syntax error carried identically by both copies; a test family never run against the system it claimed to test; a guard no input could make fire), and gives a four-step minimum version whose fourth step — break the check on purpose and confirm the fixture goes red — is the one people skip.

⚠️ **It ships the limits with the method, because a fixture is the easiest thing in this framework to mistake for a certificate.** Recall against seeds is a lower bound, never proof: three drafts of one check here each passed their own fixture and were each refuted by a real corpus (28 false hits, then 15, then 1). External corroboration, added because the internal version could be dismissed as local: Just et al. (FSE 2014) found only ~**73%** of 357 real faults coupled to standard mutation operators; a 2026 evaluation measured LLM reviewers at **F1 0.847 on synthetic mutants against 0.066 on real PRs**; and the software-inspection literature on defect seeding reached the same warning decades earlier — estimates are biased unless seeded and natural defects are equally detectable. The sharpest warning is the one this repo earned twice: **a fixture written by the author of the change it justifies, for a loosening, contains zero true positives and cannot measure sensitivity at all.**

⭐ **Linked, not just written.** `docs/verification-rationale.md` and `docs/verifying-what-we-write.md` were reachable from **nothing** — not `README.md`, not `docs/GUIDE.md`. Adding a third orphan would have reproduced the exact failure this issue names, so the new page is linked from README.md's Further Reading and from `docs/GUIDE.md` § Verification Hooks, and `verifying-what-we-write.md` was linked at the same time.

**And the rule catalog was missing a quarter of its rules.** `CLAUDE.md` sends readers to `tests/lint/README.md` as "the rule catalog"; it documented rules **1–9** while twelve exist. Rules 10 (an ablation that cannot kill anything), 11 (a fenced bash block an adopter copies must parse) and 12 (no private project name in a tracked file) are now in the table, with the stderr-coverage contract that rules 10 and 12 depend on stated explicitly: a checker that could not run emits exactly the same empty stdout as a clean one. Found while verifying a claim for the new page — the claim was right and the catalog was not.

### The shadowing rule is Claude Code's mechanism, stated as a universal one (#129)

`docs/GUIDE.md` § "Where a skill lives" opened with a bolded universal — *"A user-global skill shadows a project-local one of the same name"* — and narrowed it to Claude Code only in the following clause. The whole section, in a **tool-agnostic** guide, then reasons from exclusivity: the scope table's justification for `review-changes` is that a global install *"would silently disable both"*.

**Two of the six tools this framework serves do not shadow at all, and their failure is arguably worse.** Verified 2026-09-05 in each vendor's own docs:

- **Cursor** *merges* its rule layers (Team → Project → User), and its CLI reads AGENTS.md and CLAUDE.md both.
- **GitHub Copilot** *combines* personal, repository and organization instructions. Its docs state that **all** relevant sets are provided, personal ranking highest, and — the sentence that matters — that **"Copilot's choice between conflicting instructions is non-deterministic."**

So on a merging tool the risk is not one dead file but two live instruction sets resolving unpredictably, and it presents as contradictory behaviour on unchanged input rather than as silence. The guide now carries a per-tool table of failure, detection and remedy, and says plainly that the scope rules below it assume shadowing. **The scope decisions are unchanged** — a skill naming files in one tree is wrong to install everywhere either way — only the reason differs.

`CLAUDE.md`'s Hard Constraint is hedged the same way. It is an **absolute in a description**, which this repo's own constraint forbids unmeasured, and it had been one since 2026-08-06.

⚠️ **Writing the hedge tripped lint rule 1** — *"CLAUDE.md references `AGENTS.md` but it does not exist"* — because a **quoted filename another tool reads** is indistinguishable from a **referenced local path**. That is #76's thesis appearing in a second instrument (rule 1, not refcheck rung 4). The remedy was already convention and cost nothing: no backticks for an adopter's filename. Recorded on #76 as an argument *against* adding a marker, since a formatting habit already solves it.

### The naming map named the wrong file for four of its six tools (#128)

`templates/README.md`, `README.md` and `docs/GUIDE.md` all placed **`AGENTS.md` in the "Codex (OpenAI)" column** — one vendor among six — and gave Cursor, Windsurf, Copilot and Aider their own vendor-specific paths. That was true when written. It is not true now, and a tool-agnostic framework was steering adopters toward vendor lock-in that the ecosystem had already removed.

`AGENTS.md` is stewarded by the **Agentic AI Foundation under the Linux Foundation** and is read natively by Codex, Cursor, Windsurf, GitHub Copilot's coding agent, VS Code, Zed and others.

⚠️ **Every entry was checked against the vendor's own documentation, not against the standard's adopter list — and that mattered, because the list over-claims.** agents.md names 23 adopters including **Aider**; Aider's own docs describe `CONVENTIONS.md`, loaded with `--read` or a `read:` key in `.aider.conf.yml`, and **do not mention `AGENTS.md` at all**. Taking the list at face value would have shipped a false claim about a tool's behaviour into a normative table — the same shape as the three peer-supplied mechanisms shipped unverified on 2026-08-27. Verified: Cursor (cursor.com/docs/rules — also reads `CLAUDE.md` in its CLI), Copilot (github.blog changelog, 2025-08-28), Windsurf (docs — and `.windsurf/rules/` is now documented as **legacy**, so that column was stale twice over).

⭐ **The asymmetry that shaped the fix: Claude Code is not an adopter.** The framework's own home tool is the one that does not read the emerging standard, which rules out a rename as firmly as it ruled out the status quo. The map now carries a portable default and two exceptions.

⚠️ **New warning on the surface**: some tools read `AGENTS.md` *and* `CLAUDE.md` (Cursor's CLI does), so keeping both loads two instruction sets that drift apart silently. The map now says to name the canonical one.

**Paid for by removing redundancy, and the budget ratcheted DOWN.** Seven rows of the naming table repeated an identical path across all six columns — `hypothesis-log.md`, `RUNBOOK.md`, `review-agent.md`, `adr.md`, `work-item.md`, `coordination.md`, `checklists/`. They are now one line. Budget **246,474 → 246,110**.

⚠️ **One defect introduced and caught while making this change**: the first placement of the explanatory note landed *inside* the table, orphaning three rows from their header so they would have rendered as plain text. Found by applying Step 5's own "name what the fix could have broken" — the same class as the table split recorded above, in the release that added the rule against it.

### `review-changes` gains a fixing discipline, because fixing is where the cost is (Step 5)

The engineer's constraint, stated twice: *"All the reviewing is getting waaay too expensive… otherwise the framework does not earn its keep"*, and then the sharper half — *"the reviews are carrying more of the quality than my first drafts are, so we need to balance quality and cost."*

The obvious reading is that review should be cut. **The ledger says otherwise, and it had held the answer unread for nine days.** `memory/review-ledger.tsv` carries a `missed` column and an `introduced` column, added specifically to separate review recall from fix quality, and never once totalled. Totalled over real-work rounds only — **4 rounds**, 28 classified findings (the correction below explains why this said *5*):

| what the finding turned out to be | share of classified |
|---|---|
| **a defect the previous round's own fixes created** | **50%** (14 of 28) |
| a defect earlier review had missed | 21% (6) |
| first sighting | 29% (8) |

⚠️ **Population, stated because the first draft of this entry got it wrong twice.** **4** real-work rounds, not 5 — the awk that produced the figure skipped a leading comment with `NR>1` and counted the file's own **header row** as a specimen; the sums were unaffected, so every number was right while the sample size was silently inflated. And this is half of the **classified** findings: 15 further findings sit in rows whose origin columns are `?`, which the ledger header says means *not guessed*. Against all 43 counted findings the share is **33%**. Both are stated; the honest one turns on a question the ledger cannot answer, and the largest excluded row is round 5 of 7, where introduced defects are most likely — so the exclusion is **not** conservative.

One round produced 5 of the next round's 8 findings; the rounds on that release reached **seven**. **So rounds appear to multiply because each round's fixes need another round to check them, and a round cap may save nothing on its own — it can ship the introduced defects instead.** The cost is in fixing, and this framework's adopter-facing surface had *no guidance on fixing at all*: `review-changes` ended at "report", and every one of the twelve lint rules and thirteen fixtures points at the authoring side.

**New Step 5** states four fixing rules — a fix is a change and takes its file's tier; re-read the steps that consume what you changed; fix one finding at a time within a file; name what the fix could have broken before starting another round — and four budgeting rules, of which one is a warning against the saving this repo nearly adopted.

⚠️ **Two recommendations were drafted and killed before shipping, and both are recorded because the second is the instructive one.**
1. *"The bench will price the review."* It will not. `tests/fixtures/review-bench/` was already run (6 runs, 2026-08-27) and H-016's own Caveat 2 says it **cannot measure cost** — both configs cost ~42k on a three-file corpus. The prescribed run would have bought a known-invalid number. Three memory sites and #126 asserted it had "never been run for its purpose"; the ledger refutes that in six rows.
2. *"Collapse the lenses into one reviewer to save tokens."* **Refuted by the engineer**: *"different context seem to give truly different views, and may improve the results."* A reviewer holding the author's context holds the author's blind spots — collapsing lenses is the self-certification failure this skill exists to prevent, with a cost justification attached. Measured here the same day: on one diff the shell lens and the adversarial lens returned **disjoint** findings. Step 5 now warns against the saving explicitly.

**External corroboration, this repo's first ecosystem scan** (recorded with URLs in `memory/`): published work measures LLM reviewers at **F1 0.847 on synthetic mutants against 0.066 on real PRs** — a 92% degradation that is `review-bench`'s own threat #1, measured by strangers; Just et al. (FSE 2014) found only ~73% of real faults couple to standard mutation operators; and Basili's perspective-based-reading studies found **little overlap between what different perspectives catch**, which is the human-inspection form of the disjoint-lenses result. Anthropic publishes a ~15× token multiplier for multi-agent work and cache reads at **0.1×** input. None of it is measured on this repo, and all of it is cited as reported.

**Paid for, not waived — and the accounting was itself wrong once.** ~1.9KB of existing archaeology moved to `docs/rationale/review-changes.md` (the prettier mechanism and version history, git baseline-resolution provenance, the 39% table-check measurement, the CRLF remediation detail). Net on the adopter surface: `templates/review-changes.md` **+1,652 bytes**. Rule 8's budget was raised **twice** — the second raise corrects the first, whose recorded reason claimed Step 5 had been "cut to ~1,900 bytes" when it measured 2,485. ⚠️ **And review caught the shape of the payment**: `docs/rationale/` is not in rule 8's glob, so moving prose there discharges the budget without reducing what an adopter reads — that file grew **1,150 → 7,059**. Filed as **#131** rather than fixed here.

⚠️ **Scope, stated because the rule it produces is normative**: one repo, one maintainer, **4 rounds**, 28 classified findings, and the `introduced` column was classified **by the person who wrote the fixes**. That is an admission against interest, so more likely under-counted than inflated — but it is self-classified, unreplicated, and Step 5 says so where an adopter will read it.

⚠️ **This section was reviewed by one cold adversarial lens and came back with two BLOCKERs and five WARNINGs** — the header-row miscount, the dropped 35% behind the word "all", two contradictions with rules already in the same file, four unhedged descriptive absolutes, and the budget-transfer above. Every one was in text that had already passed twelve lint rules, three fixtures and the author's own read. **The base rate holds: a green suite plus an author's read has still never been sufficient here**, and the section documenting that fact was no exception to it.

Filed from this work rather than folded into it: **#128** (`AGENTS.md` became a Linux Foundation standard while this repo mapped around it), **#129** (the shadowing constraint's mechanism is Claude Code-specific — Cursor and Copilot merge), **#130** (seeded fixtures with ablations are this repo's least-published invention: `ablat` appeared in **0** files under `docs/` before this release).

### The suite finally gates something — CI, and the two rules that could not run in it

Twelve lint rules and twelve gating fixture suites had existed for months and gated **nothing** — counts checked, because the issue that filed this said eleven and thirteen, and both were wrong in a paragraph arguing that unrun checks rot: `CLAUDE.md` said to run them, running them was something someone had to remember, and *which* of them to run was the author's choice — the anti-self-certification shape one level up. #105/#112 is what that produces: a shell syntax error in a block adopters copy, shipped through eight releases, in a repo with a green suite. `.github/workflows/checks.yml` now runs `tests/lint/run.sh` and the new `tests/run-fixtures.sh` on every push and pull request. Closes #115.

⚠️ **The lint could not run in CI at all, and nothing said so because nobody had ever run it there.** On a fresh clone — which is exactly what a CI checkout is — the first two rules behaved like this:

| Rule | On a fresh clone, before this |
|---|---|
| 1 — `CLAUDE.md` paths resolve | **Four FAILs, every one false.** `CLAUDE.md` correctly references `memory/MEMORY.md`, `memory/gotcha-log.md` and two topic files, all gitignored maintainer-local state |
| 2 — `memory/MEMORY.md` index integrity | **Nothing.** `grep` wrote *No such file or directory* to stderr, the loop read an empty stream, zero failures were recorded, and the run printed *All lint checks passed* |

Rule 2's silence is the trap rules 6 and 12 are both built around — an absent population and a clean one producing byte-identical output — sitting two lines above them, in the rule that runs first. Rule 2 now reports a **SKIP** and counts it; rule 1 exempts a `memory/` path only when **the whole directory is absent** — the fresh-clone shape — and **prints how many it exempted**. CI's own run on the final commit (`f106d23`): `27 file and 17 directory reference(s) checked; 4 + 1 exempt` and `2 rule(s) SKIPPED — a skipped rule is not a passed rule`, with the skips surfaced to the run summary rather than folded into the pass.

⚠️ **Then the coverage line found a second one, in the arm nobody was looking at.** `memory/MEMORY.md` writes every pointer as `` `memory/project_x.md` ``; rule 2's pattern anchored a backtick directly before `project_`, so it extracted **0 of 4** — that arm had matched nothing since it was written. It was green from both sides: the orphan loop greps the basename and passed independently, so no failure ever appeared and no output ever suggested one. Printing the count is what exposed it, one commit after the count was added for a different reason. Both rules now **fail on their own zero coverage** — an absent or reference-less `CLAUDE.md`, or an index with topic files on disk and no extractable pointer — where before each printed a zero and exited 0. Rule 2's gate is scoped to *topic files exist but none was extracted*, deliberately: an index that legitimately has none is not a defect, and inventing one to avoid a silence is not a trade this rule makes.

**That exemption is a loosening, so it ships with seeded true positives.** `tests/fixtures/clone-lint/` **extracts** rules 1–2 from `tests/lint/run.sh` rather than copying them, and drives them over fifteen seeded repos and eleven ablations with exact kill sets. Three cases exist only to catch an exemption that is too generous: a missing file under `.claude/skills/` (tracked by negation, never exempt), an absent `memory/` that is *not* gitignored, and a gitignored path outside the allowlist. Ablation A1 kills **two** of them rather than the one predicted — `.claude/skills/` is saved only by `check-ignore` reading `.gitignore`'s negation, which is invisible in the rule's own text, and the fixture's exact-kill-set assertion is what said so.

**The workflow was verified by making it fail**, per the seeded-true-positive rule applied to CI itself: a scratch branch carrying one seeded defect per job (a dangling `CLAUDE.md` reference; rule 1's exemption with its `check-ignore` test removed) turned **both jobs red** — `structural lint` on `FAIL CLAUDE.md references docs/seeded-does-not-exist.md`, `sensitivity fixtures` on `clone-lint … SENSITIVITY REGRESSION`, with T2 and T3 failing exactly as A1 predicts. Branch deleted; the run stands as the evidence. A green tick that has never been shown to go red is not a gate.

⚠️ **The first form of that exemption was refuted, and it had given away the thing the rule is for.** Testing per-*file* absence looked right and was not: `/memory/` is gitignored wholesale, so **every** absent `memory/` reference was exempt on a fully populated checkout as well — including the stale pointer `/curate` leaves behind when it renames or archives a topic file, which is this rule's load-bearing class and is still advertised as such in `CLAUDE.md`. Measured on the live repo: appending `` `memory/project_TYPO_does_not_exist.md` `` to `CLAUDE.md` scanned green with `memory/` fully present. The exemption now requires the whole directory to be absent; `.claude/` cannot use that test (the directory exists in every clone, because `.claude/skills/` is tracked), so it stays per-file and **the residual gap is declared in the rule rather than hidden**.

⚠️ **And the fixture written to justify the loosening was asserting the hole was correct.** Five of its seeded repos carried a dangling `memory/` reference on a populated checkout; none asserted on it, and `N2` asserted the result was *clean*. Applying the correct fix turned the fixture red — a sensitivity fixture rejecting the tightening it exists to protect. That is the seeded-true-positives rule failing in the exact way it warns about: the cases were the ones the author thought of, drawn from the same mental model as the change. `T12` is now that case, `A10` is the mutant that restores the old form, and `A2`'s kill set turned out to contain `N2` as well as `T7` — the two arms of the exemption are not independent, which is visible only from an exact kill set.

**The review round found four more, and the fixture found one in itself.** A shell-correctness pass over the diff reported that rule 1 could still pass having checked nothing; that the directory arm exempted `memory/` on every CI run with nothing counted or printed; that the CI step summary printed *"no rules skipped — all twelve ran"* over a `lint.log` that `tee` creates **before** the script runs, so a run that died on line 1 rendered as full coverage; and that `tests/run-fixtures.sh` reported `ok` for a suite that exited 0 having printed nothing. All four are fixed and each is now asserted. Separately, ablation **A5**'s first form matched a *comment* quoting the coverage line and deleted the counter initialisation beneath it, killing all fourteen cases — **the exact-kill-set assertion is what said so**, which is the whole argument for asserting kill sets exactly rather than "this mutant fails something".

**No path filters, deliberately** — a stated deviation from the issue's own plan. Scoping each suite to the paths it covers saves about two minutes of a **2m12s** local run (37s on GitHub's runners, where the whole set is cheaper than the argument for trimming it) and buys back exactly the selection mechanism the workflow exists to remove. `tests/run-fixtures.sh` **enumerates** `tests/fixtures/` instead of listing it, so a suite added tomorrow runs tonight, and it refuses four silences: an empty population exits 2, a **gutted** one fails (deleting 9 of 13 suites otherwise printed *"4 of 5 … 0 failed. All fixture suites passed"* — the pre-#115 rule-2 silence rebuilt inside the file written to close it), a fixture dir with no runner FAILS unless declared a non-gate, a suite that exits 0 having printed nothing FAILS, and one red suite never stops the others. `review-bench` is that declared non-gate — it scores a review configuration and has no pass/fail by design; wiring it in would turn a measurement into a threshold nobody chose.

⚠️ **What CI does not check, recorded in the workflow's own header so it cannot be read off a green tick**: the cross-step contracts between skill steps (#113, still without an instrument), and anything requiring judgement — `/review-changes` is still the diff-driven step. **Two rules SKIP in CI and cannot do otherwise**, so the local run remains the stronger one.

### External corroboration for the mechanism, and one result that contradicts our own routing

`docs/verification-rationale.md` gains a second external citation, held to the same discipline as the first: cite it for what it measured, not for what we do.

*WikiSkill* ([arXiv:2608.27454](https://arxiv.org/abs/2608.27454), Google Research and Virginia Tech, 2026-08-28) independently arrives at this method's shape — immutable traces, a persistent knowledge layer that compounds and is never reset, and evolving versioned procedures — and **ablates the middle layer**. Removing it drops average benchmark performance from **63.7% to 48.7%** across five benchmarks. That is the first external evidence that an accumulation layer improves work done later, which is the assumption this entire framework rests on and has never been able to measure.

**Scope, stated in the doc itself**: their population is LLM agents executing benchmark tasks, their outcome is a validation score, and their loop is machine-gated with automatic rollback. **H-017 — whether a human-maintained repo's memory is reached for by later sessions, in repos this author does not maintain — is untouched by it.** Citing this result for adoption substitutes a different population and a different outcome for the one in question.

⚠️ **And one of their findings contradicts a routing decision this framework has never questioned.** Giving the *executing* agent access to the accumulated knowledge, rather than only to the skill, **degraded** final skill quality (63.7% → 60.9%); their default configuration therefore withholds it. This framework routes working sessions into `memory/gotcha-log.md` by design. Registered as **H-019** with a gate rather than acted on — their agent is scoring a benchmark where a worse trajectory is free, ours is doing work where being right now outranks improving the procedure, and the instrument that would settle it does not exist yet. **Nothing in the routing changes.** Acting on one external ablation from another population, against a decision that has worked here, is what #16 was closed for.

Also filed: **#123** — this repo records what shipped, what broke and what is provisionally believed, but nothing queryable about what was **proposed and refused**; their harness-appended `skill-impact.md` exists so that rejected interventions are not proposed again, which is exactly the failure #16 was closed for.

### The adopter-facing surface, squeezed 20% — and the ratchet that let it grow

`templates/` went **113,639 bytes at v1.10.0 to 311,924 at v1.36.1** — 2.75×, almost perfectly linear at ~40KB per five releases. Three changes, in order of leverage.

**1. Lint rule 8 was a log wearing a budget's clothes.** Measured over its whole life, the recorded size of `templates/curate.md` moved **up 21 times and down 0 times**. Every growth was legal: the rule said *"shrink something, or record why in `CHANGELOG.md` and run `--update`"*, and recording why is free, so the second branch was taken every single time — by every author, including the one who wrote the rule, twice in the session that measured this. The unit is now the **total**: growth in one file is free if another shrinks to pay for it, exceeding the budget fails, **`--update` cannot raise it**, and raising takes `--raise-budget "<reason>"` recorded in the baseline. Falling below locks in, so the ceiling only ever descends. ⚠️ The old scan also globbed `templates/*.md` at depth one, so `templates/physics-tests/` — 19% of the surface — **was never measured by the rule whose entire job is measuring that surface.**

**2. `templates/physics-tests/` is archived (−59,935 bytes).** Its own README said it *"has never been run against a live simulator — not by this repo, not by any downstream consumer"*; #25 tracked exactly that and was closed without the validation arriving. #16 is the precedent. It moves to `docs/archive/` with a note saying what un-archives it: one report of it being run against real simulation code.

**3. Rationale moved out of skill bodies — and the size of that win was overestimated, including by this entry's first draft.** `docs/rationale/<skill>.md` now holds superseded drafts and the measurements that refuted them; nothing is duplicated, and a claim appearing in both means one is wrong. Measured first: the rationale is **not** in `CHANGELOG.md` either (2/15, 2/25, 0/8 verbatim echoes), so this is a move, not a de-duplication.

⚠️ **The "48% archaeology" figure that motivated this was an artifact of the instrument.** It counted any *line* containing `measured`, `refuted`, `#NN` or a version as archaeology — but those lines are overwhelmingly decisions with a measurement embedded in the same sentence. Hand-distilling the eight largest passages in `audit-context.md` yielded **1,722 bytes, net**, not the ~60%-per-passage the regex implied. **And the automated first pass moved two decisions out of the body** — the arm-dependent stale-marker remedy and the four stamp formats an adopter must handle — which is a worse failure than the bloat it was fixing; both are restored. The extractable fraction is the *narration* of superseded drafts, ~5% of the five skills, and it is now out. The rest is not fat.

**Net: `templates/` 311,924 → 244,822 bytes, −67,102 (−21%), back below the v1.25.0 level.** `curate.md` itself grew this session (61,365 → 67,089, the extractor work above) and that is now a normal event rather than a breach, because the archive paid for it — which is the trade the old rule pretended to ask for and never once enforced.

### Private project names removed from every tracked file, and lint rule 12 to keep them out

**This repo is public and its author works in an estate of private repos.** Six private or local-only project names were in tracked files — in **shipped `templates/`** (`templates/curate.md` used a real private repo as its cross-repo example, and every adopter copies that file), in released `CHANGELOG.md` entries as reporter attributions, in four test fixtures, in `scripts/install-global-skills.sh`, and in an archived positioning doc. **42 occurrences across 10 files.**

⚠️ **`memory/gotcha-log.md` had already recorded this lesson and named the missing piece** — *"Neutral placeholders. Needs a lint rule at the tracked-file boundary, private names from `gh repo list --json name,visibility`"* — one release before it happened again. The entry was right, the rule was never built, and the leak recurred in the release that cites the entry.

**One scheme, applied everywhere**: a private name used as a path component becomes `AdopterRepo`; an attribution becomes *"an adopter"*; a label that must stay distinguishable in a table becomes *adopter A* / *adopter B*; a hyphenated-token example becomes `data-atlas`, which keeps the technical point intact. Every measurement, count and quoted finding is unchanged — only the identities are gone.

⚠️ **Scope, stated plainly: this cleans the current tree only.** The names were pushed in earlier releases, so they remain in this repo's git history, in existing clones and forks, and in every tag from v1.18.0 to v1.36.1. Removing them from history would rewrite every commit SHA and move all release tags, which breaks the 28+ adopters who pin one — **so it was deliberately not done.** Anyone auditing exposure should read that as: current tree clean, history unchanged.

**Lint rule 12** (`tests/lint/private-names.sh`) checks every tracked file against a list of private project names. Two design constraints shaped it, and both are load-bearing:

- ⚠️ **The name list cannot be tracked**, because a tracked denylist of private names publishes exactly what it protects. It lives at `~/.config/agent-ready/private-names` (or `$AGENT_READY_PRIVATE_NAMES`), generated from `gh repo list --visibility` plus any local-only directory that has no GitHub repo at all — **two of the six leaked names were local-only and invisible to `gh`.** An absent list means the rule checked *nothing*, so it reports `SKIPPED`, exits 2, and `run.sh` prints *"N rule(s) SKIPPED — a skipped rule is not a passed rule"* rather than folding it into a green run.
- **Short and generic names are declared UNCHECKED, not matched.** A private repo called `infra`, `docs` or `research` would match this repo's own prose everywhere; a sweep over 356 estate directory names found the large majority to be ordinary English words. Names under 6 characters, or on an explicit generic list, are reported to stderr so the gap is visible. That trades recall for a usable signal — the same trade `curate`'s dead-reference extractor had to make (#51) — and the four names currently unchecked were verified absent by hand.

⚠️ **The rule reported its own fixture, one commit after it should have.** The first draft's population was `git ls-files` — tracked files only — so a name in a **brand-new** file was invisible until it was committed. It passed clean over the very fixture that contains such a name, then flagged it the moment that fixture was tracked. The population is now tracked **plus untracked-not-ignored**, which is what a pre-commit gate needs; gitignored files stay out, because `memory/` here is maintainer-local and legitimately full of these names. Two ablations pin both halves. Two of the rule's own files also named a private repo in their explanatory comments, which the rule then caught — the check working on its author, at last.

**Measured, not asserted**: `tests/fixtures/private-names/` seeds 4 positives (a name in a shipped template, in an attribution, lowercased inside an agent id — the form that actually reached a released entry — and in an untracked new file), 5 negatives (a deliberately-linked public sibling, `infrastructure` against a repo called `infra`, an untracked file, and one case for each gate), 3 rows asserting the **skip** dispositions are visible, and **8 ablations**. The fixture found a hole in the rule on its first run: the length gate ran before the generic gate, so the generic branch was **unreachable** and two ablations were inert against it. Both gates now have their own seed and their own lethal mutant.

### Self-test layer — two guards that could not see their own subject

*No adopter-facing change; `templates/` and `.claude/skills/` are untouched by this part.*

**Lint rule 10 could not see an ablation runner whose name merely ends in `ablate`.** Its gate was `[^A-Za-z_]ablate[ \t]`, so a wrapper called `mablate` put `m` in the negated class and no such call was ever scanned — both of the rule's own shapes, a whitespace-only mutation and an empty kill set, went unreported. The gate is now `[A-Za-z_]*ablate[ \t]`. **Measured, not asserted**: `tests/fixtures/vacuous-guard/` gains two positives and two negatives under the wrapper name, and the two positives FAIL against the old gate and pass against the new one, while all five negatives stay silent under both. Found while writing such a wrapper on the #76 branch.

⚠️ **Rule 10's arm (a) only inspects rows whose mutation operands are SINGLE-quoted** — it finds them with `split(line, tok, /'/)` and requires `n >= 5`. Of the 12 `ablate` calls in `tests/fixtures/reference-integrity/run.sh` today, **none** meets that condition, so arm (a) is currently inert there and only arm (b), the empty-kill-set check, is live. That is pre-existing and is recorded here rather than fixed, because changing the parser is a separate change with its own false-positive risk.

**`ablate` now sorts its kill set under `LC_ALL=C`.** A bare `sort` collates by locale, so two case names differing only by a suffix (`X28` vs `X28b`) order differently under `en_US.utf8` than under `C`, and a kill set would silently reorder on someone else's machine. **Defensive, not currently load-bearing** — no kill set in the table today contains a pair that reorders, measured under both locales with identical output. It becomes load-bearing the moment a letter-suffixed case name joins one, which is how it was found.

**#76 is not closed by this and its reopening evidence is refuted** — see the issue. The `<!-- quoted -->` marker form was built, reviewed in five rounds and withdrawn: this repo holds **zero** instances of the class it addresses (`refcheck.py --sibling-root .. . CHANGELOG.md` reports 0 rung-4 resolutions; no `oldpkg` sibling exists, and the one sibling repo that is checked out has no `scripts/x.py`), so the two-instance gate for a new normative convention rests on one adopter estate — the state #76 was originally closed in.

### `curate` Step 0.1 — six false-positive classes in the dead-reference extractor, and four more defects found by reviewing the fix (#104, #106)

Three shapes were filed. **Three more were found only by running the reproduction rather than reading it.** Then two review rounds found **four further code defects in the fix itself**, and refuted one of its measurements outright — that last one is the most useful thing in this section, so it is stated in full below rather than softened.

**Population for every number here**, stated once because two drafts got it wrong: **66 directories holding a `CLAUDE.md`** under one estate root at `find -maxdepth 4`, resolving to **51 distinct git roots**. An earlier draft called that "66 real repos", which overcounts roots by 15. ⚠️ And the runs are not one-per-document: the extractor resolves its arguments against the **git root**, so for the 15 nested directories the run re-read *the root's* project file. Read the aggregates as 66 runs over 51 roots, not as 66 documents. Absolute counts also drift by a row or two between passes, because some of those repos have live data directories and gitignored memory files that change during a session; the deltas are stable and the deltas are the claim.

| Fragment (the shape, with adopter paths neutralised) | v1.36.1 | Now | Filed? |
|---|---|---|---|
| `report-summary-{nl,en}.md` | `DEAD (resolves nowhere)` | `SKIPPED` — a shape | #104 |
| `docs/work-items/[slug].md` | `DEAD (resolves nowhere)` | `SKIPPED` — a shape | #106 |
| `../SiblingDir/notes/topics/live.md` | `DEAD ... absent in the sibling ..` | resolves | #106 |
| `./deploy.sh` | `DEAD ... absent in the sibling <parent>` | resolves | no |
| `/CLAUDE.md` | `DEAD ... absent in the sibling <parent>` | `CANNOT VERIFY: path on another host` | no |
| `C:\devroot\project\templates\registry.md` | `DEAD (resolves nowhere)` | `CANNOT VERIFY: path on another host` | no |

**Aggregate: `DEAD` rows 121 → 90, resolutions +27, directories reporting `0 dead` 26 → 35, `DEAD` set changed in 21 of the 66 runs, and zero new `DEAD` rows anywhere.** The repo that filed #106 goes `3 dead → 0 dead`. The 31 removed rows partition exactly: **8 dot-relative in 7 directories, 10 Windows-shaped in 8, 10 brace/bracket, 3 POSIX-absolute** — no residual. Separately, **19 `~`-prefixed references in 19 directories** now resolve instead of being reported.

**1. Four shape conventions, not two — and checked before quarantined.** The test was `<` and `*`; `{a,b}` is neither a placeholder marker nor a glob star, and `[slug]` is the third convention in this framework's own templates. Both reached the resolver and were reported in the loudest disposition. The arm now resolves the fragment as written before skipping it, because a shape can be a real name: `[slug]` is a literal directory in Next.js and SvelteKit (2 tracked files in one estate repo) and `<slug>.md` is legal on ext4. That pre-check has **zero instances in the estate** and comes from a review's constructed case, not an observed one.

⚠️ **A measurement in the first draft of this section was refuted, and the instrument was the problem — this is the most transferable thing here.** The draft said the brace skip "silences two real dead references", contradicting #104's judgement that the shape is *"rare enough that the skip is the better trade"*, and #121 was filed on that basis. The member check behind it asked `(root/member).is_file()`. **That bare root-relative check is #51's own false positive** — the one the extractor's basename rung exists to remove — so it reported members absent that the extractor resolves one directory down. Re-run through the real ladder: **11 brace fragments, 9 not already skipped by `<` or `*`, and every member of every comma-brace fragment resolves.** Measured cost of the skip: **nil**. Both fragments named as dead are on disk — one directory down from where the fragment named them, which is the resolution the basename rung performs and the bare check skipped — and the third candidate contains a `*`, so v1.36.1 skipped it too and it was never `DEAD`. **#104's judgement stands, on evidence it did not have.** Expansion would still be right on all of them, so #121 stays open as correct-but-unprioritised with the corrected numbers on it, and the fixture's seeded case is now labelled a constructed one. Census, for whoever picks it up: 7 comma-brace fragments and 4 metavariable (`{name}`, `{PROP-NNN}`) across all 11; 6 and 3 among the 9 the change newly touches. The bracket half cost nothing either — 4 bracket fragments, 1 not already caught by `<`, none naming a file that exists.

**2. `./` and `../` are doc-relative, not cross-repo.** `..` is never a top-level directory of the repo, so these reached the qualified-sibling rung, which then tested a path **one level above** the one the fragment named. A live file was reported dead — and the printed reason was the tell: *absent in the sibling `..`*. A sibling literally named `..` is a branch announcing it was never meant to fire. Resolution is lexical (`normpath`), because `..` in a document means the textual parent. Inside the tree the reference is decidable, so it is decided; outside, a directory on disk decides, and nothing on disk falls through to `CANNOT VERIFY` rather than to a false `DEAD`.

⚠️ **The arm resolved against the repo root as well as the document, and two independent lenses caught it.** For a `../` fragment the root base necessarily lands **outside** the repository, so a stray `RUNBOOK.md` beside the repo silenced a dead reference — in exactly the population this method creates (`memory/gotcha-log.md` exists in 35 git roots of one estate, `RUNBOOK.md` in 13). **Nothing here could have caught it**: deleting that base left every case row and every ablation green, so it was untested exposure, and it contradicted the arm's own comment one line above. One base now, with a seeded stray file, an asserted row, and an ablation that reintroduces the defect exactly.

**3. The `path on another host` arm was unreachable for every path it was written for.** It sat **below** the cross-repo rung for three releases. A POSIX absolute path always contains a `/` and its first segment is `''`, never a top-level directory here, so the rung claimed it first; pathlib discards the left side of an absolute join, so `root.parent / '/opt/x.json'` tested `/opt/x.json` and printed `DEAD ... absent in the sibling <parent>, which IS on disk` — a false `DEAD` whose stated reason names a sibling that has nothing to do with it. Windows drive and UNC paths arrived at the same place by the opposite route — no `/` at all, so the rung never saw them and the basename lookup found nothing. The arm now precedes the rung and covers both. It also checks the path before quarantining, because withholding a verdict the run **has** is the sibling rung's own sentence pointing the other way: **19 of the 23 resolutions this arm makes are `~`-prefixed.**

Three defects in that arm came out of review, two of them from the fix itself:

- **A symlinked repo read as another host.** `root` is resolved and `ap` was not, so on a repo reached through a symlink — the default on macOS, where `/var` and `$TMPDIR` are symlinks — an in-repo absolute path missed the in-repo branch entirely. `ap` is now resolved **only when genuinely absolute**: a Windows fragment is not absolute on POSIX, and resolving it would join it to the cwd and land it inside the repo, turning a false reason into a false `DEAD`.
- **`ap == root` could only ever be true of the root itself**, which exists — so that disjunct asserted `resolves nowhere` about a directory that is there. Dropped, and a directory-valued path in either new arm now reports `names a directory, not a file` instead of being called dead.
- **The asymmetry with the doc-relative arm is deliberate and now says so.** That arm applies an on-disk-directory gate and this one does not, because a `../` fragment is unambiguously about the author's own tree while an absolute path is a claim about *a* filesystem that may not be this one. With the gate, `/opt/app/x.json` written on another machine would read `DEAD` wherever `/opt/app` happens to exist locally — a false `DEAD` invented by the environment, which is the one thing this extractor must not do.

**A fourth, outside both arms:** outside a git repository the root falls back to `.`, and `Path('.')` is a parent of `../x.md` — so every missing `../` fragment read as *inside the tree* and was decided `DEAD` in a directory that has no tree. `.resolve()`, with a non-git case and its own ablation, both guarded so that a `$TMPDIR` inside a git working tree skips them instead of accusing the extractor.

**The ablations are the argument, not the green rows — and this round is the evidence for that sentence.** The fixture now carries **40 case rows and 16 ablations**; each ablation deletes one arm or branch and must be **lethal to its own row while a control stands**, with the control in the same arm wherever one can be, since a control from another arm can only die if the mutant crashes. What the two review rounds found in the fixture itself is the part worth keeping:

- **Five of the new rows passed unchanged against v1.36.1.** `want` matched only class and fragment, never the parenthetical reason — and three of those rows were `DEAD` at v1.36.1 with #106's own tell, so the needle was satisfied by the mechanism the change exists to remove. That is the T12 collision in new dress. A `want_why` matcher now pins the reason string on those rows.
- **The `~` resolving branch had no case at all**, and the case added for it had **no positive assertion**: `resolves` passes on absence, so an empty capture — a crash, a typo in the `HOME` override — read exactly like success, which a lens proved by replacing the capture with a command emitting nothing. It now asserts a positive against the same capture first.
- **A guard that printed `SKIP` and then ran the rows anyway**, so one passed vacuously and two ablations went red accusing the extractor. It now actually gates them.
- **A dead matcher** left behind by its own replacement, and an `ablate` call that would have reported PASS for any mutant given an empty pattern, since `grep -qF -- ''` matches everything.
- **And the same class one more time, caught while writing this entry**: review added an `is_dir` branch to both new arms — a directory whose name carries a file extension is not a dead *file* reference — and it shipped with **no case**. Two rows and two ablations now cover it, in the arm where it would otherwise have been reported `absolute path inside this repo` and in the one where it would have been inside-the-tree `DEAD`.

The harness refuses a mutant that does not apply, one that changes nothing, one that kills its control, and one given an empty pattern. **Every one of those refusals was demonstrated by running it**, and the "changed nothing" branch fired three times on no-op mutants written while building it, plus twice more on stale expectations after the code changed under them.

⚠️ **`templates/curate.md` grew 61,365 → 67,432 bytes (+6,067), and the ratchet is updated deliberately rather than shrunk into silence.** Inside the extractor block that is **+1,215 bytes of code and +4,616 of comment**, after two compaction passes; the comments are what stop the next author from re-widening the quarantine, re-ordering the arms, re-adding the second resolution base, or re-taking the measurement with the wrong instrument. Adopters pay it every session. Recorded here because rule 8's own remedy is *shrink something, or record why in `CHANGELOG.md`* — the second path, with the number stated. The alternative considered and rejected was deleting other measured evidence from the same block to buy room.

### `audit-context` Step 4 — a remedy that does not work, and a trap that defeats it (#102)

**What #102 reported is not what was wrong.** The report read a qualified cross-repo path returning `UNRESOLVED` as a matching bug in rung 4. It is not: bullet 2's head-strip works, and a qualified path *with* the repo named in bare prose resolves today and did before this change. The gate correctly declines a reference whose only mention of the repo is inside its own path. The adopter-visible damage was real; two defects underneath it are.

**1. A backticked repo name does not mark a reference, and the step said it would.** `_marked_siblings` strips **every** backticked span before looking for a repo name, while the step said *"strip the backticked **paths**"*. So an author who names the neighbour exactly as instructed, in this framework's own house style — `` `SiblingRepo` `` — gets no marking and no explanation. Measured, along with the window: same line and one line either side mark; two lines away do not. The step now says *every span*, and *bare prose, whole word, within a line either side*. Seeded as **T29**, and the same correction was needed in `refcheck.py`'s own docstring, four lines above the `re.sub` that disproves it.

**2. The stale-marker remedy is arm-dependent, and neither the old wording nor three drafts of the new one got it right.** For the **single-match** arm the remedy is *remove the marker*: that arm's precondition is that the paragraph already names the repo, so the path resolves and the marker is the false part. Measured on both seeded instances. *"Qualify it instead"* — the old wording — does not clear it: with the path qualified and the marker kept, the finding **message** is byte-identical, because the marker is what is adjudicated. For the ambiguous and collision arms the remedy is an open question (#107, #120) and the step now says so rather than prescribing one.

⚠️ **This change was refuted three times and every round's findings were defects the previous round's fixes created.** Recorded because the count is the argument:

- **Round 1** — the justification was a false measurement. Two documents were compared and reported as one: the "after" also had the repo name deleted from its prose. Changing two things and crediting one, in a change about a wrong remedy.
- **Round 2** — the replacement remedy, *"name the repo in the prose around it"*, is a **no-op**: it instructs the author to do the one thing the finding's own precondition guarantees they have already done.
- **Round 3** — the table row was split into single-match and multi-sibling arms. The two rows are **not jointly exhaustive** — one sibling holding two files matches neither, which is #107's own reported shape — and the new row asserted *no remedy is available*, a **false absolute**: two remedies were measured that clear it. The split also broke two row-number references in surrounding prose.

The table is therefore back to its single row, with the remedy deferred to a bullet that can carry a condition. **A taxonomy that three rounds could not state correctly in a table cell does not belong in one.**

**Seeded**: **T28** a qualified path with no bare-prose mention still reports; **T29** the backtick trap; **N32** the qualified form *plus* a bare-prose mention resolves — asserted both as absent from FINDINGS and as present in the enumerated resolutions naming what it resolved to.

⚠️ **T28 and T29 are needled on the PATH, and T21's "needle is the reason" rule cannot apply.** The oracle prints `UNRESOLVED` both when the gate declines a reference and when the target is absent, so no reason string separates them; and a reason-carrying needle keys on the report's column padding, which moves with the path length (T29 failed on exactly that). The discriminator is an existence check on the target files instead — #116's shape in the form where a better needle is not the answer.

⚠️ **No ablation guards the new N32 block and none can**: `ablate()` scores through `xrun`, which reaches only XCASES against the exit-code tree, never a main-fixture row. A draft cited an "A13" that does not exist. Verified by hand instead — disabling the unmarked rung-4 arm turns both halves red.

**Hedged, not fixed**: rung 4's whole-token rule is bounded by alphanumerics, so `-`, `_` and `.` separate and prose naming `data-atlas` marks a sibling `atlas` (`atlases` correctly does not). Measured; filed as #119. Also filed: #118 (the bare `UNRESOLVED` row #102's reporter actually saw carries no remedy at all) and #120 (the unmarked arm resolves against the first named sibling where the marked arm reports ambiguity).

**Counts**: 27 T, 28 N, 18 XCASES rows, 12 ablations — all re-measured by command. `CLAUDE.md` was stale on two of these before this change, and a draft of the fix replaced one with a differently-wrong number. **Size**: `templates/audit-context.md` 45,516 → 47,838 bytes, baseline updated.

### `review-changes` Step 1.5 — a shell syntax error for eight releases (#105, #112, #103)

And new lint rule 11, so neither class recurs.

**Step 1.5's shipped bash block was a shell syntax error for eight releases.** An ASCII apostrophe in a comment — *"the third construct with Step 1.5's property"* — closed the single-quoted awk program, and the backticked regex a few lines below was then read as command substitution:

```
syntax error near unexpected token `rest,'
```

**Ablation**: neutralising that one apostrophe and changing nothing else makes the block parse. An adopter copying the block as shipped got a shell error instead of a structural pre-check.

⚠️ **Why it survived eight releases, which is the part worth keeping.** Running Step 1.5 internally means transcribing the awk into a fresh heredoc, and that always worked — so every in-house use of the step exercised a copy that never had the defect. Only an adopter copying the fenced block hit it, and what they got did not look like a framework bug from where they stood. Rule 6 could not see it either: both copies carried the same apostrophe, so they agreed perfectly. The step's own magnitude gate says *"any change to a shell script or an executable"* is always full depth — a fenced block in a template is neither, and nothing parsed it.

**An unclosed YAML frontmatter silenced every table in the file (#103).** `infm` is set on a leading `---` and cleared on the closing one; with no closing delimiter `infm { next }` swallows the rest of the file and no table is examined — the check then prints exactly what a clean run prints, which is the silence the frontmatter rule was itself added to remove. Measured, same lossy row in three files: unclosed → silent, closed → reported, absent → reported. It now reports the unclosed frontmatter and says plainly that no table was examined, rather than guessing where the frontmatter should have ended. ⚠️ **Superseded by #144, above**: that message named only tables, while the same `next` also lost the fence and emphasis checks.

**Lint rule 11** (`tests/lint/block-parses.sh`) parses every fenced `bash`/`sh` block on an adopter-facing surface. **26 blocks measured; 2 failed** — one defect in two copies. The exemption is **declared, not guessed**: a block that cannot parse by design carries `# lint-skip: not-executable` on its first line, which is why `templates/release.md`'s `git add CHANGELOG.md <each file updated in Step 5>` now does.

⚠️ **A draft of the rule exempted any block containing an angle-bracket placeholder, and that was wrong on three of the four blocks it skipped** — `<slug>` in `curate`'s block sits inside the embedded *Python*, and that block is the highest-traffic executable in the framework. Measured: 8 skipped by the heuristic, 1 genuinely unrunnable. A reviewable marker beats a heuristic that silently exempts the thing most worth checking.

⚠️ **The rule's own first draft reported "26 blocks parsed, 0 failures" while parsing one file's content 26 times.** awk's block counter restarts per file, so the extracted block files collided and overwrote each other; the one block known to fail came back clean. Caught by checking the count against a known-failing block rather than by reading the code. Seeded as **N4** — two files whose *first* blocks differ, one broken and one clean — and ablating the fix turns four negatives red.

**Fixture** at `tests/fixtures/block-parses/`: 4 positives (the #105 apostrophe shape, an unbalanced quote, a marker buried below line 1, a broken block in a reference install), 4 negatives (a correct block, a declared not-executable block, a block whose angle-bracket placeholder sits inside a quoted string or an embedded program, and the collision control), plus coverage-line, exit-status and bad-root assertions. Two ablations with distinct kill sets: restoring the name collision reddens the four negatives, honouring the marker anywhere reddens the buried-marker positive.

**Size**: `templates/review-changes.md` 32,601 → 33,322 bytes; `templates/release.md` 19,772 → 19,926. Baseline updated. Both are the fixes themselves — the #103 guard and the exemption marker.
### Not shipped: the `<!-- quoted -->` marker (#76 stays open)

A third marker form for Step 4 — for a path that is the **subject** of a sentence rather than a reference to a file — was built, reviewed through five rounds, and **withdrawn**. It worked, and on three real repos it changed nothing where no marker was present.

It is not here because its evidence gate is not met. #76 was closed the first time with an explicit condition — *"reopen with a second adopter's instance and it becomes a straightforward convention change"* — and the reopening evidence is refuted: this repo holds **zero** instances of the class. The oracle over our own `CHANGELOG.md` returns 0 rung-4 resolutions, no `oldpkg` sibling exists, and a sibling repo is on disk but has no `scripts/x.py`. Substituting `<!-- placeholder -->` on both candidate paths gives `declared-placeholder` in a 32-sibling estate *and* an empty one — no stale-marker finding either way, so they fail the class's defining property.

**Shipping a normative convention to every downstream consumer on one estate's evidence is the move #16 was closed for.** Two fixes from that work survive above; the rest is on an unmerged branch. What would close #76 is one instance, on any estate, of a quoted path that *resolves at rung 4* — a single measurable observation, not a survey.

## v1.36.1 (2026-08-27)

**PATCH** — three superseded sentences left standing beside the corrections that refuted them. Found by the session's wrap-up review; no behaviour change.

**All three are one class**, and it is the class this session kept producing: a correction shipped while the text it supersedes stays in place, so the surface asserts both.

- **`templates/curate.md`** stated the cross-repo cost **flat** — *"a genuinely dead `oldpkg/foo.py` … also lands here rather than in DEAD"* — while v1.34.0's sibling rung, forty lines below, decides exactly that case whenever a sibling of that name is on disk. Measured both ways: `../oldpkg` absent → `0 dead / 1 unresolvable`; present → `1 dead`. **The cost is real but conditional**, and it is the sentence an adopter reads to judge whether the sensitivity loss is acceptable. Its companion, *"deliberately NOT resolved against the neighbours"*, is now scoped to *by prose* — which is the gate #93 rejected, and not the one the fragment's own first segment provides.
- **`templates/update-drift.md`** said *"there is no install-time transform"* and, thirteen lines later inside the `<details>` fallback, *"a user-global install is not byte-identical to any tracked copy — the installer rewrites the header."* The scope lived only in the collapsed summary, so expanding the fallback landed on the negation. Now scoped in the prose, and the adopter's measured table is labelled for what it is — **produced by comparing against the template, which v1.35.0 established is the wrong file**, so it illustrates the minimise *shape* rather than evidencing a transforming installer.
- **`templates/review-changes.md`** told adopters *"Step 1.5 does not catch it — it checks tables and fences, not emphasis"*, in a release that added the emphasis check. Refuted on the exact shape the sentence describes.

**The fixture assertion for the first one passed only by accident** and now asserts both halves: the temp dir happened to have no `oldpkg` sibling, so the flat claim went green. It now creates the sibling, asserts DEAD, removes it, and asserts CANNOT VERIFY — so neither half can be restated unconditionally without a row going red.

## v1.36.0 (2026-08-27)

**MINOR** — a new rule on an adopter-facing surface, promoted on evidence from two independent estates in one day.

### *"Could this assertion have failed?"* is answered by running, not by reading

⚠️ **This framework runs on ablations — ten fixtures of them — and no adopter-facing template mentioned the word.** The whole discipline was maintainer-only. `curate` sub-step 5's deletion-tell bullet now carries the reasoning, because the reasoning is what makes it a method rather than a ritual.

**The scope limit is the point, and this release is the evidence for it.** A lexer catches shapes that are unambiguous on their face — a mutation identical to its target, an empty expected result; that is lint rule 10, whose own header calls itself a floor. It stops there, because the same construct is a hole in one place and correct in another: a disjunction in a **pass** condition gives the test two ways to succeed and you only ever exercise one, while the same disjunction in a **fail** condition widens detection and is right. **Nothing lexical separates them.**

Measured on one evening, across two estates:

| specimen | reported |
|---|---|
| an authored fixture, **26/26 cases and 6/6 ablations green**, carrying three assertions that could not fail | found independently by two reviewers |
| `assert checked or True` sitting **two lines under a comment stating the rule it defeats** | adopter |
| `assert "&amp;" not in result or "&" in result` — a tautology in a test named for removing entities; passed on decoded output, raw input and the empty string alike | adopter |

**None was found by a linter, a review, or a green suite.** Every one was found by deleting the thing the check names and watching what stayed green.

⚠️ **Two lint rules were considered and both came back short in the same day**, which is why this ships as method rather than as rule 11. Rule 10 was reported **not applicable** by an adopter — it lints template suites and they have none. A proposed rule 11 for the `or` smell was declined here after measuring: seeded the shape in both languages to prove the detector fires, then swept `tests/` and got **3 hits, all the safe direction, 0 dangerous** — three false positives and no true ones, because this repo's fixtures are shell, where the pass/fail disjunction is lexically identical.

*(This corrects a claim made earlier in the same session — that mechanising these shapes was "the only change left that makes things both faster and cheaper". The lexer takes the easy half; the expensive half stays expensive.)*

## v1.35.0 (2026-08-27)

Two adopter issues closed, and one of them by **refuting its own premise** — including a piece of guidance this project shipped three releases ago on that same premise, unchecked. MINOR: `update-drift` Step 0's operands and Step 3's comparison both change what an adopter does.

### Step 3 was comparing the wrong file (corrects v1.32.0; closes #99)

v1.32.0 shipped an adopter's method — *diff the install against every tag and read which one minimises* — on their explanation that **the installer rewrites the header**. Measured, it does not:

```
grep 'cp "$src"' scripts/install-global-skills.sh     # a plain cp, no transform
cmp -s .claude/skills/curate/SKILL.md ~/.claude/skills/curate/SKILL.md   # IDENTICAL
```

The `SAVE AS` comment becomes real frontmatter **between `templates/<name>.md` and `.claude/skills/<name>/SKILL.md`** — a maintainer-side edit, not an install-time one. So the residue is not an installer constant; it is what comparing an install against the **template** produces instead of against the **reference install**:

| installed `curate` compared against | differing lines |
|---|---|
| `templates/curate.md` @ v1.34.2 | 24 |
| `.claude/skills/curate/SKILL.md` @ v1.34.2 | **0** |

**Exact zero, not a minimum.** Step 3 now says to compare against the reference install, with the tag-minimising sweep demoted to a `<details>` fallback for frameworks whose installers genuinely do transform — and a line telling the reader to check whether theirs does rather than assume it.

**#99 (stamp the source tag into the install) is closed as not needed.** Provenance is already recoverable exactly; a stamp would add a byte the tracked source lacks — the `--check` problem the issue itself flagged — to buy information a correct `cmp` already gives.

⚠️ **Third time in one day that a peer's mechanism was shipped or filed here without being run.** The other two were `--depth 1` and `--filter=blob:none`. All three arrived written as measurements; none was one; each cost under a minute to check. The rule *state the check before the claim* covers this and did not fire, three times, in the session that wrote it down.

### Step 0's operands collapsed to one file and reconciled it against itself (closes #100)

The block took `<project file> <template dir>`. An adopter shipping no `templates/` saw the operands collapse to the project file alone — so it reconciled that file against itself and reported clean. Now a named list with absent operands reported rather than silently dropped, and **a single-operand run called out as a finding**.

**The adopter's distinction is the part neither existing guard could reach**: a missed *stamp* and a missed *framework* are different failures. The zero-hit guard and the difference-listing both catch a missed stamp; neither catches a framework named only *outside* the operands, because it never enters the mention set. On their estate, widening moved a self-consistent nothing to 33 mentioned against 14 stamped and surfaced a third framework named once in a war story.

Dogfooded here: **five** framework names where the project file alone shows one.

## v1.34.2 (2026-08-27)

**PATCH** — v1.34.1's correction table had an unmeasured row of its own. Folded into the v1.34.1 entry below rather than repeated here, because splitting a correction from the thing it corrects is how the pair drifts.

## v1.34.1 (2026-08-27)

**PATCH** — a corrected claim and a seeded case; no behaviour change.

v1.34.0 said the sibling rung's one real exposure was *"a shallow or partial sibling checkout"*. **That is wrong**, and it was wrong because I accepted a plausible mechanism from an adopter without running it — in the same session that recorded *state the check before the claim, on any negative*.

**Measured:**

| clone mode | files in the working tree | reproduces it? |
|---|---|---|
| `git clone --depth 1` | **present** — depth truncates *history* | no |
| `git clone --filter=blob:none` | ⚠️ **UNTESTED** — see below | unknown |
| **sparse checkout** | **absent** | **yes** |

So the exposure is real but **one mode wide, not three**, and the two everyone reaches for first do not cause it. `tests/fixtures/dead-reference/` now seeds a genuine sparse-checkout sibling and asserts the **current, unfixed** behaviour — a file present upstream reading as dead. Seeding a defect you have decided not to fix is what makes it visible rather than theoretical: if someone closes it, that row turns red and says so. The case is guarded, so a git without cone-mode sparse-checkout reports SKIP rather than passing vacuously.

⚠️ **And the `blob:none` row above was not a measurement either — this is the third time in one thread that a claim was written as measured and was not, and the third instance is mine, inside the correction of the first two.** Both my test and the adopter's used a local `file://` remote, which answers `warning: filtering not recognized by server, ignoring` — while **still writing `promisor=true` and `partialclonefilter=blob:none` into the config**. So the clone looks partial by every flag anyone would check, and has **zero** missing blobs. My original run hid the warning behind `2>/dev/null`. A filtered clone from a real server is not reproducible here, so that mode is **unknown, not safe**. ⚠️ **The same trap makes a flag-based estate sweep report `partial` for a repo that is not one** — worth knowing for anyone auditing this.

The adopter's estate sweep — 16 sibling repos, none shallow, promisor, partial or sparse — stands on the one mode that matters, because they happened to check `core.sparseCheckout` alongside the flags their (wrong) mechanism implied. They named that themselves: a superset check saved a correct answer they could not have defended. Recorded as a window with its re-run command, not as a property.

## v1.34.0 (2026-08-27)

v1.33.0 stopped reporting a false *dead* and started withholding a true one. MINOR: a decidable outcome where there was none.

### A sibling on disk decides it (reopens and completes #101)

The adopter who reported #101 measured the fix against the one reference their repo **keeps unfixed on purpose as a control**: a cross-repo path whose sibling *is* checked out, and whose file is provably absent there, beside three of its neighbours. v1.33.0 called it *not checkable*. It was checkable, and dead.

**That is #93's own sentence pointing the other way** — the earlier bug claimed a verdict it had not earned; this one withheld one it had. v1.29.0 already settled the shape for `audit-context`: the answer to an undecidable case was never to drop the rung, it was a **third state** for the cases that are genuinely undecided.

| | sibling on disk | sibling absent |
|---|---|---|
| file is there | resolved | undecided |
| file is absent | **dead — provably** | undecided |

The left column is decidable and is now decided; the right column falls through to v1.33.0's disposition unchanged.

⚠️ **This is NOT the rung-4 gate #93 rejected, and the difference is the whole argument.** Rung 4 reads a repo name **out of prose**, which is only recognisable as a repo name when that repo is on disk — so per-reference decidability is not computable. Here the fragment **qualifies itself**: `AdopterRepo/scripts/x.py` names its repo in the path. No prose is parsed and nothing is inferred.

⚠️ **Residual environment-dependence, stated rather than discovered**: which of *dead* / *undecided* you get still varies with whether the sibling is checked out. What cannot happen is a **false *dead*** from the environment, and a neighbourless CI checkout degrades to exactly v1.33.0's behaviour. ⚠️ **The one way it does go wrong is narrower than this entry first said.** It read *"a shallow or partial sibling checkout"*, which is wrong and was corrected within the hour. **Measured**: `git clone --depth 1` truncates *history*, not the working tree, and `--filter=blob:none` fetches blobs at checkout — both leave every file present, and neither reproduces anything. **Sparse checkout is the only mode that omits files from the working tree**, and there a file present upstream reads as a confirmed dead reference. Now seeded in the fixture as a known, unfixed exposure. The wrong version was written by accepting a plausible mechanism from a peer without running it, in the same session that recorded *state the check before the claim*.

The fixture seeds **all four cells in one run**, `AbsentRepo` being a sibling deliberately never created.

### A version stamp is a number, not an adjective

Same adopter: within **hours** of committing a correct `v1.31.0` stamp, the word *current* beside it was false, because v1.32.0 and v1.33.0 tagged the same evening. The stamp was right; the adjective was a state claim about a world that moves — and **the framework's own release cadence is what falsifies it**, which an adopter cannot see coming.

`templates/release.md` Step 7 gains it as an instruction to release authors, and `templates/project-file.md`'s stamp line now says so inline. This is `curate` sub-step 5's *a state report decays; a claim does not*, landing on the one line in an always-loaded file that every session starts from.

## v1.33.0 (2026-08-27)

`curate`'s dead-reference extractor reported **12 dead of which 0 were dead** on its first adopter run. MINOR: a new output disposition is new behaviour.

### The better an adopter followed the cross-repo advice, the more phantom defects they got (closes #101)

Reported by an adopter. The extractor resolved against `git ls-files` **of the current repo**, so every qualified sibling reference — `AdopterRepo/docs/ARTICLE_RECORD.md`, the form the sibling step *tells authors to write* — was unresolvable by construction. Nine of the twelve were that. It is #55's pressure one check over: following the advice makes the tool worse.

⚠️ **The fix is deliberately NOT "resolve against the neighbours"** — that is the environment-dependence #93 took five review rounds to remove. A fragment whose first segment is not a top-level directory of this repo gets its own disposition, `cross-repo or removed top-level dir — not checkable from here`, matching how the sibling step's ladder already treats these.

⚠️ **Known cost, taken knowingly and stated in the code**: a genuinely dead `oldpkg/foo.py` whose top-level directory was deleted now lands in that bucket too, rather than in DEAD. That is a real sensitivity loss. It is accepted because a check with a 100% false-positive rate is not read at all, which costs more — and the fixture seeds both sides so the trade stays visible.

**`git ls-files` also had a false positive of its own**: a real file in a *gitignored* data dir is untracked, so a bare basename referring to it read as DEAD. It walks the filesystem with an explicit denylist now (`node_modules`, `.venv`, `vendor`, `__pycache__`, …), which excludes vendored trees without excluding what an adopter chose not to commit. #51's original `node_modules` false *negative* stays fixed — the fixture asserts a missing root `package.json` is not rescued by `node_modules/lodash/package.json`.

**New fixture `tests/fixtures/dead-reference/`**, and it exists because this extractor shipped **two** false-positive classes in one day, both found by adopters running it rather than by anything here. 11 cases, every one a class that has actually bitten; the program is extracted from the template rather than copied. Two mutants confirm the new assertions are non-vacuous: reverting the cross-repo arm turns two red, reverting the denylist walk turns two others red.

On this repo it moves 7 dead → 2.

## v1.32.0 (2026-08-27)

A lint rule for checks that cannot fail, a benchmark that measures the **review** rather than a checker, and three adopter-reported corrections. MINOR: a new lint rule is new behaviour under the v1.10.1 precedent, as rules 7, 8 and 9 were, and `update-drift` Step 3 gains a method rather than a clarification.

### Lint rule 10 — an ablation that cannot kill anything

The narrowest of the three shapes reviews here keep re-finding, and the only one decidable lexically. Two forms, both observed in this repo: a mutation whose replacement equals its target **modulo whitespace**, and an ablation declaring an **empty expected kill set**. Both apply cleanly, both report as passing guards, both constrain nothing.

⚠️ **It shipped its first draft reporting `0 violations` while unable to fire at all.** A stray `while IFS= read -r f` blocked on stdin and hung it; once that was fixed the fixture scored **0 of 4 positives**, because it invoked a path built from `$OLDPWD` that every intervening `cd` had reassigned. A rule about checks that cannot run, that could not run, reporting clean. The fixture is the only thing that said so, and the sequence is now in the rule's own header.

**Scope is a floor, not a ceiling**, and the header says so: a mutation that changes something real which no assertion happens to measure is the larger population, and it needs the mutant **run**, not a lexer. Fixture at `tests/fixtures/vacuous-guard/` — 4 positives, 3 negatives, and a bad-root case that must exit 2 rather than read as clean.

### A benchmark that measures the review, not the checker (H-016)

Every other fixture here measures a checker. `tests/fixtures/review-bench/` measures a **review configuration**: seven defect classes drawn from defects that actually bit this repo, a clean control, and a mechanical scorer. It exists because narrow-scope review had been adopted as the default on **one** run's evidence.

First result, 6 runs:

| config | recall on 6 seeded | findings outside the manifest |
|---|---|---|
| no-review (suite only) | **0 of 7** — silent, exit 0 on all three trees | — |
| broad-cold ×3 | 6/6, 6/6, 6/6 | 17, 16, 21 |
| narrow-cold ×3 | 6/6, 6/6, 6/6 | 5, 7, 8 |

Parity on known classes; broad reported **3–4×** more outside the manifest. H-016's own predicted outcome, including the caveat.

⚠️ **Two things it did NOT measure, stated because the number is useless without them.** It could not measure **precision**: the base tree turned out to carry unseeded real defects, so "outside the manifest" is mostly correct findings rather than noise. And it could not measure **cost**: both configs ran ~42k tokens on a three-file corpus, where the 2× gap on real work comes from re-deriving a large codebase. Cost stays sourced from the real runs.

### `curate`'s new extractor reproduced a phantom the sibling step had already solved

The first `/curate` to run the extractor shipped in v1.31.0 reported **`process.env` as a DEAD reference**. `templates/audit-context.md` documents that exact class and states the test — keep a filename-shaped token only when it still looks like a path. Fixed. Second time in one day that a checker written here reproduced a defect another surface in this repo had already fixed.

The read-surface gate command is also corrected: `find | xargs wc -c | tail -1` word-split a spaced path (measured: 5,000 reported of 10,000) and `xargs` **batching** made `tail -1` report one batch (6,000 files: 105,600 of 600,000). Both silent, both reading LOW. Now `-print0 | xargs -0 cat | wc -m`, which also fixes bytes having been labelled characters.

### Adopter report: the #94 marker rule failed in the release that wrote it

Reported by an adopter, running `/update-drift` across v1.26.1→v1.31.0.

⚠️ **v1.31.0 named marker strings for #52 and #77 and not for #50** — its other adopter-visible change to the same project-local skill. Verified: `nrisk` appears 3× in `templates/review-changes.md` and 0× in the changelog. Without markers, an adopter following `update-drift` Step 3 must record `not verified` for a change worth adopting, or eyeball a 577-line diff — precisely what #94 says a re-mapped adopter cannot do. `nrisk` and the `\001`/`\002` masking pair are now named; `n6_tier_row.md` is a *fixture* name and is not a marker. **This is v1.30.0's "a rule restated in many places, edited in one" one level up**: stated in the changelog and in `templates/release.md` Step 4, and not applied to the release stating it.

**`update-drift` Step 3 gains their method.** A user-global install is never byte-identical to a tracked copy — the installer rewrites the header — so a single diff against HEAD returns *differs* for **both** "behind by four releases" and "current, plus the installer's transformation". The naive reading produces a false *not adopted* on a fully current repo, which is the reading that makes an adopter re-copy a skill they re-mapped. Diff against **every tag and read which one minimises**; the monotone fall to a floor is the signal and the floor is the installer's constant. Their measurements ship as the evidence.

**Filed #99**: have `install-global-skills.sh` stamp its source tag, making that a one-line read instead of a tag sweep. It needs `--check` taught to expect the stamp, or every install reads as drifted.

**Adopter action: none required.** `curate` and `update-drift` are user-global — refresh via `scripts/install-global-skills.sh` after the tag is pushed **and** verified. Nothing breaks if you skip it.

## v1.31.0 (2026-08-27)

Three adopter-reported issues, all the same failure: **a check that reports nothing when it is broken, indistinguishable from reporting nothing because all is well.** MINOR — new checker behaviour in `curate`, new guidance in `release` and `update-drift`.

### `curate`'s dead-reference check ships an extractor instead of a rule (closes #51)

Sub-step 1 said *"for every file path mentioned, verify it still exists"* and left the extraction to the model. Re-derived per run means re-derived wrong: one adopter run produced **25 `MISSING:` lines, essentially all false** — bare basenames living one directory down, systemd *unit names*, paths on other machines, a file in a sibling repo. It survived because every run reports something, so nothing looks broken. This is #34's shape one step earlier.

It now ships a canonical extractor that **classifies rather than flags**: resolve as written → doc-relative → `memory/` → `docs/` → basename; quarantine absolute and `~` paths as `CANNOT VERIFY` (a claim about another machine, the same disposition a host-dependent probe gets); skip unit-name shapes and placeholder/glob shapes; and print `N dead / N unresolvable / N skipped / N resolved`, because `0 dead` alone cannot distinguish a clean index from an extractor that captured nothing.

⚠️ **Adopter-visible, and three of these changed after the first draft.** Resolution is against **tracked files** (`git ls-files`), not the whole tree: an `rglob` walk indexed `node_modules/`, `.venv/` and `.git/`, so a document naming a root `package.json` that does not exist resolved against `node_modules/lodash/package.json` — a false *negative* in the one check whose purpose is finding dead references. There is a **new output class**, `ambiguous: N files match …`, because a basename-keyed map kept one winner per name by iteration order and a bare `helpers.py` with two answers resolved silently, while `audit-context` reports that same input as a COLLISION. And a leading `@` is stripped by prefix, not by character class — `lstrip('@')` printed `types/node/index.d.ts` for `@types/node/index.d.ts`, text the document never contained.

⚠️ **Its first run on this repo reported four of its own false positives** — `templates/<name>.md`, `docs/work-items/<slug>.md`, `.claude/settings*.json`, `memory/project_*.md` — all shapes, not paths, and all a class `audit-context` had already solved. Fixed before shipping, by running it rather than reading it.

### `review-changes` Step 1.5: CRLF measured, YAML frontmatter fixed (closes #52)

The CRLF strip landed earlier; what was missing was a **measurement**, and memory recorded that the earlier re-check used an unsound extraction, so nothing was claimed. Now measured on seeded input: a lossy row under CRLF is reported, a clean CRLF table stays quiet, and ablating the strip kills the CRLF case — without it *no table in the file is examined* and the run is byte-identical to clean.

The issue's second defect was live and is fixed: `isdelim()` accepts a bare `---` and its guard is satisfied by a pipe in the **previous** line, so YAML frontmatter whose `description:` contains a pipe reported as a malformed table. Not exotic — every `SKILL.md` here has a `description:`. The frontmatter block is now skipped whole, which is preferred to requiring a pipe in the delimiter row (that would reject the pipe-less delimiter rows GFM permits). A setext heading containing a pipe still reports; rarer, and documented rather than fixed.

**New fixture** `tests/fixtures/step15-tables/`: 4 positives, 3 negatives, 2 ablations, the program **extracted** from the template rather than copied so it cannot drift. ⚠️ **One seeded negative was wrong when written** — "excess empty cells lose nothing, so it must stay quiet" — contradicting the step's own text two screens up, which says that case reports and the human adjudicates. Reclassified to a positive. Written from reasoning, corrected by running it; the same lesson v1.30.0 recorded about ablation kill sets. ⚠️ **And one ablation killed nothing when written**: mutating `infm { next }` left the two rules that consume both `---` lines intact, so it read as a passing ablation over an unguarded rule. It now mutates the entry condition.

### `curate` measures its own read surface before reading (closes #46)

The skill *body* is ratcheted by lint rule 8. What a run **reads** was not, and it is 4–25× larger and fresh tokens every time. Measured on three real repos by #46's own scope (everything a `/curate` run opens): 147,209 characters here, 222,120 in a sibling, **1,000,426 across 69 files** in a third — where the step could not read its own inputs in one context window and nothing said so.

Step 0 now opens with the measurement and a threshold. Above ~300k characters, do not read the corpus: work from the runners, which take paths and report without pulling documents into context, curate the index and newest topic file only, and **say which files you did not open**. A run that silently reads a third of its inputs and reports as though it read all of them is this method's own failure mode one layer up. *(This repo measures **254,252** by the gate's narrower scope — `memory/` and `docs/work-items/` only — against 147,209 by #46's wider one. Two different scopes, both real; the gate deliberately measures the corpus it would otherwise read whole.)*

### Four ways a `verify:` annotation passes while its claim is false (closes #66, #62, #65, #61)

Four separately-filed adopter observations turned out to be one failure seen four ways, so they ship as **one** rule in sub-step 5 rather than four — v1.30.0's lesson being that a rule restated in seven passages gets corrected in one and left wrong in six.

- **The probe asserts a proxy.** `ls-remote | grep -q .` under *"v1.21.0 tagged and pushed"* proves *some* tag exists — greenest on the day it is most wrong.
- **The check was never tight.** Seeded-true-positives fires on a *loosened* check; one that never caught anything looks identical to one that works. The tell is a deletion that fails to turn anything red.
- **The count travels and the enumeration does not.**
- **A state report decays; a claim does not.** Three instances here, two this week — including a changelog note announcing itself as *"Corrected in v1.31.0"* while v1.31.0 was still unreleased. The tense of the intended outcome, in a note about being wrong.

### What to adopt, and what most people don't (closes #47)

`docs/GUIDE.md` gains a measured section, and `README.md` a pointer to it. Across 58 repos: project file **58**, gotcha log 21, memory index 18, runbook 7, work items 6, ADRs 5, hypothesis log 5, **Layer 5 coordination doc 0**.

⚠️ **Stated with its limit**: these are file-existence counts, not usage counts, so they measure *adoption* and cannot distinguish a bad artifact from a good one nobody has needed yet. It ships as an **ordering** — add each layer when you feel the problem it solves — because adopting one before you have that problem is ceremony, and ceremony is what gets a method abandoned. Layer 5 stays documented, and the guide now says plainly that nobody uses it.

### Step 1.5 gains a third construct: emphasis spans (closes #50)

Step 1.5 exists for one property — *correct in the diff, wrong when rendered* — and checked two constructs. **Emphasis is a third with the same property**, reported by an adopter after a formatter joined two `**`-globs inside one bolded phrase and corrupted both.

⚠️ **Three drafts, each refuted by running it over this repo rather than over its own fixture.** "A risky token anywhere on a bold line" reported **28** lines here. "Two of them" still reported **15**. Both were every risk-tier row in `review-changes` itself, where `**HIGH**` opens *and closes* inside one table cell and the globs sit in the next — co-located, never adjacent. Only the third draft is right: code spans are masked to one character each, bold runs are paired positionally, and a token counts only when it lies **inside an open bold run**. That reports **1** line in this repo, and it is a true positive — the CHANGELOG entry that quotes the original defect.

`n6_tier_row.md` seeds that exact shape, and ablation A5 reverts the bold-nesting test to prove it is what holds those 15 lines back. #50 asked for seeded positives *and* negatives before shipping, citing the table check's own 39% false-positive history; that was the right instruction and each draft would have passed a fixture-only check.

⚠️ **Adopter markers for this change, and their absence is the #94 rule failing in the release that wrote it** — reported by an adopter running `/update-drift` across v1.26.1→v1.31.0. A current `review-changes` contains **`nrisk`** and the `\001`/`\002` masking pair in the emphasis block. `n6_tier_row.md` is a *fixture* name and appears nowhere in the template, so it is not a marker. Without these, an adopter following `update-drift` Step 3 must record `not verified` for a change worth adopting, or eyeball a 577-line diff — precisely what #94 says a re-mapped adopter cannot do. This release applied its own new rule to #52 and #77 and **not to its other adopter-visible change**. That is v1.30.0's *a rule restated in many places, edited in one*, one level up: stated here and in `templates/release.md` Step 4, and not applied to the release stating it.

**No adopter-installed file changed for #95, #96, #97 or #98**, and that is deliberate rather than the #92 shape: all four are oracle-scoped — CLI exit codes, fixture assertions, and a per-row report label no skill text prescribes. #98's other half, the coverage header's universal, already carries its carve-out from v1.29.0.

### Two more counts corrected (closes #97)

*"33 references on the main fixture"* described a **no-neighbour** run; the run this harness performs pins three siblings, where that total is 0 by construction. The `RUNG 4 COVERAGE` line prints unconditionally — only its explanatory body is conditional. And the SIGPIPE hazard applies to **12** sites, not 13: the thirteenth is a `grep -c`, which drains stdin and cannot SIGPIPE.

### The reference oracle's report body gets asserted (closes #95, #96, #98)

Four rows, because five mutants printed a wrong report with the suite green. **X21** — an unrecognised `--` argument was consumed as `<repo-root>` and returned `DEFECTS (exit 1)`; measured, `--sibling-roots` (note the s) did exactly that, and `grep -nE '\b64\b|usage'` over the harness returned nothing beforehand. **X22** — the angle-bracket arm labelled its rows `declared-placeholder`, pointing the reader at a rung-4 sentence false for a row no rung decided. **X23** — the FINDINGS body on a no-neighbour run, which no assertion had ever read because the main run pins three siblings. **X24** — *one section or the other, never both*, which Step 4 states as a design rule and nothing checked. ⚠️ X24's first draft keyed on the path alone and reported two legitimately-different references as a violation.

### "Re-copy it by hand" is destructive advice for the adopters most likely to need the fix (closes #94)

`review-changes` is project-local, so fixes propagate only by copying. Two release notes said *"project-local and must be re-copied by hand."* For an adopter who **re-mapped** the skill — rewrote its risk tiers for paths their repo actually has, which one adopter records as an operative rule because a verbatim install would tier everything LOW and quietly do nothing — following that instruction destroys the adaptation. Their copy is also the one that has diverged furthest, so they are the least able to eyeball a 577-line diff and the most likely to need the fix.

Both changelog lines are **corrected in place** rather than rewritten, and now name marker strings (`isdelim($(0))`, `sub(/\r$/, "")`, `infm`) an adopter can grep however far their copy has drifted. `templates/release.md` Step 4 gains the general rule: for a copied artifact, name the surgical change and its markers, never only "re-copy it". `templates/update-drift.md` Step 3 gains the other half — a re-mapped project-local skill needs a **content** check, and a version stamp cannot answer for it, because a defensive fix looks like nothing: the framework shipped one where broken and fixed were semantically identical in isolation, with no error, no empty output and no non-zero status.

**Size**: `curate` **+4709**, `update-drift` +735, `review-changes` +542, `release` +465. ⚠️ The `curate` figure was first written as **+2153** — understated by more than half, on the one file the entry is mostly about, and measured wrong rather than mistyped. `size-baseline.tsv` was right the whole time; only the prose was wrong, which is why rule 8 passed. Three of the four buy a check where prose used to be; the fourth buys the rule that stops the bad advice recurring.

## v1.30.0 (2026-08-27)

### Marking a reference the local tree answers made the run undecided (round 5 on #93)

Step 4's marked-path arm ran rungs 1, 3 and 4 and **skipped rungs 1b and 2**. While the fall-through was the placeholder skip, that was invisible. v1.29.0 made the fall-through *undecided* at exit 2, and the gap became #93's own defect a third time — in the one direction no seeded row covered.

**Measured**, one reference, one repo, same bytes:

| | no neighbour on disk | neighbour on disk |
|---|---|---|
| `` `helpers.py` `` **marked** — v1.29.0 | **exit 2**, COVERAGE INCOMPLETE | exit 0 |
| the same reference **unmarked** — v1.29.0 | exit 0, `fragment -> src/helpers.py` | exit 0 |
| `` `helpers.py` `` **marked** — v1.28.0 | exit 0 | exit 0 |

So this is a v1.29.0 regression, and the verdict line was false on its own terms: it said rung 4 *was needed* for a reference rung 2 resolves.

**The fix is a distinction the step had conflated.** *Is the reference decidable?* — any rung that **ran** and resolved it answers yes. *Is the marker mislabelled?* — only rung 1 and rung 1b answer that. The marked arm now runs 1, 1b, 2, 3, 4 in the same order an unmarked path does. Rung 2 **decides without adjudicating**: a marked path with a suffix match is excused, never reported, which is #56 unchanged and is why a repo shipping a template *and* instances of it still has a correct move.

⚠️ **New behaviour, and the reason this is MINOR rather than PATCH: rung 1b now adjudicates.** A marked path that resolves *next to its own document* is reported as a stale marker, where before it was silently excused. Markdown link semantics **are** doc-relative, so such a path resolves as written in the only sense a reader's link obeys — but adopters will see findings they did not see before, and they are real ones.

⚠️ **Two absolutes shipped in v1.29.0 are refuted by that same run**, both in the step's own text, both about behaviour and both unhedged: *"the marked and the unmarked reference land in the same undecided section and return the same status"* and *"marking changes the reason recorded against it, not the run's ability to decide it."* Each is true only for a path **no local rung resolves**; the scope is now stated. This is the absolutes-in-descriptions pattern again, on the surface the pattern governs.

⚠️ **A third claim in v1.29.0's own entry was miscounted** and is corrected in place above: the both-forms case was justified by *"`templates/project-file.md` … already ships four such markers."* Measured, that file ships **five** markers on four lines and **none** is angle-bracket-shaped — zero of the class claimed. The case is real (the step tells authors to write both forms); the evidence cited for it was not.

**Fixture** (`tests/fixtures/reference-integrity/`): rows **X17–X20** and two documents. X17/X18 pin a marked path the local tree answers — same status with and without a neighbour, which is the property the whole third state exists to give. X19/X20 pin the doc-relative adjudication in both environments. Ablations **A11** (skip the suffix rung) and **A12** (skip the doc-relative rung) revert each half; **A5 and A6 widened again** when the rows landed — A5 gains X20, A6 gains X18. Kill sets were **measured by running the mutants**, per v1.29.0's own lesson, and the stale `X1, X5 and X8 … none of the seven` comment beside the ablations is now the measured `X1, X5, X8, X11, X13 and X17 … none of the twelve`.

**Size.** `templates/audit-context.md` grows 43352 → 45516 bytes (+2164) and the rule 8 baseline is updated deliberately. It buys a corrected rung order, the decidable/mislabelled distinction, the scope on two refuted absolutes, and a hedge on a third: *"rung 4 declines an angle-bracket segment wherever the audit runs"* is refuted by a neighbour holding a literal `<…>` filename, which suffix-matches (rare — illegal on NTFS — and real).

### Round 7 — prose only, and it found the consolidation table wrong

Scoped deliberately to prose consistency (the oracle's behaviour is held by rows X1–X20 and ablations A1–A12; re-deriving it costs more than it catches). Eight findings, all in text this release wrote:

- **The table's row for *resolves nowhere, neighbour reachable* said `Findings`.** Measured: the oracle puts it in `Skipped as declared-placeholder` at exit 0, and three other passages in the same step say the same. That row is the correctly-marked placeholder — the case the marker exists for.
- **The unhedged absolute the release claims to have hedged was re-created verbatim in the new paragraph**, one screen above its own hedge: *"excused wherever the audit runs"*, contradicted by the carve-out below it. The named defect of the release, reproduced inside the fix for it.
- **The table had no row for an angle-bracket segment**, while the prose describes two outcomes for one. Added, as the fall-through it actually is.
- `:73`'s *"a marker on a path that does resolve is reported"* — the pre-#56 wording, four lines above the corrected form at `:75`. Two orphaned sentences left by the rewrite (a dangling *"Only once nothing local has answered it"*, and a *"still"* whose antecedent was deleted). *"Split the output into three sections"* while the step now names five. Three CHANGELOG errors, including *"Three were mechanical"* over four bullets.

### Round 6, and what it says about the shape of this document

Round 6 ran on round 5's fix and found nine more defects. Four were mechanical and are fixed here:

- **The new rung-2 arm had no counted-section guard, and the suite was green over the hole.** Replacing its `placeheld.append(...)` with a bare `continue` dropped both of `localmark.md`'s paths from **all six** counted sections and every case still passed — X17/X18 assert `VERDICT: CLEAN`, which a silent drop satisfies perfectly. Every *other* excusing arm in the oracle already had this guard; the identical mutation one arm down is killed instantly by N20. That is the silent-skip failure the fixture exists to prevent, in an arm added by the commit that was fixing a different instance of it. Now X17c, which also pins the collision count inside the message.
- **`review-prompt.md` (N25) started flowing through the new arm and was not in the enumeration list.** Added.
- **Three mutants of the rung-1b message survived green**, including one that reports `resolves at rung 1, as written` for a path that resolved doc-relative — a false provenance, which is the same objection this file makes twice for ordering rung 3 before rung 4. `docs/docrel.md` held one reference, so any finding satisfied `1 finding(s)`. Now X19c asserts the reason, per the fixture's own T19 rule.
- **An angle-bracket segment with a literal file of that name on disk was reported as a `STALE PLACEHOLDER MARKER`** — prescribing the removal of a marker not in the document. The two adjudicating arms now pick the wording from the form that excused the path, seeded as the markerless twin in `docs/docrel.md`.

⚠️ **The other five were all one shape: a rule restated in many places, edited in one.** A stale rung list ("at rung 1 or rung 4") four paragraphs above the new text; "a path a local rung answers stays in the skip section", true for rungs 2 and 3 and false for 1 and 1b; a correction written in the present tense about behaviour the same commit removed; "every rung-2, rung-3 and rung-4 resolution" in the reporting section, widened by the fix and not updated. **Step 4 stated the rung order and its consequences in at least seven separate passages** — the intro limit, the skip-section rule, the local-resolution rule, the qualify-instead advice, the marker/angle-bracket carve-out, the status paragraph and the reporting list — so every release corrected one and left the rest. That is a fair description of rounds 1 through 6 as a whole, not just this one.

**So this release consolidates rather than adds.** One table states, once, what a marked path does at each rung: which rungs *adjudicate*, which only *decide*, and which counted section each outcome lands in. The other passages point at it instead of restating it. ⚠️ **It did not shrink the file: +2164 bytes.** The table costs more than the restatements it replaced, and round 7 then found the table's own fifth row *wrong* — it said `Findings` for a marked path resolving nowhere on a tree that could test it, which is the correctly-marked placeholder, the case the whole feature exists for. An adopter following that row would report every legitimate placeholder as a defect. The suite stayed green because the oracle agreed with the prose and not with the table. What consolidation bought is one place to correct, not fewer bytes; the honest claim is that the *next* contradiction has one home instead of seven.

**Round 5 is the round that found this, and it ran only because the last session recorded that it had not.** Rounds 1–4 all ran on #93 and all found defects the previous round's fixes had created; round 4's fixes then shipped unreviewed. Round 5's other findings — unasserted mutants in the report body, an unrecognised flag returning a verdict instead of exit 64, three stale counts — are filed as issues rather than fixed here.

## v1.29.0 (2026-08-26)

`audit-context` Step 4 has three outcomes instead of two. MINOR: new behaviour on a shipped skill, per the v1.10.1 precedent. ⚠️ **Adopter action**: `audit-context` is user-global — refresh via `scripts/install-global-skills.sh` after the release tag is pushed **and verified**. `adopt.md` also changed, and is read from the URL rather than installed. Nothing breaks if you skip the refresh; the old step keeps reporting an undecidable reference as a confirmed break.

### An exit status that fires on where the audit ran, not on what it audited (closes #93)

Rung 4 resolves a reference inside a neighbouring repo. A repo checked out on its own — CI, a fresh clone, a container — has no neighbour reachable, so a reference that resolves perfectly well on the maintainer's machine came back unresolved there, and unresolved was a defect. You cannot wire that into a gate without it failing for a reason that is not a defect, and a gate that fires on its environment trains its reader to ignore it.

Step 4 already required naming the rungs you could not run, per-reference, in prose. What it had no shape for was the **verdict**: an undecided run had to be reported as one of the two verdicts it had not earned.

| outcome | when | exit, if you automate it |
|---|---|---|
| defects | a rung that actually **ran** ruled a reference out or ambiguous; or a document could not be read | 1 |
| coverage incomplete | nothing was ruled on, and something was left undecided because rung 4 had no neighbour to run against | **2** |
| clean | nothing found | 0 |

**The third state is deliberately not exit 0**, which is what the issue sketched. With no neighbour reachable, nothing can say *which* unresolved references a neighbour would have rescued — so a genuine break is in that bucket too, and exit 0 would be a loosening certified by a run that found nothing. 2 stays non-zero: a caller written as `check && …` behaves exactly as before, and only one that opts in (`|| [ $? -eq 2 ]`) accepts an undecided run.

⚠️ **This does not make the status a property of the repo, and the first draft of this entry claimed it did.** Rung 4's gate is a repo *name in the prose*, and a name is only recognisable as a repo name when that repo is on disk — so per-reference decidability is not computable, and *was any neighbour reachable* is a coarse stand-in in both directions. **Measured**: with one *unrelated* clone next door, a reference naming an absent repo is reported as a confirmed break, because rung 4 counts as having run. A repo with unmarked cross-repo residue in a neighbourless checkout moves from permanently exit 1 to permanently exit 2 — the status still varies with where it ran, it just no longer claims a verdict it has not earned. **A repo carrying `<!-- placeholder -->` markers moves 0 → 2 there**, which is a real change in kind and not only in number: a caller written as `check && …` used to run its right-hand side on that repo and now short-circuits. Running the audit where the neighbours are reachable is the only move that restores a decided verdict; marking is not, and a draft of the step said it was. That is the whole of what this buys, and the step says so inline.

Step 8 gains a verdict line and a fourth bucket, and `adopt.md`'s update prompt — whose three severity bullets are a verbatim copy of Step 8's — gains them too: **Unconfirmed**, which is not a severity. Telling someone to fix a reference that was merely unchecked is how a report stops being read. Nothing lints the duplication between those two lists; a review found it.

**The `curate` precedent is cited for the disposition, not the trigger.** Measured: `curate` Step 0 sub-step 5 reserves 2 for *the run itself cannot be trusted* — its own summary names four conditions (no files given, an unreadable operand, nothing extracted, nothing that produced a verdict), so a run with 200 passes and one `CANNOT VERIFY` exits 0. Step 4 reaches *coverage incomplete* on a single undecided reference in an otherwise decided run. The shared part is that a thing which is neither a pass nor a failure gets its own state; the trigger is not shared, and the first draft cited it as though it were, in three places.

### Three defects the review found in the first draft, listed because the count is the argument

**A marker is rung-4 traffic too, and the first draft excused it.** A `<!-- placeholder -->` on a cross-repo path is tested against the neighbours (the #73 arm). With no neighbour that test cannot run, and the draft dropped the reference silently into the placeholder skip: measured, the same repo and the same bytes gave `DEFECTS (exit 1)` with the neighbour on disk and `CLEAN — no findings (exit 0)` without it. Exit 0 on a repo a reachable neighbour would have reported — the direction the same draft's own prose called the worse one. It is now undecided, seeded as X8/X9, and armed by ablation A7.

**The verdict line printed counts under a label that did not describe them.** `DEFECTS — 1 finding(s) ruled out by a rung that ran` over `FINDINGS total: 0`, for a document that could not be read — no rung ran on it. And on the main fixture with no neighbour, `5 finding(s)` while 37 references sat undecided with no line saying where they went. Both fixed; the undecided now have their own enumerated section, and the file's own rule applies to its verdict — a count inside a message is a measurement and has to be true.

**The new fixture tree leaked into the old one.** `exitcodes/repo` sits at `*/*` from the fixture root, which is the main run's `--sibling-root`, so `git init`-ing it made the main fixture scan a fourth neighbour **named `repo`** — a token `_marked_siblings` finds in 13 lines of that fixture's prose — 6 of them because a hyphen is a token boundary, so an unbackticked `sibling-repo` names it, and the other 7 just ordinary English (*"this repo's file"*, *"from the repo root"*). It sorted first into a loop that breaks on the first hit. **The suite stayed green, and none of the fixture's own documents changed verdict** — a probe document written for the test is what flipped, from a reported break to a clean rung-4 resolution. That is the shape of the hazard: nothing was wrong yet, and the next file added under that tree decides whether something is. This is the class `refcheck.py`'s own header records as history, reintroduced by the change that cites `--sibling-root` as the cure. The audited root needs no `.git` at all; X10 now asserts the neighbour count so the next tree cannot leak silently.

### The gate was untested, 54 named cases deep into the report it prints

`tests/fixtures/reference-integrity/run.sh` captured the oracle's output with `|| true` at all three call sites, so **no case had ever asserted `refcheck.py`'s exit status** (`git show origin/master:…/run.sh | grep -nE '\$\?|rc=|if python3'` → no matches; a positive would have been a `$?` comparison or an `if python3 refcheck.py; then`). Case E1 did assert an exit status, of the *other* oracle — `envshapes.py` — which is why the claim is scoped to the file the change is about rather than to the harness.

Fourteen rows now assert the table (X1–X9, X11–X15), against a tree with two sibling roots — one holding a neighbour, one holding none. Each asserts the exit **status** and the verdict **label**: a review swapped all three labels while leaving every `rc` untouched and every row stayed green, which is this fixture's own T19 lesson one layer up. X10 is not one of them — it is an isolation guard reading the *main* run's neighbour count.

**The ablations are committed rather than described.** The first draft asserted "six mutants, each failing exactly one row" in prose, with the mutants nowhere in the tree; two reviewers reconstructed them and got different row counts under equally natural readings of two of them. `ablate()` now pins the exact replacement text, fails if the site has moved or the mutation is a no-op, and asserts the exact set of rows that must go red:

| ablation | rows it must kill |
|---|---|
| A1 revert the split | X4 |
| A2 exit 0 when only unconfirmed — the issue's own sketch | X4, X9 |
| A3 mark every unresolved reference unconfirmed | X3 |
| A4 drop the unread-document arm | X7 |
| A5 treat "no neighbour" as "nothing is decidable" | X6, X15 |
| A6 make the whole **run** indeterminate when no neighbour is reachable | X2, X12, X14 |
| A7 excuse a marker the rung-4 test could not run against | X9, X15 |
| A8 treat an angle-bracket segment as undecided too | X12, X14 |
| A9 let the marker win over the shape | X14 |
| A10 drop the mixed-verdict clause | X15 |

**Five of the ten expected sets in that table were wrong when written and were corrected by running them** — A1 (predicted X4+X9, kills X4 alone, because an untested marker never enters `findings`), and A5/A6/A7, each of which silently widened when a later row was added. An ablation's kill set is a measurement of the mutant, not a property of the row it was written for. That is the argument for committing mutants rather than describing them, measured four times on this change's own drafts. ⚠️ **X1, X5, X8, X11 and X13 are killed by none of the ten** and are recorded as shape coverage rather than guards.

### Round 4: three more, two of them holes in round 3's own tests

**The angle-bracket exclusion was on the wrong discriminator.** Round 3 tested `frag in placeheld_frags` before the shape, so a path that is *both* angle-bracket-shaped **and** `<!-- placeholder -->`-marked took the marker branch and went exit 0 → exit 2 on where it ran — the defect round 3 had just fixed for the unmarked form. Not a corner: the step tells authors both markers are needed. ⚠️ **The evidence cited here was wrong and is corrected in v1.30.0** — `grep -n -- '<!-- placeholder -->' templates/project-file.md` returns 4 lines carrying 5 markers, and **none of them is angle-bracket-shaped**, so that file ships *zero* paths of the both-forms class this paragraph claimed four of. A positive would have read `` `docs/work-items/<slug>.md` <!-- placeholder --> ``. The shape decides first now; X13/X14 seed it and ablations A8/A9 hold the ordering from both sides.

**Deleting the whole `UNCONFIRMED` section left the suite green**, with 33 references then appearing in no counted section at all — the silent-skip failure this fixture exists to prevent, in a section newer than the loop that guards it. X16 asserts the enumeration and the total, not just the verdict's count.

**Deleting the `N left undecided` clause also left it green**, because no row produced a confirmed finding *and* an undecided reference in the same run. `mixed.md` and X15 do; A10 is its guard. Adding it also caught a `set -e` abort in the new block — under `pipefail`, an expected non-zero status aborted the harness and silently skipped every later assertion, which is the same failure class the block was written to close.

Two normative claims were false for one of the two marker forms they govern: *"a marker is rung-4 traffic too"* is true of `<!-- placeholder -->` and false of an angle-bracket segment, and an adopter implementing it literally rebuilds the defect above. Also corrected: *"checked only for mislabelling — that it does not resolve after all"* stated the inverse of the condition the check fires on, and Step 8 and `adopt.md` both said "open with the verdict, before the severities" while printing that instruction *after* the severity list.

### Smaller corrections found on the way

- `rung4_runnable` had been assigned and never read since it was introduced, under a comment claiming findings were "annotated to say so". They were not; the annotation now exists and the comment is true.
- The rung-4 coverage header said *"treat every finding below as unconfirmed"*, which over-claimed — a finding a **local** rung ruled on stands whether or not a neighbour is present.
- `--legacy` prints no verdict line and always returns 0, which falsified two absolutes in the new module docstring. Scoped to the default path rather than hedged away.
- A usage error exited **1**, which this change has just given the meaning "a rung ruled on something". Usage now exits **64** (`EX_USAGE`), so a mistyped flag cannot be read as either verdict.
- The **new** assertions use here-strings rather than `printf | grep -q`: under `pipefail`, a `-q` that matches early can SIGPIPE the writer and score 141 as a miss — harmless on a 1 KB report, loud and wrong on a large one. ⚠️ The **12** pre-existing sites in that file were left alone and still carry it; this is a hazard recorded, not a migration completed. *(Said 13 until v1.31.0. `grep -c "printf '%s'.*| *grep"` returns 13, but the thirteenth is a `grep -c`, which drains stdin and cannot SIGPIPE — #97.)*

`templates/audit-context.md` grows 38037 → 43352 bytes (+5315), recorded here for lint rule 8.

## v1.28.0 (2026-08-26)

Nine open issues closed in one batch: one measured hole in the repo's own sensitivity harness, two defects in `update-drift`'s stamp finder, three in `audit-context`'s reference checker, a timing contradiction between two shipped surfaces, a unit disagreement between two shipped surfaces, and the missing pre-commit trigger in the artifact every adopter copies. MINOR: new checker behaviour and new template rows. ⚠️ **Adopter action**: three skills changed. `audit-context` and `update-drift` are user-global — refresh via `scripts/install-global-skills.sh` after the release tag is pushed **and verified**. `review-changes` is project-local and must be re-copied by hand. ⚠️ **Corrected below — do not follow this literally if you RE-MAPPED the skill** (rewrote its tiers or paths for your own repo): re-copying destroys the adaptation, and the adopters most likely to need the fix are exactly the ones it would hurt (#94). Grep your copy for the marker strings instead — a current `review-changes` contains `isdelim($(0))`, `sub(/\r$/, "")`, `infm` and `nrisk`. Missing markers name the surgical change to apply by hand. Nothing breaks if you do neither; the old `audit-context` still runs, it just keeps reporting the correct references #54/#55/#56 are about.

### 9 of 29 ablations in `verify-runner` proved nothing, and a silence-mutant is what showed it (closes #90)

`norow:` and `notrow:` assert that a row **disappeared** from the report. Their only aliveness guard was the summary line — on the reasoning that a runner which died mid-loop never prints one. That closes the **crash** form of a dead runner and not the **silence** form.

Measured on the shipped fixture. The mutant suppresses the four per-row report sites (`MALFORMED`, `MANUAL`, `CANNOT-VERIFY`, and the `%-14s` verdict row) with a `:` prefix. Everything else is intact: it still extracts, still **executes every command**, still counts, still prints its summary line and its exit status.

| | before | after |
|---|---|---|
| ablations passing against the silence-mutant | **15** | **6** |
| of those, legitimate | 6 | 6 |
| of those, **vacuous** | **9** | **0** |

The six legitimate passes are the five `canary:` ablations, which assert a filesystem side-effect the mutant deliberately preserves, and `A5-subshell`, whose mutation genuinely kills the run before its summary. The nine vacuous ones were `A8`, `A9`, `A10`, `A22`, `A23`, `A25`, `A27`, `A29`, `A30`.

The fix is a co-seeded control — `c00`, a claim the mutant must **still** report as PASS. Its position is its whole design: the file passed **first**, above every fence, plain prose, lower-case marker, no pipe, no code span, no table, because every mutation these ablations apply must leave it reportable. `A10` is why it must live in the first file: that ablation removes the per-file state reset, so an open fence legitimately blanks every later file, and a control in `claims.md` would fail for a reason that is not death.

Four of the nine assert the disappearance of a **MALFORMED** row, and `c00` alone does not cover them — a mutant silencing only the MALFORMED site satisfies the consequence with a live verdict site. Those four carry `ctl:c00,m02` and require the MALFORMED site alive too; `m02` reports through the double-open branch, which none of these ablations touch.

**An absence-shaped consequence declared with no control is now a fixture failure, not a silent default** — otherwise the next ablation added reopens the hole.

This is the same hole #86 closed in `tests/fixtures/dollar-digit/` **earlier the same day**, in v1.27.0 — a fixture written *by the change that found it*, which then found it here. Reconciliation line moves `ran 30 of 46` → `ran 31 of 47`, and again to **`ran 32 of 48`** when round 3 adds the second control `z99`; the shipped assertion is the latter.

**`tests/fixtures/installer-release-guard/` was the second half of #90's scope, and the first draft got it wrong in the most instructive way available.** That draft called the fixture *"structurally immune"* and said it *"cannot pass anything vacuously"* — an absolute in a description, derived by reading `judge` rather than by running the experiment #90's scope line explicitly asked for (*"has ablations, not measured. Same audit needed"*). A reviewer ran it.

| | before | after |
|---|---|---|
| cases passing against a full silence-mutant | **1** | **0** |

`judge` really is immune, for the stated reason — both its dispositions rest on a filesystem side-effect. But **`N12-unwritable-destination` does not go through `judge`**: it is hand-rolled, and its only positive test was the *absence* of `': installed'` from the transcript. A silenced installer prints nothing, `cp` still fails so `rc` stays non-zero, and the case passed having demonstrated nothing — the #90 shape, sitting inside the fixture the change had just declared immune to it. It now requires the `could not copy to` line, which `N13` had all along.

Getting the mutant right took two tries as well, and that is worth recording next to it: an intermediate version missed the `printf` inside `list_detail()`, reported 9 positives passing, and looked like nine vacuous cases. **A mutant that leaves any report path alive measures nothing.**

### `update-drift` Step 0 could not see two whole classes of pin, and reported the partial find as a complete one (closes #88, #72)

Two adopter reports, one step.

**#88 — the separator class.** ``Adopted from `agent-ready-projects` `templates/review-changes.md` (v1.18.0`` puts **33** characters between the framework name and the version. The shipped bound was `{0,24}`, so that stamp was invisible for a whole adoption while two others in the same repo were found — the file carried v1.25.x/v1.26.x content under a v1.18.0 provenance line throughout. Widened to `{0,60}`, one bound away from the step's own sentence warning that a matcher keyed too narrowly "reports an **unstamped project** when the stamp is merely written differently".

**#72 — a pin that is not a version.** A project may pin a **commit hash**. The matcher requires `[0-9]+\.[0-9]+`, two dot-separated numeric groups, so no separator width reaches a hash. A second matcher now runs for it, with a separator class that excludes letters or a hex run matches inside an ordinary word.

**Two matchers, because the two separator classes are incompatible.** Matcher 1 allows letters between the name and the version, since a provenance line puts a filename there; matcher 2 must exclude them, or a 7-character hex run matches inside an ordinary word. One pattern cannot hold both rules. Combining them as `(a|b)` works fine on GNU grep 3.12 and busybox, and the template says so — adopters may combine them.

⚠️ **The first draft justified the split with a measurement that was an artifact of the reviewing agent's own tooling, and this is the finding worth carrying out of this release.** It claimed the alternation is *"rejected by ugrep 7.8.4 with `exceeds complexity limits`"*, and that *"ugrep ships as `grep` on some systems, this one included."* The failure reproduced on demand and looked solid. It was not the machine. `type grep` in that shell resolves to a **wrapper function installed by the agent harness**, which re-invokes ugrep with `-G` (basic-regex mode) and a set of injected flags; the ERE alternation blows the complexity limit only under that combination. `/usr/bin/grep` on the same machine is **GNU grep 3.12**, and it accepts the pattern at rc 0. So a normative instruction shipped into an adopter-facing template on the strength of a measurement of the reviewing tool rather than of the adopter's environment.

The hostile-environment rule this repo already carries says to run a command where it will be punished. This adds the other half: **establish what your instrument is before you quote it.** `grep --version` was never run against the `grep` the shell actually resolved — `type grep` is what would have shown it, and no rule here asked for that.

⚠️ **This may contaminate an earlier release.** The v1.21.0 entry records *"`grep -v -- '-'` … measured to fail outright on **ugrep**, which is a real `grep` on a real machine — this maintainer's"*, which is the same claim with the same likely cause. It is **not** re-measured here and the entry is left standing; it needs checking against `/usr/bin/grep` before it is relied on again. The `sed '/-/d'` filter it justified is harmless either way.

**The shared half of both issues is the reconciliation.** Step 0's guard fires only on **zero** hits, so finding two stamps of three reports two real stamps and proceeds — partial success is indistinguishable from complete success, which is what the step's own opening warning is about. It now states the denominator: every file that *mentions* a framework, minus every file a stamp was found in, with each file in the difference given a disposition out loud (a stamp the matcher missed, or a mention that is not a pin). `LC_ALL=C` on both sorts is load-bearing and not decoration — `comm` compares bytes, a default locale sorts punctuation differently, and the mismatch hands back a **wrong difference** with only a stderr warning. Measured here on a dotfile path.

**And a pin that resolves to no version now has an outcome.** A hash, branch name or date is a pin but not a version, so Step 1 cannot list the releases after it. Resolve it with `git describe --tags --contains` where possible; otherwise report `unresolvable pin` explicitly rather than substituting the latest version or treating the framework as un-pinned.

### `audit-context` Step 4 reported three classes of correct reference as defects (closes #54, #55, #56)

All three were filed from adopter runs, all three reproduced here before being touched, and all three now carry seeded cases that fail against the pre-fix checker.

**#54 — no doc-relative rung.** Markdown link semantics *are* doc-relative: a bare `` `backlog.md` `` in `papers/one/CLAUDE.md` means the file next to it. The ladder went repo-root → tree-suffix → runtime → sibling, with no rung for it, so a correct reference either missed rung 1 outright or was downgraded to a **COLLISION** against a same-named file elsewhere. The collision path is the damaging one: it is reported as a defect requiring a decision when there is nothing to decide. On one adopter repo, **42 of 102 findings — 41% — were this**. Added as rung 1b, above rung 2 or the collision fires first, and enumerated rather than silent so a reader can see how much of a tree resolves that way.

**#55 — the link label extracted as a reference.** In ``[`writing-guide.md`](templates/writing-guide.md)`` the URL is the reference and the label is presentation. Extracting the label manufactures a phantom collision, so *the better a document follows this framework's own recommended link style, the more phantom findings it generates* — and the pressure is to stop backticking link text, which makes the docs worse. Labels are now masked with offsets preserved, so the span-scoped placeholder arithmetic is untouched, and the URL is extracted in the label's place.

**Masking alone would have been a silent loss, and that is the part worth recording.** Before the fix a broken link URL was covered *by accident*: the label named the same missing file and was reported UNRESOLVED. Masking the label without extracting the URL would have removed that coverage while looking like a pure noise reduction. Seeded as `T23`.

**#56 — a template placeholder could not be marked in a repo that also ships instances.** The stale-marker test was `(root / frag).exists() or _suffix_matches(...)`. The suffix arm meant that in a repo shipping `templates/CLAUDE.md` *and* `papers/*/CLAUDE.md`, a placeholder on the template's `` `backlog.md` `` had no correct move — **marked reported STALE, unmarked reported COLLISION**, both findings, no defect, re-triaged on every audit, which is the exact cost the placeholder marker was created to remove. Three references were left knowingly unfixed on that adopter for this reason. Narrowed to **rung 1 only**: a marker whose path resolves *as written* is unambiguously mislabelled; one that merely shares a suffix with some file elsewhere is not evidence of mislabelling at all, and the suffix rung was built to *resolve references*, not to *adjudicate intent*. The rung-4 arm from #73 is unchanged.

**Five seeded cases, and four are load-bearing.** `T23`, `N23`, `N24` and `N25` each fail against the pre-fix checker — measured by running the fixture against `HEAD`'s `refcheck.py`. `T24` (a broken path *outside* the brackets on a line that also carries a link) passes in both states **by design**: it is a control against the masking over-reaching, not a regression test, and the fixture says so at the case rather than leaving it to look load-bearing. `N23`'s first draft was **inert** — with only one `writing-guide.md` in the tree the extracted label resolved at rung 2 and the case passed unfixed; it needed the twin, and the build script now records why.

### The hypothesis log said "not at end of session"; `review-changes` routed the entry to the end-of-session skill (closes #89)

`templates/hypothesis-log.md`: *"Write it at the moment the claim is made, not at end-of-session."* `templates/review-changes.md`: *"`curate` is where one gets written."* `curate`'s own frontmatter: *"End-of-session curation."* All three could not hold, and both sentences had been adopted verbatim into a second repo, so the contradiction travelled.

v1.25.0's rationale is that reconstructing the alternatives and the refutation criterion hours later loses exactly the part worth keeping — routing the entry to `curate` reinstates the delay the bullet was written to remove. The lens stays **report-only**, which was already correct and for a good reason: a reviewer of a diff is not placed to supply a Method or a Revisit trigger. What changed is where it points: the entry is written by the author at the time of the claim.

**The first draft of this fix reproduced the defect it was fixing.** It said `/curate` is "the backstop: it sweeps for claims that never got an entry" — and `curate` does no such thing. Step 7 scans an existing log's `## Open` entries for due dates and staleness; nothing anywhere sweeps the session for a claim that should have had an entry and doesn't. That is a normative pointer to behaviour that does not exist, which is #89's own shape, introduced in the sentence closing #89. It now says what Step 7 actually does, and says plainly that writing the entry at claim time is the only thing that catches the gap.

### Two shipped steps measured the same file in different units and disagreed (closes #48)

`audit-context` Step 1 counted **lines** and flagged this repo's project file at 173 lines, *73% over*. `curate` sub-step 8 counted **characters** and found the same file *comfortably under* at 24,633. Neither was wrong about its own number; they cannot both be right about the file.

A markdown source line has no length limit, so a line count says nothing about load cost — **142 characters per line**, measured 2026-08-12 on this framework's own project file, which is prose and wide table rows rather than code. (Re-measured 2026-08-26 for this entry: 179 lines / 28,915 characters / 162 per line. The pair in #48 is a correct historical measurement and the shipped template now dates it rather than asserting it in the present tense.) The character threshold is also the one tied to something real, Claude Code's own performance warning, where ~100 lines is a heuristic with no stated derivation. And the weaker instrument was driving the more expensive action: `curate` runs every session and reports clean, `audit-context` runs monthly and proposes restructuring work.

Step 1 now measures characters for the project file and cites the same 35k/40k numbers `curate` uses. **The memory index deliberately keeps its line heuristic** — an index is a list, so a line is a unit of content there in a way it is not for prose — and no character threshold is invented for it, because none has been derived. It reports both numbers and says which one it acted on. Same defect v1.25.0 removed from the gotcha-log entry-size rule, one artifact over.

### The project-file template implemented the Before-committing moment nowhere, and named none of the five skills (closes #68)

`docs/GUIDE.md` prescribes an eight-row documentation rhythm. `templates/project-file.md` — the artifact an adopter copies to become `CLAUDE.md`, and the only one loaded into every session — carried a row for three of those moments, described the *activity* in each, and named **zero** of the five shipped skills. `grep -o "curate\|audit-context\|update-drift\|review-changes\|release" templates/project-file.md` returned one hit, and it was the word *released* inside "behind the latest released version".

So the pre-commit review fired only in repos where someone hand-wrote a trigger row the framework never told them to write. That gap is survivable for `curate` and `audit-context`, which a user types at a moment they already recognise. **Pre-commit review has no such felt moment** — the agent is mid-flow and about to commit, which is exactly when nothing prompts either party.

Added: a **Before committing** row naming `/review-changes`, a **Periodic** row naming `/audit-context` and `/release`, plus `/curate` on the end-of-session row and `/update-drift` on the drift row. All five skills are now named, and the table stays at **8 rows** — `docs/GUIDE.md` tells adopters to group once a Before-You-Start table exceeds ~8, so the monthly and release moments share one row rather than breaking the guide's own budget in the file it ships as the default.

**Tool-agnostic, which the first draft was not.** `/name` is the Claude Code form; `templates/README.md` and `docs/GUIDE.md` both pair every skill with "paste the template as a prompt" for tools without skills, and the first draft shipped the Claude Code half alone — four instructions to invoke commands a Codex, Cursor, Windsurf, Copilot or Aider adopter does not have, in a file whose own SAVE AS comment lists all six tools. One comment above the table now carries the fallback and the delete-if-you-did-not-adopt-it rule for every row, instead of repeating either per row.

### Review round 2: four lenses found eleven defects a green suite did not, and five were created by round 1's own fixes

The base rate held. `bash tests/lint/run.sh` was 9/9 and every fixture was green at the moment the lenses started; none of the below came from the suite.

**Created by the fixes in this very entry:**

1. **Label-masking broke all three span-scoped skips** (`refcheck.py`). `covered` is built by running `PATH_RE` over the inside of a `~~struck~~` or `**Deleted**:` span. Masking the link label removed the only backticked token from such a span, so `~~[`old.py`](src/old.py)~~ was removed` stopped being suppressed and **a deliberate retirement was reported as a break**. That is v1.15.0's line-scoped-skip defect running in the opposite direction. Measured against `HEAD`, both directions. A placeholder on a link was worse: the same run excused the path *and* reported `PLACEHOLDER MARKER COVERS NO PATH` for the marker excusing it — self-contradictory output. Fixed by one `_candidates()` extractor that the skip collectors, the placeholder arithmetic and the rung ladder all share, because they must agree on what a candidate *is*. Seeded as `N26`, `N27`, `N28`, `N28b`.
2. `**Deleted**:` **never knew the link form at all** — `DELETED_RE` required a backtick immediately after the colon. Pre-existing, exposed by (1), fixed with it.
3. **The loosening was bigger than its compensating check, and unmeasured.** Five broken-link shapes where the label had been the only coverage went from **5 findings to 1** — an anchor-only target, an external URL, a directory, and `out/report.pdf`. The `.pdf` is the sharp one: an extension outside the whitelist, on a file that does not exist, appears in neither the findings nor the `EXTENSIONS IN TREE NOT EXTRACTED` trailer, because that trailer only names extensions the tree actually holds. A silent skip arriving *through* the whitelist rather than around it — the class `#45` exists to prevent. A declined link URL is now listed under `LINK URLs NOT CHECKED` with its reason. Seeded as `T25`.
4. **`ctl_check` passed vacuously on an empty spec.** `ablate`'s guard tests only the `ctl:` prefix, so a bare `ctl:` — one typo — yields an empty spec, iterates zero controls and returns success. Measured: `A22` with `ctl:` instead of `ctl:c00` **passed under full silencing**. Absence satisfying an assertion, inside the mechanism built to stop absence satisfying assertions.
5. **A whole paragraph of `update-drift` guidance was deleted** by an index-slice edit and reported nowhere — the one telling adopters to check the templates directory, where a stamp releases habitually miss lives. The `+2,545` net figure hid it. Restored.

**Pre-existing, found while checking the above:**

6. The `update-drift` reconciliation used `sort` on one side and `sort -u` on the other. With overlapping operands — a project file *inside* the template dir, or `CLAUDE.md .` — the left side lists a file twice and `comm -23` reports **a correctly stamped file as unstamped**. Measured. Both sides are `sort -u` now; it is a set difference.
7. That same block printed only the difference, while the prose beneath said to report both counts. With mistyped operands both sides come out empty and `comm` prints nothing at rc 0 — indistinguishable from a clean reconciliation, which is the section's own failure one layer up. The counts and an explicit `EMPTY` warning are now part of the command, not an instruction to the reader.
8. It also wrote to fixed `/tmp` paths (collision between concurrent runs; a same-owner symlink is followed even under `fs.protected_symlinks`) and would abort under `set -eo pipefail` *after* truncating the stamped list. `mktemp` with a trap, and `|| :` on each grep.
9. **`#48` was closed on three artifacts and left four contradicting it.** `docs/GUIDE.md` still listed "over 150 lines" as the split signal, `docs/guide/02-the-layers.md` said "keep it under ~100 lines" in both its prose and its layer diagram, `docs/guide/04-the-rhythm.md` had a 150-line trigger row, and `docs/the-auto-loading-cliff.md` called ~100 lines a practical ceiling. An issue about a unit disagreement that fixes it in two places and leaves four is not closed. All four now state the character budget. *(`templates/RUNBOOK.md`'s ~150-line note is deliberately untouched — it is about any document's navigability, not the auto-loaded budget.)*
10. **`wc -c` counts bytes, not characters** — 29,479 against 28,915 on this repo's own project file. `curate` sub-step 8 already carried that caveat; the new `audit-context` text dropped it while claiming to use the same two numbers. Restored, with the direction of the error stated: budgeting in bytes errs safe.
11. The `refcheck.py` module docstring still said **"Only backticked paths are extracted"** — false as of this change, and it is the paragraph telling a reader how to interpret an empty report.

Plus four wrong numbers and a wrong release heading in this entry's own first draft, listed here because the count is the argument: "three weeks earlier" (it was the same day), "each row says where the skill comes from" (one row did), "cut roughly in half" (44% and 19%), a "seven-moment" rhythm that has eight rows, and a dated `## v1.28.0 (2026-08-26)` heading on an untagged tree where this repo's protocol requires `(candidate, unreleased)` until the release commit. A verification command written *into the fixture README* — `grep -c 'ctl:c00,m02' run.sh`, claimed to return 4 — returns **5**, because the explanatory comment names the spec too; it is anchored now.

### Review round 3: three blockers, and the sharpest one is that two of the three refcheck fixes had not shipped

A second adversarial pass, run against the tree round 2 produced.

**B1 — `#54`, `#55` and `#56` were fixed only in the oracle, not in the normative surface.** All three arrived from adopter runs of the **skill**, and all three fixes landed in `tests/fixtures/reference-integrity/refcheck.py` — whose own header says *"The skill text is normative; this is one faithful reading of it. **If they disagree, the skill is right and this file is the bug**"*, and *"the installer ships only SKILL.md, so the script never reaches an adopter repo."* `git diff -- templates/audit-context.md | grep -c "rung\|doc-relative\|link"` returned **0**: Step 4's ladder still had four rungs and no doc-relative one, no link-label rule, and a stale test that still said "does resolve means at *any* rung". The entry announced three adopter-facing fixes and nothing an adopter installs had changed. Step 4 now carries rung 1b, the label-versus-URL rule with its never-drop clause, and the rung-1-only narrowing, in both the template and the reference install — and the sensitivity enumeration lists the new cases rather than the pre-#54 set.

**B2 — the ugrep measurement was an artifact of the reviewing agent's own tooling.** Detailed above. `type grep` was the check nobody ran.

**B3 — "structurally immune" was refuted by the experiment #90 asked for.** Detailed above; `N12` was the case, and it now carries a positive needle.

**Warnings, all fixed:**

- **`templates/project-file.md` added five permanent broken references to the artifact loaded every session.** The new rows name `templates/*.md`, which exist in the *framework* repo and not in an adopter's. Measured on a synthetic adopter tree with this repo's own checker: 6 findings → **11**. That is the `#45` class — a template naming a file outside the adopter's repo — added unmarked, in the same commit as `#56`, which is about that class. Marked now, and back to the pre-existing 6. The explanatory comment then tripped the checker itself by writing the marker bare in prose, so it names it in backticks; the mask exempts a code span, and the comment says why.
- **`c00` alone left five ablations vacuous against a *truncation* mutant.** `c00` must sit in the first seeded file — `A10` removes the per-file state reset, so an open fence legitimately blanks every later file — and that same placement makes it blind to any death sparing file 1. A second control `z99` now sits in the **last** file, so "still alive" means alive at both ends. `A10` keeps `ctl:c00` alone, because losing `z99` there *is* the guard working; that asymmetry is the honest shape, and no single control covers every mutation. Reconciliation moves to `ran 32 of 48`. *(`z99` is verified enforced — `A10` failed on it before being scoped. The full truncation-mutant re-measurement was not completed inside this session's time budget and is not claimed.)*
- **The reconciliation was file-scoped and could not see #72's own worked example.** One `CLAUDE.md` pinning two frameworks, one by hash and one by tag: the file counts as "stamped" because the *other* framework matched, so the missing pin never reaches the difference. Measured on exactly that shape. The unit is now `(file, framework)`, which surfaces `CLAUDE.md:agent-ready-alpha` where the file-scoped version reported clean.
- **`LINK_RE` misdiagnosed root-relative links and dropped five shapes silently.** `/docs/GUIDE.md` reported *"extension outside the whitelist: .md"* — and `.md` **is** whitelisted; the rejection is the leading slash, and root-relative is the standard GitHub form. It is now declined with the real reason. Nested brackets, a `]` in the label, parens in the URL, angle-bracket URLs and reference-style links drop **both** label and URL, so the reference vanishes entirely; they are counted now. The section header's absolute — *"stated, **never dropped**"* — was false and is now *"every URL `LINK_RE` matched, plus a count of those it could not"*. Seeded as `T26`, `T27`.
- **`/curate` Step 7 does not exist** — the hypothesis-log surface is Step 0 sub-step 7. The behavioural claim was right; the pointer sent the reader to the gotcha-log review.
- **`LC_ALL=C` on `comm` as well as the sorts.** `comm` compares bytes in the implementation measured here (uutils 0.8.0), but GNU `comm` collates by locale when the locale is "hard" — in which case C-sorted input under a UTF-8 locale is the exact failure the bullet warns about, *caused by the recipe*. GNU `comm` was not available to test, and the template says so.

### Size ratchet: +11,951 bytes across four adopter-facing templates, recorded per rule 8

| file | change | what it bought |
|---|---|---|
| `templates/update-drift.md` | 9,096 → 14,699 (**+5,603**) | a second matcher, the pair-scoped reconciliation with its five measured details, the restored templates-dir paragraph, the unresolvable-pin outcome (#88, #72) |
| `templates/audit-context.md` | 33,619 → 38,037 (**+4,418**) | the character budget and its derivation (#48), **and rung 1b, the link-label rule and the rung-1-only stale test — the #54/#55/#56 fixes that round 3 found had never reached the normative surface at all** |
| `templates/project-file.md` | 4,436 → 5,994 (**+1,558**) | three rhythm rows, five skill names, the tool-agnostic fallback, and the placeholder markers that stop it shipping five broken references (#68) |
| `templates/review-changes.md` | 29,163 → 29,535 (**+372**) | the hypothesis-timing correction (#89) |

**The ratchet fired three times and moved the text every time, in both directions, which is the argument for having it.** Round 1's drafts were cut 44% and 19% purely because the check went red. Rounds 2 and 3 then *added* net bytes to three of the four — a restored paragraph, nine measured justifications, a caveat, a tool-agnostic fallback, four placeholder markers, and an entire ported ruleset. Every one of those is something the first firing had helped hide, because the reflex response to a size gate is to cut prose rather than to ask which prose was load-bearing. `audit-context` is now the largest adopter-facing template at 38k; that is a real cost and it is recorded here rather than absorbed, because the alternative was three fixes that shipped in a file adopters never receive.

## v1.27.0 (2026-08-26)

### Skill arguments are substituted into the skill body, so `$0` in an embedded awk program was delivered as an argument word (closes #77)

Invoking `/review-changes <args>` delivered `isdelim(worktree)` where the file on disk says `isdelim($0)` — `worktree` being the first word of the argument string. In `review-changes` Step 1.5 the consequence is silence: the program examines a constant, enters no table, and prints exactly what a clean run prints. In `curate` Step 0 sub-step 5 it is worse, because that runner **executes** what it extracts: with `intbl` never set, a table cell's escaped pipes are never un-escaped and the command runs mangled.

**Every fixture extracts the program from the template and runs it directly**, so nothing exercised the invocation path and the suite stayed green while the delivered artifact was broken.

**The substitution grammar, measured** — `/review-changes worktree probe alpha`, six probe forms on separate lines in the skill body:

| written in the body | delivered | substituted? |
|---|---|---|
| `$0` | `worktree` | **yes** — first argument word |
| `$1` | `probe` | **yes** — second argument word |
| `$(0)` | `$(0)` | no |
| `${0}` | `${0}` | no |
| `$@` | `$@` | no |
| `\$0` | `$0` | no — the backslash escapes it |

**The fix is `$(0)`, and the reason it beats `\$0` is the second path.** Both survive substitution, but the fixtures extract the program and run it with no substitution at all — where `\$0` is not valid awk. `$(0)` is correct on **both** paths: it is `$` applied to the expression `(0)`, measured equivalent to `$0` on **mawk 1.3.4** and **busybox awk**. *gawk was not available on this machine, so that is two awks, not three.*

Applied to all occurrences in `templates/curate.md`, `templates/review-changes.md` and both reference installs, with a short comment at each program saying why — the full measurement lives here rather than in the body, because a skill body is paid on every invocation (#46).

**Three things the change surfaced, all worth keeping.**

1. **The fixture caught its own ablation going stale.** `A27-delim-pipe` matched `isdelim($0) && index($0, "|")` as literal text; once the runner changed, the ablation no longer targeted anything — and the harness reported *"the ablation changed nothing; it no longer targets the runner"* rather than passing. A guard that notices it has stopped guarding is the property these ablations were built for. A27 and the `$0` that `A17-table-detect` injects are both updated.
2. **The apostrophe rake, hit again while fixing this.** The first draft of the new comment contained `the fixture's extraction path`; the awk program is single-quoted, so the apostrophe closed it and every claim stopped being extracted — 20 seeded cases failing at once. The file already carries `NB no apostrophe anywhere in this block`, and the v1.26.1 changelog already records the same defect shipping as `Step 1's` inside `${BASE:?…}`. Third occurrence, second one caught by a test rather than by a reader.
3. **What remains unmeasured**: whether a *no-argument* invocation substitutes anything. This entry does not settle it. `memory/gotcha-log.md` claims it was measured clean but names no command, and `memory/MEMORY.md` records it as unmeasured; the contradiction stands, and `$(0)` makes it moot for these two programs rather than resolving it.

~~⚠️ **No new check guards this class.**~~ **Lint rule 9 now does — see below (#86).** It was written after this entry, in the same release, and its first four true positives were the comments *in this fix*.

**PATCH** — a shipped artifact made to survive its own delivery path. ⚠️ **Adopter action**: both skills changed. `curate` is user-global — refresh via `scripts/install-global-skills.sh` after the tag. `review-changes` is project-local and must be re-copied by hand. ⚠️ **Corrected below — do not follow this literally if you RE-MAPPED the skill** (rewrote its tiers or paths for your own repo): re-copying destroys the adaptation, and the adopters most likely to need the fix are exactly the ones it would hurt (#94). Grep your copy for the marker strings instead — a current `review-changes` contains `isdelim($(0))`, `sub(/\r$/, "")`, `infm` and `nrisk`. Missing markers name the surgical change to apply by hand.

### Rule 8: both templates grow, recorded rather than waived

`templates/curate.md` 46,469 → 46,892 bytes (+423), `templates/review-changes.md` 28,914 → 29,163 (+249) — the `$(0)` forms plus a short comment at each program, and later +2 each for rule 9 (below). The first draft of those comments cost 1,480 bytes and was cut by two thirds after rule 8 fired: the measurement belongs in this file, which is read when someone asks why, not in a body that is paid on every invocation.

**The `+414` in the first draft of this entry was wrong** — measured `git show v1.26.1:templates/curate.md | wc -c` against the file, the `$(0)` change alone was **+421**. The `review-changes` figure was right. A hand-carried number in a changelog has no instrument behind it; this one was off by seven for a day.


### Lint rule 9: a bare `$0`–`$9` in a skill body is an argument word, and now fails the build (closes #86)

The entry above ends by saying nothing stops the next edit reintroducing a bare `$0`. Something does now.

**Why no existing rule could see #77.** Rule 6 compares `templates/<name>.md` against `.claude/skills/<name>/SKILL.md` — both carried the same bare `$0`, so they agreed. No fixture puts the substitution on the path. `grep -l 'curate\.md\|review-changes\.md' tests/fixtures/*/run.sh` returns two — `verify-runner`, which *extracts* curate's awk program from `templates/curate.md` (line 19) and runs it **directly**, and `size-ratchet`, whose only hit is a comment naming the file. The other five are not fixtures *of* a skill body; they name `SKILL.md` freely as test data, so the grep above — scoped to the two template filenames — is the measurement, not a claim that the word never appears. And the substitution happens *between the file and the model* — a boundary nothing inside the repo executes across, so no runtime check here reaches it. A lexical rule is not a second-best instrument; on the evidence available it is the only one.

**The rule.** In a skill body, `$` followed by a single digit fails unless it is written `$(N)`, `${N}`, or escaped `\$N`. Implemented in `tests/lint/dollar-digit.sh`; fixture at `tests/fixtures/dollar-digit/` (13 positives, 12 negatives, 7 structural, 5 truth-table cases, 10 ablations).

**The safe form is context-dependent, and the first draft of the error message got that wrong.** It offered all three interchangeably. Measured (mawk 1.3.4, bash 5), each is correct in exactly one place:

| written | in an awk program | in a shell snippet |
|---|---|---|
| `$(N)` | correct | `$(1)` runs `1` as a command — empty output, **rc 0, silent** |
| `${N}` | **syntax error, rc 2** | correct |
| `\$N` | **syntax error, rc 2** | a literal `$1`, not the parameter |

The message now reads *"`$(N)` in awk, `${N}` in shell, `\$N` in prose"*, and five fixture cases re-measure the table on every run so it cannot rot. The shell cell is the #41 shape — a wrong remedy that fails silently at rc 0. It also removes a contradiction the first draft created with `templates/curate.md`, which already said `$(0)` is the *only* form correct on both the delivery path and the extraction path.

**Scope is derived, not listed.** A skill body is any `templates/**/*.md` carrying a `SAVE AS: … .claude/skills/` marker — rule 3's own predicate — or any `.claude/skills/**/SKILL.md`. 11 bodies today. **The recursion is a fix, not a flourish**: the first draft used a maxdepth-1 glob while claiming "a new skill cannot escape by being new", and `templates/skills/new.md` with a valid marker escaped it — the change asserted and contradicted itself in one commit. `tests/**` is deliberately out of scope (bash runs those directly, so nothing is substituted), and `templates/physics-tests/` is excluded by the `SAVE AS` predicate — *not* by depth, which is what the first draft's prose claimed while the glob did the work.

**No prose exemption, and the evidence for that is this repo on the day the rule was written.** The only bare `$N` left anywhere in a skill body were the **four comment blocks explaining #77** — eight reported lines — so the warning against `$0` was itself delivered as *"`$(0)`, never `worktree`"*, destroyed exactly where it was meant to be read. Those are the rule's first true positives, fixed here with `\$0` (+2 bytes per template, which is why rule 8 fired again).

**All eight sat inside a fenced ```` ```bash ```` block, as `#` comment lines — and that shape is now the fixture's first case.** It was not the first draft's: that seeded bare lines with no fence and no comments, so mutants adding either exemption passed the entire suite while silently un-fixing #77. Two ablations now *add* each exemption and require the real-shape positive to go quiet.

⚠️ **What this rule does NOT establish.** Whether the substituter skips fenced blocks or code spans is **unmeasured** — the measurement in the entry above used six probe lines and did not vary that. Requiring the escaped form everywhere is chosen precisely so the rule does not depend on the answer and cannot rot if it changes. Equally, the fixture inherits #77's blind spot: it cannot substitute anything either, so it tests the lexical rule and nothing about delivery.

**Three defects in this change were found by review, not by the author, and all three are the repo's own recurring shapes.**

1. **The coverage line counted files *listed*, not files *scanned*.** awk ran inside `< <(…)`, which discards its exit status, so a stubbed `awk` on PATH — or a `chmod 000` reference install — produced zero hits, printed `4 skill body(ies) scanned`, and exited 0 with eight live `$0` in the tree. Rules 6 and 7 both exit non-zero under the same broken PATH; rule 9 was the one that went green. It now captures awk's status, refuses an unreadable candidate, and reports the *scanned* count. **This is the exact confusion the line was written to prevent, reintroduced in the check written to prevent its sibling.**
2. **`ablate`'s CLEAN branch was satisfied by absence**, and did not assert the coverage line — so a completely dead checker PASSED two of the five ablations. Measured against a neutered scan loop. That is the "a negative cannot detect a dead harness" lesson `tests/lint/README.md` already records for rule 6, re-learned one fixture later.
3. **A needle collision, while fixing (2).** The new readability ablation asserted the absence of the word `bare` — which appears in the coverage line `scanned for a bare $0-$9`. At least the sixth needle collision recorded in this repo — v1.26.1 alone logs five (T19/T4, `process.env`/N15, N20's decoys, T9, T4 again). Counted rather than asserted, because the first draft of this line said "third" and the changelog two hundred lines below already said five.

**A second review round found two more, both created by the fixes above — which is this repo's documented base rate landing on schedule.**

4. **`find`'s exit status and stderr were discarded by the pipe to `sort`.** Fixing awk's per-file status left the *reach of the sweep* unmeasured one layer out: a `chmod 000` subdirectory under `templates/` makes `find` skip it, warn, and exit 1, and the readability check added in (1) cannot help — it only ever sees candidates `find` **emitted**. Measured: a locked directory holding a live `$0` scanned green at rc 0. Now both `find`s write to a file, their status and stderr are checked, and `-H` is used so a symlinked `.claude/skills` is descended rather than silently dropped (also measured: rc 0, whole install tree unscanned).
5. **The coverage-line assertion added to `ablate` in (2) closed the wrong half.** It catches a checker that *crashes*, not one that goes *silent* — and silence is the form the rule's own header warns about. Measured: mutating one `printf` to `if (0) printf` failed all 13 positives while **passing six of nine ablations, including every CLEAN-direction one**. Each ablation now co-seeds a **control defect** the mutant must still report; against the same silence-mutant all ten now fail, each naming the reason. `A8`/`A9`/`A10` run outside the helper and carry their own aliveness proof.

⚠️ **`[ "$scanned" -eq "$found" ]` is a cheap structural pin, not a guard, and the comment beside it now says so** — `found` is derived from the list `scanned` iterates, so the two cannot diverge. The real guards against under-scanning are the `find` status check and the per-file awk status. The first draft's comment claimed otherwise.

**Found while writing it, and kept as the entry's sharpest datum**: the rule's own header line in `run.sh` was `echo "[9/9] no bare $0-$9 …"` — double-quoted, so bash expanded `$0` to the script path and `set -u` killed the run on `$9: unbound variable`, printing nothing at all. The check that forbids the defect shipped with the defect in its announcement. It is single-quoted now, with a comment saying why.

**MINOR, and it renumbers the release.** This block was `v1.26.2` — three PATCH entries — until this one landed in it. A new lint rule is a new behavior under the v1.10.1 precedent, and the precedent is two-for-two: rule 7 shipped in **v1.22.0**, rule 8 in **v1.24.0**, both MINOR. The heading is now `v1.27.0`, and the two `see the v1.27.0 changelog entry` pointers inside the skill bodies were updated with it. No adopter action: `tests/` is maintainer infrastructure and is not copied into adopter trees. Adopters who *have* copied the skills should know the class exists; the entry above is what to read.

### The verify-runner fixture's `m01` was a false FAIL on any long `$TMPDIR`, and the hostile length is now permanent (closes #80)

`tests/fixtures/verify-runner/run.sh` reported `FAIL m01 — not reported MALFORMED` on master and on every open branch — but only when `$TMPDIR` was long. Measured, real runs: default `/tmp` → `PASS`; a ~100-char scratch path → `FAIL`. Nothing about the runner differed between them, so "6 fixtures, all green" was true only for a short `$TMPDIR`.

**Mechanism**, measured rather than inferred: the MALFORMED row prints `substr(rest, 1, 60)` of the annotation body; `malformed_is()` greps that printed text for the marker; and the marker sat at the **end** of `touch "$CANARY/m01"`, where `$CANARY` is rooted in `$TMPDIR`. The assertion's subject was therefore positioned by the environment.

| canary length | body length | marker inside first 60 chars |
|---|---|---|
| 26 | 39 | yes |
| 135 | 148 | **no** |

**Two changes, both ablation-confirmed.**

1. **The marker moves to the front**: the annotation now leads with `: m01;`, a no-op that still runs the `touch` if the command is ever wrongly executed — so the *"it was executed"* guard beside it keeps its teeth rather than being quietly disarmed by the fix.
2. **`$WORK` is now created with a deliberately long prefix**, so every run is at least as hostile as the environment that exposed this. This converts an environment accident into a fixed test condition. It is the seeded-true-positives rule applied to a test harness: a condition that only sometimes holds cannot tell a fixed check from a lucky one.

**Ablation**: with the long path kept and the marker moved back to the end, `m01` fails — so the long path is a real hostile condition and the marker position is what carries the fix. The pre-existing `A8-unclosed` ablation still passes, so the assertion remains load-bearing against the runner's own guard.

⚠️ **The macOS case remains unmeasured.** Its default `/var/folders/<2>/<~30>/T/` is ~49 characters and was the motivating prediction; no macOS was available. What ships is a permanent long path here, which covers that length by construction — not a measurement on that platform.

**PATCH** — a test harness made deterministic across environments. No adopter action; the fixture is not copied into adopter trees.
### `docs/verification-rationale.md` gains its first external citation, scoped to the premise only

The three principles were derived from this framework's own artifacts, and every reference under them is internal or cross-repo. [arXiv:2607.12113](https://arxiv.org/abs/2607.12113) (*Toward Trustworthy Autonomous Science: A Two-Year Community Roadmap*, ~25 authors, July 2026) states the same premise from a different field — *"producing a candidate discovery is no longer the hard part, but verifying it is, and this asymmetry now limits autonomous science more than raw model capability"* — and makes the same structural move, elevating trust/verification/reproducibility from cross-cutting concerns to first-class dimensions.

**The scope limit ships with the citation, in the document itself**: it corroborates the *premise*, and says nothing about whether these three principles are the right decomposition, whether they hold outside this repo, or whether any adopter has benefited. Two groups reaching the same problem statement is not evidence that either solved it. Cite it for the premise, not for the method.

Recorded because it is a change in kind: this is the first time an adopter-facing document here points outside the `agent-ready-*` family.

**PATCH** — documentation only, on the v1.10.1 precedent. No adopter action.

## v1.26.1 (2026-08-25)

### `install-global-skills.sh --check` failed daily on a healthy install (closes #49)

`--check` reported an issue and exited **1** whenever a global install matched the **latest release** while the tracked copy had moved past it. On this repo's own machine that is true on any day with an unreleased skill edit — most days during active development — so a correct install failed every time it was checked. The exit code is what a hook or wrapper reads; prose is not available to it, so the machine-readable half has to agree with the human-readable half. Reported by an adopter during v1.24.0 triage. This is the cries-wolf class that v1.15.1 and v1.23.0 each spent a release removing.

| state | verdict | exit |
|---|---|---|
| install != latest release | genuinely stale — act | 1 |
| install == latest release, tree ahead | correct — nothing to do | 0 |

Keyed on `$unreleased`, **not** on `$REFUSED`: `REFUSED` is set only on the install path, so under `--check` it stays 0 and a guard keyed on it could never fire in the mode the defect was reported in. Both blobs must be real before a match is believed — `[ "$relblob" = "$instblob" ]` alone is satisfied by *both* being empty, which would make a skill absent from the tag plus an unhashable install read as healthy.

The summary line does not claim they match the tracked source, because they do not: they match the *release*, and the tracked copy has moved on. Both are healthy; they are not the same statement, and the summary is the line most likely to be the only one read.

**Seeded both directions**: **P19** (`check-at-release-tree-ahead` — RELEASE state, exit 0) and **P20** (`check-install-stale` — STALE state, exit 1), ablation-confirmed. P20 is the seeded true positive that keeps P19 from being a disabled check. Verified on the real machine as well as the fixture: with the tree ahead of `v1.26.0`, `--check` now exits 0 and names the tag it matches.

**PATCH** — a shipped script made to honour a distinction it already documented. No adopter action: `scripts/install-global-skills.sh` is run from a clone, not copied into an adopter tree.

### `curate` sub-step 8 named an agent it had not identified, and its verification ran from the wrong cwd (adopter report, #78)

Reported by an adopter (pinned v1.18.0) who ran the sub-step by hand and then checked its two prescriptions instead of trusting them. Both were shakier than they read.

**It named the re-padding agent without identifying one.** The step said to exempt the file from the formatter "otherwise the pre-commit hook re-pads it on the very next commit". The adopter patched `lint-staged`, then ran a control with the patch removed — and found the hook had never touched the file: `lint-staged` applies a config only to files beneath that config's own directory, and theirs lived in `frontend/`, so the root project file had never been in its reach. The control is the only reason a decorative fix did not ship. An unverified mechanism claim in a normative surface is the class the absolutes-in-descriptions constraint targets, and it named a specific agent that a whole family of adopter layouts does not have. The step now says to identify which agent re-pads before claiming one does.

**Its prescribed check certifies nothing for a common layout.** Prettier resolves its default ignore file relative to the **cwd**, not by walking up from the file. Measured on **3.8.1** (adopter) and reproduced here on **3.9.4**, with a root `.prettierignore` naming the project file:

| run from | command | exit |
|---|---|---|
| repo root | `prettier --check CLAUDE.md` | 0 — ignored |
| repo root | `prettier --check --ignore-path /dev/null CLAUDE.md` | 1 — it does want to re-pad |
| `frontend/` | `prettier --check ../CLAUDE.md` | 1 — the ignore file is never found |

So the prescribed verification passes from the root while the exemption is inert for any invocation starting elsewhere — project file at the root, toolchain in a subdirectory. The step now says to verify from the cwd the formatter actually runs in. *Two versions, measured independently on two machines: this repo has been wrong about prettier from a single-version test before (v1.25.0, refuted by an adopter on 3.8.1), and that is why the second measurement was taken before the wording shipped.*

**And the headline measurement generalises worse than one number suggested — in the adopter's favour.** The step quoted 12,685 chars, 35% of a 36.3k file. A second project measured **21,030 chars — 61% of 34,706**, content-identical after de-padding. The cause is the delimiter rows rather than the cells: one paragraph-length cell widens its whole column and its delimiter row, so the task-triggered pointer index this method prescribes is the idiom hit hardest. The cost and the idiom are correlated by construction, which is worth stating because it predicts *which* project files are worst affected. Both figures now ship, with the mechanism.

Also recorded: the adopter's de-pad script reported 13,676 while `wc -c` reported 13,765 — 89 multi-byte characters, chars versus bytes. That is #48's units problem surfacing inside the very sub-step #48 is about; the step now says to measure in the budget's own units.

Rule 8: `templates/curate.md` grows, baseline re-run with `--update`.

**PATCH** — corrections to a shipped step's prose and its verification command, no new behaviour. ⚠️ **Adopter action**: `curate` is user-global; refresh via `scripts/install-global-skills.sh` after the release tag is pushed and verified.

### `audit-context` Step 4 was blind to whole repositories, and had been saying so in a line that reads as trivia (closes #69)

`refcheck.py`'s extension whitelist decides which paths are extracted *at all*,
and a path that is never extracted cannot be reported, cannot be counted, and
does not reach the skip list either. `qmd` was not on it. So for a Quarto
adopter — whose content layer, whose project-file `Key paths` table and whose
gotcha log are all `.qmd` — Step 4 examined none of the files the repo is made
of and returned a clean result.

**Measured** on the adopter that found it, with a document carrying a
fabricated `reference/does-not-exist-xyz.qmd` beside a real one:

| | findings |
|---|---|
| before | **0** — never extracted |
| after | **1** — reported UNRESOLVED |

Closing the gap produced **no new findings** on that repo's real documents:
every `.qmd` reference there resolves at rung 1. The hole was real and the
damage was nil, and the distinction is worth keeping rather than rounding to
"no harm done" — the next repo's coin can land the other way.

**The instrument had been reporting this on every run.** `EXTENSIONS IN TREE
NOT EXTRACTED` printed `qmd` the whole time. It sits below the findings count,
and a footnote under a zero reads as trivia. That line worked exactly as
designed and was still not enough, which is worth knowing before anyone adds
another one: the narrower question — "is any *extracted* reference broken?" —
had a true answer, and the whole gap lived in the reader's head.

`tests/fixtures/reference-integrity/run.sh` gains two cases. **T16** — a
fabricated `.qmd` must be reported — is the load-bearing one: with the
whitelist change reverted it fails and the harness exits 1, which was run
rather than assumed. **N14** — a resolving `.qmd` must stay silent — is the
failure this widening newly permits, per the fixture's own rule that a
permissive change seeds what it lets through. N14 passes with or without the
fix, because an un-extracted path is trivially not a finding; it is vacuously
true before the change and only carries meaning after it, and is recorded that
way so nobody reads the pair as two independent proofs.

**PATCH** — a shipped checker made to honour a contract it already documented.
`EXT`'s own comment says it is "NOT a closed world", and the unknown-extension
report exists precisely so "a repo whose primary sources are .tf/.ipynb/.kt
cannot be silently un-audited". This is that promise being kept. On the v1.25.1
precedent. **No adopter action**: the fixture is not a template, so nothing
needs re-copying.

*Conflict note, in the v1.26.0 tradition of predicting it here rather than
discovering it on merge: the `review-changes` scope fix carries its own
`v1.26.1` candidate block inserting at this same point. The two changes are
independent; whichever lands second becomes `v1.26.2` and its heading needs
renumbering, nothing more.*

### `refcheck`'s own whitelist admitted the phantom class it exists to exclude (closes #70)

`audit-context` Step 4 warns that a permissive suffix rule turns every dotted identifier into a phantom reference, and the extension whitelist is the defence against it. But several whitelist entries are **filename-shaped rather than extension-shaped**, and the rule matches the tail of any dotted token — so `env` captured `process.env`, which is not a file, was never meant to be one, and can never resolve at any rung.

**Measured**, one line of prose and nothing else (`we read \`process.env\` at startup`):

| | findings |
|---|---|
| before | **1** — `process.env` UNRESOLVED |
| after | **0** |

The fix keeps such a token only when it still looks like a path: it contains a `/`, or it starts with a `.` (`.env.example`). A bare `.env` never matched anyway — `PATH_RE` needs a dot with something before it.

**The cost is stated rather than hidden.** This is a tightening, so the risk is a false negative, and there is one: a bare `settings.env` written with no directory is no longer extracted. **T17** seeds the shape that must survive (`config/missing.env` still reported) so the coverage loss is bounded to the identifier form and not the path form. Only `env` is listed — `example`, `gitignore` and `dockerfile` are the same shape and are deliberately left alone, because no collision has been measured for them and tightening on argument rather than evidence is how a check loses sensitivity nobody notices.

**Two call sites, and the fixture initially could not tell them apart.** The predicate has to run both where findings are emitted and where the placeholder marker's *eligible* list is built. Patching only the first passed every seeded case — so the second was untested, which is the cross-step-contract shape. **T18/N16** closes it: a marker after an identifier must reach *past* it to the real broken path beside it. Ablated to the findings-loop-only patch, N16 now fails twice — once as a finding that should not be, once as a path missing from the counted skip section.

Ablation confirms both directions: neutering the predicate fails **N15** and exits 1; the fixture was not passing vacuously.

`templates/audit-context.md` gains the rule, because **the prose is the spec** — an adopter implementing Step 4 from it would have reproduced the bug. Rule 8: +689 bytes, recorded here and the baseline re-run with `--update`.

**PATCH** — a shipped checker made to honour a contract it already documented, on the `v1.25.1` precedent. Adopters using `audit-context` should re-copy `templates/audit-context.md`; it is user-global, so refresh via `scripts/install-global-skills.sh` after the release tag is pushed and verified.

### The stale-marker check was local-only, so a marker on a sibling-repo path was excused forever (closes #73)

`audit-context` Step 4 reports a marker on a path that *does* resolve as a **stale marker** — the guard against the failure the placeholder skip newly permits. Both arms of that test were **local**: rung 1 (as written) and rung 2 (suffix in the working tree). Rung 4, the sibling-repo walk, was never consulted.

So a marker on a path that lives in a sibling repo was not a stale marker, not a finding, and not resolvable. It landed in `SKIPPED as declared-placeholder` and **left the checked set permanently** — if that sibling file later moved or was deleted, nothing would report it. The blind spot sat exactly where the convention gets used most: cross-repo references are the population most likely to be marked, because they are the ones that legitimately do not resolve locally.

The **class** was found in an adopter audit (2026-08-17) over 34 marker-form paths. *An earlier draft of this entry said the fix catches the mislabel that motivated it. A non-author review checked, and it does not:* that instance was qualified by hand in the same session that filed #73, so it resolves on `master` today and the new arm never sees it. What the arm does fire on is **17 other paths of the same shape** in that repo, plus the *narration* of the original mislabel. The claim as first written was checkable and false, which is why it is corrected here rather than softened.

The fix runs rung 4 for marked paths against **every reachable sibling**, not only prose-named ones — a marked reference typically does not name its repo, which is why the normal rung-4 gate could never fire on it. The finding names the rung and the remedy: qualify the reference instead, because a qualified reference is checked on every run and a marker is never checked again.

**Sensitivity, and a positive that had to be rewritten.** T19 seeds the sibling-resolving marker; N17 holds the other direction. The first T19 asserted only that the path appeared in findings — and it **passed with the fix reverted**, because the marker then failed to attach and the path was reported `UNRESOLVED`: a finding, for the wrong reason. Caught by ablation, not by review. The needle now asserts the reason string, and ablating the rung-4 arm fails T19 and exits 1. A positive that cannot distinguish *why* it fired is not a test.

### A pre-existing per-reference re-walk made Step 4 close to unusable on a large memory tree

Caching the sibling listings was written to pay for the new arm and turned out to be the larger user-visible change. Rung 4 had been re-walking every sibling tree for **every reference**. Measured by a non-author reviewer on real repositories: **adopter A, 19.7s → 7.8s** (24 docs, 38 siblings), and **adopter B, from over four minutes — killed, not completed — to 5.8s** (100 docs). The cache is lazy, so a repo with no rung-4 traffic pays nothing for it.

It is keyed on the **path**, not the repository name. A name-keyed cache silently drops one of any two siblings sharing a basename, and `sorted(set(...))` breaks the tie in set-iteration order — hash order, randomized per process. The checker's findings then **varied between two runs of the same command**: the reviewer reproduced eight seeds giving two different verdicts on identical input. An oracle that is not reproducible is worse than the gap it closes. No such collision exists on this machine today; it is one `git init` away, and it fails silently in both directions.

### `templates/audit-context.md` said the placeholder marker is line-scoped; it is span-scoped

One sentence in Step 4 described the marker as **line-scoped**, two paragraphs above another sentence calling it **span-scoped**, and against a shipped implementation that is span-scoped. Line-scoping was the first draft and it relabelled a co-located genuine break as intentional — the defect seeded as T15. The normative surface carried the refuted version; corrected in both copies.

### The reference-integrity fixture was never hermetic, and the leak source was itself

Found by the same review, and it is **not about this PR**. `WORK="$(mktemp -d)"` puts the fixture root at `/tmp/tmp.X/repo`, so `root.parent.parent` is `/tmp` — every git repository sitting in the system temp directory became a sibling. `run.sh`'s trap does not fire on SIGKILL or a CI timeout, so an interrupted run leaves a fixture behind and **the next run adopts it**.

Consequences, both measured rather than argued: with one leftover fixture present, **T19 failed on 1 seed in 8** — same command, same disk, same code. And a newly written negative (N18) **passed for that reason alone**, because a stray fixture supplied a second repo named `docs`; it was caught only because a single-doc run disagreed with the suite run.

So every number this fixture has ever produced was a function of what else was in `/tmp`. `refcheck.py` gains `--sibling-root` — six lines; `check()` had always accepted `sibling_roots` and nothing could pass them — and `run.sh` pins the search to `$WORK`. Independent of everything else here and worth landing on its own.

### Round 4: the widened arm fired on this method's own canonical paths, so it is narrowed

A fourth review, run against a real 30-repo estate rather than the fixture, found the arm produced **false findings on the files this framework instructs every adopter to create**. Marking `memory/gotcha-log.md` before writing it — exactly what the placeholder convention is for — reported *"resolves in 27 places"*; `docs/RUNBOOK.md` reported 8. On `master` both are silently and correctly excused. That is a **regression**, and it is the re-triage cost the placeholder skip exists to remove, landing on the method's own canonical paths.

The cause was a rule that read plausibly and was never measured: *"a qualified path carries its own evidence, so it may be matched against any reachable sibling."* Measured on that estate, **544** qualified relative paths occur in more than one neighbouring repo. The bare-basename half of the same rule got a 207-path measurement in round 3; the qualified half sat beside it unmeasured for two rounds and shipped as a plain assertion.

**Now every candidate sibling must be named in prose, qualified or not.** Seeded as **N22**, which fails when the exemption is restored.

⚠️ **This narrows what #73 delivers, and the entry above overstated it.** A marked cross-repo reference whose prose does *not* name the repo — the population #73 was filed for — is still never checked. What the arm now catches is the case where a marker and a naming coexist. Naming the repo remains the remedy and the step says so, but nothing detects the omission. That belongs with #76's *intent is unreadable* family rather than being claimed as fixed here.

**Known debt, recorded rather than left to be discovered.** The same review found that four of round 3's code fixes are real but **unarmed** — ablating each leaves the suite green, because the fixture has no probe for a duplicate-named sibling pair, an unnamed head-strip, a tie-broken sort, or a self-nesting sibling. It also found that round 3's sort fix **disarmed D1**, the case round 2 added: two defended behaviours now share one test, which passes if either is present. And two more needle collisions (T9's `main.py`, T4's `scripts/deploy_thing.sh` appearing in three seeded findings), bringing the count in this branch to five. None of these is a shipping defect; all are test-coverage debt on a fixture whose whole purpose is sensitivity, and they are listed here so the next session does not have to rediscover them.

### Round 3: the fix for the nondeterminism was half a fix, and two more defects were the same bug one function lower

A second non-author review — this one a subagent, run after the first reviewer's cases landed — found the suite genuinely alive (all five prescribed ablations armed) and then found three blockers anyway.

**The name-versus-path bug survived eleven lines below its own fix.** `_sibling_hit` deduplicated on `s.name`, so two distinct repositories sharing a basename collapsed to one entry, `len(uniq)` stayed 1, and the AMBIGUOUS branch never fired — the finding named one repo and told the author to qualify against it. That refutes this step's own sentence, *"the finding names a repo and a file … that sentence has to be true."* Deterministically wrong, which is why the hash-seed case could not see it.

**And the order was never fixed, only the listing.** `sorted(set(siblings), key=lambda p: p.name)` is stable, so same-named siblings kept hash order and the *unmarked* rung-4 loop — which every ordinary reference goes through — broke its tie nondeterministically: 4 of 8 seeds each way. The entry above claimed this was fixed. It was fixed for the arm this change added and for nothing else. Now sorted on the full path.

**The qualified-path exemption reintroduced the failure it was written to prevent.** Letting a qualified path match any reachable sibling also let the head-strip run unnamed, so `docs/ARCHITECTURE.md` resolved inside a neighbour called `docs` — rung 4's own *a reference may not mark itself* rule, violated by the paragraph fixing a different violation, ~55 lines from the bullet stating it. Two drafts got it wrong in opposite directions: the exemption, and then gating the whole sibling on naming, which killed the actual #73 case. The gate belongs on the **head-strip**, not on the sibling: an unnamed sibling is searched with the whole fragment only.

**Third vacuous case, same lesson as the first two.** N20 asserted a marked runtime-state path appears in a counted section, by grepping a union of two sections for a bare path — and `build.sh` wrote that same path twice more, unmarked, where it resolves at rung 3. Deleting the marked entry entirely failed nothing. It now has its own path and the assertion is scoped to the section and the reason. That is three needle collisions in one change: T19/T4, `process.env`/N15, and this.

**Also:** the unmarked arm double-counted one file as `COLLISION (2 matches)` when a sibling nested a directory repeating its own name — a count inside a finding message is a measurement. And hoisting `named` out of the reference loop cost a measured **5.69s against 0.11s** on 60k lines with 38 siblings and no references, in the change whose headline is a speed-up; it is lazy again.

### What the non-author review changed, recorded because the first draft shipped none of it

An independent review agent reviewed this by running it against the repository the class was found in, and returned six defects. Three were blockers: the nondeterministic cache above; rung 4 running **before** rung 3 in the marked arm, which the same file forbids two hundred lines below (marking a runtime-state path flipped its provenance to another repo); and an unrestricted sibling search that told one adopter to qualify its own `principes.md` against an unrelated repo — a confident wrong answer, produced live, on real data.

⚠️ **And one the author had asked about and got the direction wrong on.** T19 reused `scripts/deploy_thing.sh`, which is T4's needle, so T4 became satisfied by T19's finding: a new case turned an existing one **vacuous**, in the same commit whose own T19 had just been rewritten for exactly that weakness. T19 now has its own file. Ablating the prose-naming gate fails T4, T7 and T8 again, matching `master`.

*Then it happened once more, immediately.* Naming `process.env` inside the improved `COVERS NO PATH` message made that string collide with N15's needle and disarm it. The message now names no literal identifier and says why; the example lives in the template prose.

The review also supplied its probes as fixture cases rather than prose: **T21, T22, N18, N19, N20, N21, D1 and E1**. Three are worth naming for their shape. **T21** is the other side of N18's gate — same bare basename living next door, differing only in whether the prose names the neighbour — so that "make N18 pass" cannot be solved by turning the arm off. **N19** asserts the *shape of the wrong answer* (neither single-provenance form, and the path still reported) so it survives whatever wording the ambiguous case gets. **D1** asserts invariance across eight `PYTHONHASHSEED` values, because a single run cannot see the nondeterminism at all, and lives in its own sub-fixture so the collision does not make T4/T9/T19 flake.

On the branch before these fixes: **46 pass, 6 fail**, one intended failure per defect, stable across three runs. After: **51 pass, 0 fail**.

Rule 8: `templates/audit-context.md` +4232 bytes across all entries, recorded here and the baseline re-run with `--update`. The prose grew because three of the review's findings were **spec** defects, not code defects — an adopter implementing Step 4 from the text would have reproduced them.

*The conflict predicted here happened and was resolved by hand on merge, as v1.26.0's note describes — but not the way the prediction assumed. The prediction said whichever landed later would be renumbered to `v1.26.2`; in fact the version heading was **common context, not conflicted**, so the three entries merged into a single unreleased `v1.26.1` candidate. That is the better outcome — all three are PATCH, none has been tagged, and one release note is what an adopter actually wants — but it is worth recording that the predicted resolution and the real one differed. PR #67 is still open with a block at this same point and will merge into this block too, not into a new version.*
### `curate`'s verify runner had the same missing `\r` strip as #52 — but here CRLF corrupts verdicts instead of silencing them (closes #58)

`templates/curate.md`'s canonical verify runner carries the same `isdelim()` as `review-changes` Step 1.5, copied — the two bodies are identical modulo whitespace, layout and the local variable name (`x` here, `t` there) — including the missing `\r` strip that #52 fixed in v1.25.1. *An earlier draft of this line said "character-identical", which is false: the two are formatted differently. An absolute in a description is a measurement.*

In Step 1.5 the failure is **silence**: no table is entered, so nothing is examined. Here it is **corruption**. `intbl` gates the table-cell pipe un-escape; under CRLF the delimiter row never matches, `intbl` is never set, and an escaped-pipe command is still **extracted, counted and executed** — mangled. The disposition becomes whatever the mangled command happens to do.

**Measured** on the runner extracted programmatically from the template (never retyped), inputs differing only by `sed 's/$/\r/'`:

| command in the table cell | LF | CRLF, before |
|---|---|---|
| `echo hello \| grep -c nomatch` | FAIL | **PASS** — false pass, exit 0 |
| `grep -c nomatch FILE \| cat` | PASS | **FAIL** — false failure |
| `test -f /nonexistent && echo PASS \|\| echo FAIL` | FAIL | **ERROR** — silently, no output at all |

The third is the idiom this framework itself teaches, so it is the shape adopters' tables actually carry.

⚠️ *That row's mechanism was stated wrongly, and the wrong version was inherited verbatim from the issue report without being checked — the #60 shape, in the change fixing a different one.* It is **not** a bash syntax error. `\|\|` is an escaped literal, so the fallback is an argument to `echo`, and `&&` short-circuits before `echo` runs: `bash -c 'test -f /nonexistent && echo PASS \|\| echo FAIL'` exits 1 with **empty stdout and empty stderr**. The runner scores it ERROR through the *no-output* rule, printing `(no output — it proved nothing)` and no stderr line — the opposite of the loud failure "syntax error" implies. `templates/curate.md` already described this correctly one file over: *a `\|`-escaped command from a table cell runs with its pipes as literal `echo` arguments, so its fallback branch is dead code.*

⚠️ **The runner's headline guarantee cannot see this class, by construction.** The reconciliation line reads `ran 3 of 3 annotations` under both line endings, because extraction never depended on `intbl` — the annotation never leaves the numerator or the denominator. In the false-pass row the exit status is 0 as well, so nothing in the run signals anything. That assertion catches truncation, which is what it was built for; it is stated here so nobody reads it as covering more.

**Fixed** with #52's one-line rule, placed before anything reads the line, in both copies.

**Seeded as C1–C5.** C1 asserts **equivalence** rather than a needle — a CRLF file must produce the same *output* as its LF twin, dispositions **and** the echoed command string, which is stronger than dispositions alone and catches a left-over `\|` even where the verdict happens to match. A per-row needle would also pass for a file that was never examined; identical output cannot. C2 removes the strip and requires the same input to diverge, so C1 cannot pass vacuously. C3 pins the specific false PASS, the one disposition nothing in the run signals. C5 pins the doubled CR and is the case that fails under `\r$`. ⚠️ **C4 pins CRLF with no final newline — a shape `sed 's/$/\r/'` cannot construct, so C1–C3 cannot reach it — but it is shape coverage, not a guard**: it fails only under the ablation that already fails C1, and is insensitive to the single-versus-doubled-CR change. Recorded as such rather than counted as independent evidence. Ablating the strip from the *template* makes C1 fail and C2 report that it can no longer target the runner.

*Written, and then debugged, on this repo's own rake:* the first draft of the comment contained `#52's`, and the awk program is single-quoted — the apostrophe closed it and broke eight unrelated ablations. Exactly the defect that draft 2 of the `review-changes` scope fix shipped (`Step 1's` inside `${BASE:?…}`), one release earlier, in a different file. The comment now says so and carries no apostrophe.

### Two residual CR shapes, one fixed and one disclosed

An adversarial review found the first fix incomplete in two directions, both measured on the extracted runner.

**A doubled CR was not handled.** `sub(/\r$/, "")` strips one CR; an index blob already holding CRLF and converted again yields `\r\r\n`, and so does applying this fixture's own `sed 's/$/\r/'` idiom to an already-CRLF checkout. On that input the fixed runner reproduced the defect **in full** — base `PASS`, single-CR strip `PASS`, both with `\|` still escaped. Now `\r+$`, measured `FAIL` with the pipe un-escaped. Seeded as **C5**.

⚠️ **A lone CR is NOT fixed, and cannot be by a trailing strip.** awk reads a CR-only file as a single record, so no table is entered, the un-escape never runs, and the result is a false `PASS` at exit 0. `templates/review-changes.md` ships an explicit lone-CR disclosure beside its identical #52 fix; this one shipped none — **in the copy where the residual is worse, because this runner executes the mangled command rather than merely going quiet.** Now disclosed in both copies.

**And one seeded row degraded silently on a supported platform.** Row 2 used `/etc/hostname`, which is absent on macOS by default. Simulated on Linux with a nonexistent path, both forms produce empty stdout and score ERROR, so the row would stop distinguishing anything there while C1–C3 still passed, carried by the other rows. *Not measured on macOS — none was available.*

⚠️ **The first replacement was worse than the problem it fixed.** `false \| cat` writes nothing to stdout, so the no-output rule scores it ERROR on **both** sides: the row went inert on the platform it was measured on, and both CHANGELOG cells claiming PASS/FAIL for it were false. A re-review caught it. The row now uses `grep -c nomatch FILE \| cat` against a file **the fixture creates**, which removes the dependency instead of relocating it. Measured — LF `PASS`, CRLF-unstripped `FAIL`.

Rule 8: `templates/curate.md` **+2152 bytes**, recorded here and the baseline re-run with `--update`. *An earlier version of this line said +1018 — correct at the first commit, never updated when later commits added to the same file. The baseline `.tsv` was updated correctly each time, so rule 8 passed throughout: the ratchet checks the number it stores, not the number written about it.*

**PATCH** — a shipped checker made to honour a contract it already documented, on the `v1.25.1` precedent. ⚠️ **Adopter action required**: this changes an adopter-facing template, so anyone who copied the verify runner must re-copy `templates/curate.md`. It is user-global, so refresh via `scripts/install-global-skills.sh` after the release tag is pushed and verified.
### `review-changes` reported "nothing to review" on a pushed PR branch (closes #64)

Step 1 defined the change set as staged + unstaged + `@{u}`, and Step 1.5's file list unioned the same three. **On a branch that is committed and pushed but not merged, all three are empty** — `@{u}` precisely *because* the upstream exists and is current. The step's literal instruction is then to report "nothing to review" and stop, on a whole PR.

That is the commonest state in which anyone wants a pre-merge review: the PR is open, CI is green, and the question is whether to merge.

The documented fallback could not save it. What the skill actually said was `git log @{u}.. --shortstat 2>/dev/null || echo 'no upstream — count all commits on this branch'`, glossed as *"On a branch with no upstream the third command has nothing to compare against."* That is conditioned on the branch being **un**pushed — the opposite of the failing case, where an upstream exists and is current. (An earlier draft of this entry quoted a fallback that does not appear anywhere in the file. The wording came from the issue report and was shipped without being checked against the source — the inherited-claim defect #60 describes, committed while fixing a different one.)

**Measured on this repo, on the branch that carries this fix, with the working tree clean** (the numbers are for committed work only; `git diff @{u}` is a two-dot diff against the *working tree*, so an uncommitted edit masks the defect and inflates the old column):

| | files reported |
|---|---|
| `git diff --name-only @{u}` (old) | **0** |
| `git diff --name-only "$BASE"...HEAD` (new) | **3** |
| Step 1.5 markdown file list, old | **0** |
| Step 1.5 markdown file list, new | **2** |

The baseline is now the default branch, resolved once in Step 1 and reused by Step 1.5. `origin/HEAD` first, then `origin/main`, `origin/master`, `main`, `master`. If none resolves, the step says the scope could not be established instead of reporting a clean diff. On the default branch itself the baseline falls back to the upstream, since `HEAD...HEAD` is empty.

*An earlier version of this paragraph said `origin/HEAD` is unset in many clones, so the loop is load-bearing rather than defensive.* **That was refuted and the correction had not reached here** — the template already says the measured thing (`git clone`, including `--depth 1`, sets it, as does the first `git fetch` on git ≥2.45; measured on git 2.53.0), while this file still asserted its opposite. The loop covers `git init` + `git remote add` with no fetch, older git, and a remote whose HEAD is unset — narrower than "many clones", and enough to keep it.

Verified across four states: unpushed feature branch, **pushed feature branch** (the defect), the default branch, and a repo with no remote at all.

Reported by an adopter who hit it on a real PR, where following the instruction literally would have returned "nothing to review" on a diff that a widened review then found **4 blockers** in. This repo hit the same defect twice on the same day and worked around it both times without recognising it — the workaround (`master...HEAD`) is what the fix now prescribes.

### Round 3 — #64 was only half fixed, in the place nobody re-read

The fix replaced the `@{u}` term in the *magnitude* block and in Step 1.5. It did not touch the command at the top of Step 1 that produces **the file list the tier table, the Unclassified section and the report header are all computed from**. On the exact #64 state those commands are empty, so a `templates/**` change classified as nothing, the header said `0 files changed`, and the magnitude block one section later said `3`. All four zero-line carve-outs — rename, permission change, binary, submodule — were unobservable, against that same paragraph's own sentence: *a carve-out you cannot observe is not in force*.

**The baseline is now resolved at the top of Step 1, before the tier table**, and every command in the step reads it. That also closes the second blocker: `$BASE` used to be defined only inside *"Otherwise size sets the depth"*, a subsection an agent is told to skip whenever the diff hits a carve-out — so Step 1.5, which "runs at every tier and every magnitude", hard-aborted for exactly the changes most likely to need it.

Three smaller defects fixed in the same pass, each measured:

- **A sentinel is a legal branch name.** `${BASE:-nope}^{commit}` resolved when a branch called `nope` existed, skipping the `BASELINE UNRESOLVED` fallback and firing the guard with *"no commits in this repository"* on a two-commit repo. The sentinel is gone; the check is now an explicit non-empty test.
- **A local branch named `origin/main` outranked the remote-tracking ref.** `rev-parse` resolves `refs/heads/` before `refs/remotes/`, so `^{commit}` validated, no fallback printed, and the review reported a clean tree on a full branch — with only a stderr `ambiguous` warning nothing reads. The candidates are now fully qualified as `refs/remotes/…`.
- **The headline contradicted its own code.** *"The baseline is the default branch, never `@{u}`"* — eleven lines above a line that assigns `@{u}` on the default branch. The CHANGELOG agreed with the code, so the shipped headline was the wrong one. Hedged.

And one claim withdrawn rather than restated: *"the loop covers … a remote whose HEAD is unset"* is false where the default branch is neither `main` nor `master`. Measured on a repo whose default is `develop` with `origin/HEAD` deleted: it falls through to the root-commit fallback and reviews the whole branch. Over-reporting is the safe direction, but it is a fallback, not the intended path, and the text now says so.

Verified across nine states under `set -e`, `set -u`, `set -eu` and no options: no remote with a non-standard branch name, pushed feature branch, default branch unpushed, detached HEAD, dangling `origin/HEAD`, a branch named `nope`, a local `origin/main`, a default branch named `develop`, and an empty repo — which aborts with the correct message rather than a wrong one.

### Round 2 — three defects the round-1 fix introduced

Round 1's fixes were merged into the branch unreviewed. A second round found three defects, all created by the fix, two of them by **executing** the block rather than reading it. Fourth consecutive time round 2 has found defects in round 1's fixes here (#34, PR #53, `extract-block.sh`).

1. **Step 1.5 could not run at all.** Both its pipelines open with `: "${BASE:?…}"`, reading a variable Step 1 sets — but shell state does not survive between tool calls, and the skill's own text said *"run that block first"*, i.e. separately. Measured in a fresh shell: new version `exit 127`, no output; old version `exit 0`, count printed. A step that *"runs at every tier and every magnitude, before any lens"* was unrunnable in the harness the skill is written for — a silent undercount traded for a hard abort. The abort is the right direction and stays; what was missing is the instruction that Step 1 and Step 1.5 must share one shell invocation. Now stated where the baseline is resolved, and in both guard messages.

2. **`set -e` aborted before the fallback that reports failure.** In a repo with no remote and no `main`/`master` branch, the candidate loop is the last command of the `||` chain and returns non-zero, so the block died at that line with **no output at all** — never reaching the `BASELINE UNRESOLVED` fallback written for exactly this case. Both "no remote" and "`set -e`" were listed as verified states in round 1; they were verified separately and never in combination. Fixed by terminating the chain in `|| :` and converting the default-branch test to an `if`, whose condition `set -e` does not police. Re-measured: `BASELINE UNRESOLVED` now prints and the block completes at exit 0.

3. **The prose contradicted the guard added ten lines above it**, in both copies, so rule 6 could not see it: *"run that block first, or this pipeline silently loses its largest term."* With the `:?` guard it does not silently lose anything — it aborts. The sentence described the pre-fix behaviour.

Also corrected here rather than in the template: **this changelog still carried a claim the template had already refuted** — that `origin/HEAD` is unset in many clones. The retraction reached the normative surface and not the release note, which is the #61 shape (a claim decays where its correction did not travel).

### Rule 8

`templates/review-changes.md` 23,540 → 26,210 → 27,041 bytes; the second step is round 2's +831, and it buys the same-shell instruction, the `set -e` comment naming the measured failure, and two reworded guard messages. The ratchet's contract is that the number only goes down unless the growth is *recorded here* and the baseline re-run with `--update`; an earlier draft of this change bumped the baseline silently, which is disabling the guard rather than satisfying it.

What the bytes buy: a baseline that validates it resolved to a real commit, a loud fallback where it did not, and a `${BASE:?}` guard at the head of both Step 1.5 pipelines. The first draft warned on an unresolved baseline and carried on, which reproduced the very defect being fixed in three narrower states — a detector with no actuator, found by review and measured in each state. A second draft then shipped the guard with an apostrophe in it (`Step 1's`), which makes `${BASE:?...}` a bash syntax error even inside double quotes — a guard that aborts with a parse error exactly where it was meant to protect. Caught by running the extracted block rather than reading it.

**PATCH** — a shipped checker made to honour a contract it already documented, on the `v1.25.1` precedent. Adopters must re-copy `templates/review-changes.md` by hand; the skill is project-local, so `install-global-skills.sh` does not carry it.

## v1.26.0 (2026-08-13)

*v1.25.1 (the Step 1.5 CRLF fix, PR #53) landed first, as this note required. The code changes were independent, but both branches inserted a block at the same point in this file, so the conflict predicted here was resolved by hand on merge.*

### A claim audit over the live surfaces, and the two defects it found

**Method, and its limits.** A lexical extractor swept 28 files — `CLAUDE.md`, `adopt.md`, `README.md`, `docs/GUIDE.md`, `docs/verification-rationale.md`, all of `templates/*.md` and all of `memory/*.md`, code fences excluded — and flagged roughly 570 candidate claim-lines, of which about 90% carried no probe, hedge or citation. It was validated against 8 claims known to exist before its output was believed (8/8 found, after a first run missed 3 because the *validator* truncated at 240 chars).

**Those denominators are one session's unreproduced measurement and are deliberately given as approximations.** The extractor was scratch and is not in the tree, and 7 of the 28 files are gitignored `memory/`, so no adopter or later session can re-derive them — which is this release's own rule failing on the entry that states it. What *is* reproducible is the sample: 20 lines drawn at random (seed 20260813), committed at `docs/claim-audit-sample-2026-08-13.md` with each line's classification, and independently classified by two reviewers.

**Measured defect rate: 2 of 20.** The other 18 were 6 prescriptions, 7 descriptions whose support sits a paragraph away rather than on the line, 4 historical records, and 1 extractor artifact. So the 514 substantially overstates the problem, and the dominant cause is that the extractor is **line-scoped** while support is written at sentence and paragraph scale — the same line-scoping defect this repo already has on record from #45, rebuilt while auditing for it.

The two real ones:

- **`templates/test-verify-memory.md`** claimed *"Nothing parses the output for a verdict"*. The shipped runner does, in two narrow places, both measured: a first line of exactly `FAIL` is flagged as a legacy verdict word, and empty output is `ERROR` whatever the exit status. The sentence generalised a property of eleven fixtures into a property of the protocol. Corrected to state both exceptions.
- **`templates/gotcha-log.md`** claimed a body-marked entry is reported as lingering *"on every future run"*. Over-broad two ways: curation also reads the Promoted table, and its actuator only flags entries older than 14 days. Corrected to "keeps resurfacing until the heading is marked", which is what was meant and is true.

### `curate` Step 0 sub-step 5 takes the project file

The runner's prescribed invocation was `memory/*.md` plus the hypothesis log. The project file was not in it — so a probe written there would never run, which is worse than no probe because it reads as a checked claim. The project file is now named in both the sub-step and the invocation, since that is where version lines, adopter counts and occurrence tallies live, and an always-loaded wrong number misleads every session that starts.

**New behaviour, hence MINOR.** The Hard Constraint routes new behaviours to MINOR and documentation-only changes to PATCH; this release changes what `curate` does, so MINOR is the floor regardless of how the prose fixes alone would classify.

### The first probe on a project-file count, and the defect it caught on contact

`CLAUDE.md`'s self-certification tally read "Fifteen occurrences at last count" while `memory/gotcha-log.md`'s Promoted table read **16** — the third time that line has lagged the table, in a constraint whose own text warns it had lagged twice. The number is now a digit so it can be read mechanically, and carries a probe comparing it to the table.

The probe was seeded before being believed, and distinguishes three states rather than two: counts agree → PASS; counts disagree → FAIL with both numbers; the table row missing → **CANNOT VERIFY**, not a pass. That last case is the point — a probe that cannot find its own instrument must not report success.

### Repo-specific counts in adopter-facing templates are attributed, not probed

A `<!-- verify: -->` in `templates/` would ship to adopters and run against *their* tree, where a count about the framework repo is meaningless. So `templates/audit-context.md`'s "twelve files in this repo alone" became "a dozen files in the framework repo at v1.25.0, and it only grows". Probes are for surfaces that stay in the repo that owns the claim.

**No sweep of the remaining 514 is planned.** At a measured 2-in-20, and with the extractor's own line-scoping inflating the denominator, the cost is not justified by the yield — and the first reviewer's stopping rule is the better test: when the only available repair is a vacuous hedge, the finding is spurious.
## v1.25.1 (2026-08-13)

### Step 1.5 examined no tables on a CRLF checkout, and said so in the same words as a clean run (closes the CRLF half of #52)

`isdelim()` strips spaces and tabs but not `\r`, so under CRLF the delimiter row never matched `^[|:-]+$`, `intbl` was never set, and no table in the file was examined. The step then printed nothing for any table defect — byte-identical to a clean run. The count block could not catch it: the file is in scope and is counted, so the reconciliation line reads healthy while no table was checked. That is the failure this step's own prose warns about fifteen lines later (*"prints nothing on a clean run — which is also what it prints when the file list was empty"*), reached by a route the warning does not cover.

`core.autocrlf=true`, which the Git-for-Windows installer pre-selects, is what puts CRLF in the working tree — and the working tree is what Step 1.5 reads.

The fix is one rule, placed before anything reads the line so `cells()`, `isdelim()` and the fence detector all benefit:

```awk
{ sub(/\r$/, "") }
```

**The evidence is structural, and no raw count is quoted here on purpose.** Instrument a counter on the `intbl = 1` branch and run over any markdown corpus and a `sed 's/$/\r/'` copy of it. The LF figure is unchanged by the fix; the CRLF figure goes from **0 to the LF figure**; hits stay 0 throughout. That contrast is the seeded positive the claim needed — a run that finds nothing cannot distinguish a fixed checker from a disabled one, and 0-vs-0 on an LF-only corpus proves nothing at all here, because on LF content the new rule provably cannot match. Absolute file and table counts are deliberately omitted: two reviewers measuring the corpora available here an hour apart got different totals, because those corpora include gitignored files and one of them gained a table mid-measurement. Commands, corpus definitions and per-run numbers belong on #52, where they can carry them.

Regression set: a CRLF header/delimiter mismatch now reports, while a clean CRLF table, a short row, an escaped `\|` and a fenced table stay correctly silent.

**Two fixes ride along** that were not designed for, each of which *removes* a phantom hit rather than adding one: `cells()` over-counted by one under CRLF (a trailing `\r` blocks `sub(/\|$/, "")`), producing hits on clean rows in mixed-ending files; and a blank CRLF line did not match `^[ \t]*$`, so tables never terminated and the cell base bled onto following prose.

**The same defect is unfixed one file over.** `templates/curate.md`'s canonical verify runner carries the same `isdelim()`, copied, with the same missing strip, and `.claude/skills/curate/SKILL.md` with it. There the annotation is still extracted, counted and executed — the reconciliation line reads `ran 1 of 1` and catches nothing — but the `\|` un-escape is skipped, so the mangled command's result is whatever it happens to be: a genuine FAIL becoming PASS, a genuine PASS becoming FAIL, and this framework's own `&& echo PASS || echo FAIL` idiom producing no output at all. *(This sentence said "becoming a bash syntax error" when v1.25.1 shipped. It is wrong — corrected in place rather than left standing, with the correction and its measurement in the v1.26.1 entry above.)* **Filed as #58**, not fixed here, because it is a behaviour change to a different shipped skill with its own fixture.

Three claims in earlier drafts of this entry were wrong and are withdrawn rather than quietly dropped: that the whole *file* went unexamined (only tables did — the fence check anchors at line start, where a trailing `\r` cannot reach, and reported under CRLF all along); that an unclosed CRLF fence was newly fixed by this change (it was not); and that a stray `\r\n` inside an otherwise-LF table now ends the table (it does not — that was the blank-line fix described a second time, and the CommonMark §2.1 citation attached to it argued the opposite of the claim).

### The "every reported hit is a real loss" absolute is withdrawn

It was stated unhedged, in a description, and it is refutable twice over. `isdelim()` accepts a bare `---` and its guard is satisfied by a pipe in the *previous* line, so YAML frontmatter whose closing `---` follows a piped `description:`, a setext heading, and a spaced `- - -` break each report. And even in a well-formed table a hit is a loss only when the excess cells carry content: `| 1 | 2 | |` against a two-column delimiter reports, and discards nothing. The first replacement drafted for this sentence asserted the opposite as true "by construction" — an unhedged absolute written into the release that withdraws one.

An earlier draft also called the frontmatter shape "the shape every `SKILL.md` here carries". Measured over all 7 `SKILL.md` files in this repo and `agent-ready-papers` — `grep -rn '^description:.*|'` across both trees, where a positive would be a `path:LINE:description: … | …` row — **0** close their frontmatter on `description:`; all 7 close on `disable-model-invocation:`. The class is real; the quantifier was invented, and was self-refuting against the same entry's own "0 hits after", which would have had to be at least 5.

**The guard is deliberately not tightened.** Requiring a pipe in the delimiter row itself kills all three false positives, at a cost to pipe-less delimiter rows. How large that cost is has not been established — the GFM spec carries no example of one, and the tightened guard cost zero tables on the corpus measured here, so the trade is currently unsupported on both sides. Worth settling when #52 is decided, and worth noting there that `templates/curate.md`'s runner already uses the tightened form: one shipped copy has made the choice. #52 stays open for it.

### Rule 8

`templates/review-changes.md` 22,072 → 23,540 bytes, baseline updated. The trade: skill body is paid once per invocation and prompt-cached, and buys the removal of a silent total failure on every CRLF checkout.

The number moved four times: **+1,399 → +914 → +1,254 → +1,468.** Only the first move was a reduction, and it came from deleting a false-positive enumeration into the issue. Every move after it was a correction, and **every correction cost bytes** — the +340 for three false claims, then +214 more when a second review found the corrections had themselves introduced two new false absolutes and a duplicated fix. Replacing a wrong absolute with a true bounded statement is reliably longer than the wrong absolute was, because the bound has to be stated.

The lesson is not "keep it small". It is that **enumeration is the only thing here that was ever safely deletable.** Accuracy has a floor, and this entry has now paid it four times.

**Adopters: re-copy `templates/review-changes.md` into your project's skill directory.** `review-changes` is project-local by Hard Constraint, so `scripts/install-global-skills.sh` does not carry it and will not tell you it is stale. Until you re-copy, a checkout with CRLF in the working tree keeps a Step 1.5 that examines no tables and prints what a passing run prints.

**PATCH** — a shipped checker made to honour a contract it already documented. No interface change, no new capability. Precedent: `v1.15.1` was PATCH and changed a shipped checker far more drastically (`audit-context` Step 4, 139 findings → 12), and `v1.16.1` was PATCH for skill-prompt defects in `review-changes` itself.

## v1.25.0 (2026-08-12)

### The adversarial lens gets one rule for claims that need measuring, and a place for hypotheses to be born (closes #39)

`#35`'s negatives rule and `#39`'s absolutes rule were the same failure from two sides — #39's own issue says so — and they now ship as one instruction rather than two adjacent paragraphs: **a claim that needs a measurement gets one, gets hedged, or is not ready.**

*(An earlier draft of this entry claimed merging "cost less than adding #39 alone". Measured on the lens block: pre-merge 844 bytes, #39 appended separately ≈1,332, merged ≈1,612 — merging cost about 21% **more**. The claim carried no unit and no measurement, in the release that ships the rule against exactly that. Corrected rather than deleted, so the failure stays on the record.)*

**#39's gate was met by this repo violating it.** The constraint said the rule stays maintainer-local until it catches something in a repo other than this one. On 2026-08-12 — eighteen hours after that sentence was written — this repo shipped *"breaks on prettier 2 and survives prettier 3"* into `templates/review-changes.md`, generalised from two isolated one-line tests on 3.9.6. An adopter refuted it on 3.8.1, a version never tested here. An absolute in a description, unmeasured, on the surface the rule governs, caught from outside. That is as close to a natural experiment as this gets, and it is a better argument than the convergent-runner evidence offered earlier and correctly declined as off-subject.

**And it narrows a separate gap.** Four hypotheses covering this session's load-bearing claims were written retrospectively at the end of it, reconstructing refutation criteria that had been live hours earlier. The cause is narrower than "nothing says when to write one" — `templates/hypothesis-log.md` and `README.md` both say when, in their own how-to-use text. What was missing is a **trigger in the working path**: nothing an agent reads *while making a claim* pointed at the log.

The fix is split across the two artifacts that can each do their half. The lens **reports** an unmeasurable claim as a finding; it cannot register one, since it reports rather than writes and is not placed to supply a Method or a Revisit trigger. `templates/hypothesis-log.md` now says to write the entry at the moment the claim is made, and names the lens finding as the cue.

*(The first draft put registration inside the lens. A review refuted it on four counts: it contradicted the block's own three-option contract two lines above, contradicted "this is not a step to perform", had no write path or output channel in a pre-commit review, and named one of the seven fields the template requires — dropping Method, which that template calls "the whole point". It had been registered an hour earlier as **H-010**, which predicted precisely this: a detector with no actuator.)*

The ADR half of that gap is deliberately not addressed: ADRs record decisions rather than claims, so this detector does not reach them, and the evidence is one session, all internal — the same standard #39 was held to before today.

### `review-changes` warns about a prettier-2 rewrite that corrupts its own risk table (adopter report)

An adopter porting the magnitude gate added a second glob to the bolded bullet — `` **… under `.claude/skills/**` or `.claude/agents/**`** `` — and their husky/prettier hook rewrote it to `` `…skills/**`or`…agents/**` ``, eating the spaces, because a glob's trailing `**` is parsed as a bold delimiter. Correct in the diff, wrong only when rendered, on the line that tells adopters skills are HIGH risk.

**That claim was wrong, and the correction is the more useful entry.** The first version of this note said two globs break on prettier 2 and survive prettier 3, and that the single-glob form survives both. It was generalised from two isolated one-line tests on 3.9.6. The reporter re-measured on **3.8.1** and refuted it; re-measured here, the full matrix is:

| shape | prettier 2 | 3.8.1 | 3.9.6 |
|---|---|---|---|
| single glob, no later code span | **breaks** — closing `**` becomes literal | **breaks** | survives |
| single glob, a later code span on the line | survives | survives | survives |
| two globs in one bolded phrase | **breaks** — spaces eaten | **breaks** | survives |

Two things follow. The boundary is **inside the 3 series**, not between 2 and 3. And the protection is **a later code span on the same line** — which is why this repo's bullet survived when tested in the full file and broke when tested alone, and why `templates/review-changes.md` at `ea9ecb3` did in fact ship a line that prettier ≤3.8.1 corrupts. The parenthetical added in `d674dbe` protected it *by accident*, not by design.

**The fix shipped is the shape, not the warning.** Both bullets now put the glob in a parenthetical rather than inside the bold, so the vulnerable construct is gone from this repo rather than annotated. Verified stable under prettier 2, 3.8.1 and 3.9.6.

A second refinement from the same adopter closes the loop: the protection is **exactly one** later code span — *two* reintroduce the failure in the other form, with the spaces between them eaten. So "add a code span to protect it" is the natural reading and is wrong, which is why the durable answer is a shape rule: never end a bolded phrase with a `**`-suffixed glob. That survives in a reader's head; a version boundary inside the 3 series and a span-count do not.

Worth recording why this one was hard to see. The previous bullet pair was protected only by a trailing `` `---` `` code span — punctuation that reads as deletable while tidying. A future editor removing it would have silently corrupted the line, with nothing anywhere explaining why it mattered.

Step 1.5 does not catch this: it checks tables and fences, not emphasis spans. Filed separately.

The gotcha log's entry-size rule is restated in the unit that costs, and the check it seemed to need is not built. Closes the rest of #46.

**Adopter action: none.** If you have been ignoring "keep each entry to 2-3 lines", you were right to.

### The rule was unenforceable, and enforcing it would have been wrong

`curate` Step 1 said *"keep each entry to 2-3 lines"*. Measured across three logs and 277 entries, every one of them "passes" by lines — median 5 including the heading — while running 700–1,200 characters. A markdown source line has no length limit, so the unit did not track the cost and the rule could be met and violated at the same time.

Restating it in characters made it worse, not better. At the ~200 characters the rule seemed to intend, **88–92% of entries in all three logs are violations** — a bulk false-positive generator, which is the class v1.15.1 spent a release removing from Step 4. When nine entries in ten breach a rule across three independent populations, the rule is wrong.

| log | entries | median | >1500 | >3000 |
|---|---|---|---|---|
| agent-ready-projects | 34 | 737 | 20% | 2% |
| agent-ready-papers | 40 | 1,108 | 27% | 2% |
| adopter A | 203 | 1,200 | 35% | 5% |

### And the reason to police it had already gone

v1.24.0 stopped `curate` reading bodies: Step 0.3 reads headings, and a body is opened only for an entry being acted on. **A long entry now costs nothing per session.** The cost argument that would have justified an entry-size check died with the read-path fix, and what remained was a quality argument — weaker, and per the #16 closure this repo does not ship a pattern on enthusiasm.

So the outcome is a rule removed and replaced with a measured one, and no new check: entries run ~700–1,200 characters and that is fine; **above ~3,000 is the signal worth acting on** — 2–5% in every log measured, and at that size it is a page, which belongs in a topic file or an ADR.

## v1.24.0 (2026-08-12)

`curate` Step 0 stops reading the corpus it maintains. Closes part of #46.

**Adopter action: two, both small.** `[RESOLVED]` and a recurrence count now go in an entry's *heading*, not its body, so curation can see them without opening every entry — `templates/gotcha-log.md`, `docs/EXAMPLE.md` and `docs/guide/03-the-loop.md` all say so now. Existing entries are unaffected and read as open until touched. And if your gotcha log uses `##` headings rather than `###`, nothing breaks: the reader matches both.

### Measured

An ordinary session reads a **median of 3** memory files — from 2,264 real session transcripts, p90 of 6, max 15, against corpora of up to 86 files. The layered design works as designed. `curate` Step 0 was the sole exception, reading everything.

| repo | before | after | saving |
|---|---|---|---|
| agent-ready-projects | 118,141 chars | 41,888 | 64% |
| agent-ready-papers | 244,753 | 95,651 | 60% |
| adopter A | 1,035,845 | 77,375 | **92%** |

Method: *before* is the project file plus every `memory/*.md`; *after* is the project file plus the index, both-level headings, and the Promoted table. The project file is on both sides because four sub-steps read it — it is 24–36KB and dominates the "after". The runner's report and the mtime listing are output rather than reads and are excluded from both.

### What changed

- **Headings are ~6–7% of a gotcha log** and carry date, title, status and a line number. Steps 0.3, 1 and 2 read those; a body is opened only for an entry about to change.
- **Both heading levels, and a reconciled count.** `grep -c '^\*\*Problem\*\*'` is the ground truth the heading count is checked against.
- **Step 0.3 reads the Promoted table too**, because resolution is recorded there as well as in headings.
- **Sub-step 5 does not read memory files at all.** The runner extracts and executes the annotations; the agent reads its report.

### The first draft was refuted on ten points; three are worth recording

- **The heading grep was level-blind and missed 105 of 200 entries** in the repo the headline number came from. adopter A uses `##` for entries and says so in its own file comment. `^### ` returned 94 — a plausible number omitting half the file, including every entry from the preceding two weeks. That is the failure this very sub-step enumerates six times over, committed by the instrument built to avoid it. It also invalidated the evidence: 200 entries not 94, mean entry **1,488** chars not 3,119 (≈7× over spec, not 15×), and 5 headings already carried `[RESOLVED]` where the draft reported none.
- **Step 0.3 without the Promoted table is a bulk false-positive generator** — 11 entries in one measured log are recorded resolved in the table with no marker in their heading, so every run would report them lingering, forever. The v1.15.1 failure class.
- **The convention was written into the skill and none of the artifacts that define it.** An adopter following `templates/gotcha-log.md` or `docs/EXAMPLE.md` would have written body status and been told about it every session.

### An eleventh finding, from running the skill rather than reviewing it

Sub-step 3's reader was fixed to match both heading levels; **Step 1 kept the level-blind `^### `**. A review lens, a targeted repo-wide sweep for that exact string, and the author all missed it. Invoking `/curate` surfaced it in the first minute, because execution reads the whole artifact in order while review reads the diff — and Step 1 was not in the diff that broke it. That is a distinct instrument, and it now precedes release for procedural skills. (+66 bytes, ratcheted deliberately.)

### Rule 8 earned its place twice in one day

The ratchet, added hours earlier, refused both this change and the propagation that followed it. That is the intended workflow: body size and run cost are different currencies, and it forces the trade to be stated rather than assumed. ~2KB of template text, paid once per invocation and prompt-cached, buys 60–92% of a read surface paid in fresh tokens every run.

## v1.23.0 (2026-08-11)

`audit-context` Step 4 gains a skip for paths that were never meant to resolve, so instructional placeholders stop being re-triaged on every audit. Closes #45.

**Adopter action: mark your placeholders.** A path in a "how to add one" recipe, or one a runbook tells the reader to create, can carry `<!-- placeholder -->` immediately after it. Angle-bracket paths (`docs/work-items/<slug>.md`) need no action — they announce themselves and are skipped automatically, so that population changes without you doing anything. Everything else stays in the findings list exactly as before.

### The asymmetry

Step 4 already solved this once, for deletions: `! test -f`, `> **Deleted**:` and `~~strikethrough~~` are skipped, *"or the audit will keep proposing you 'fix' a line whose whole purpose is to record a removal."* It had no equivalent for paths that were never real, and it named that population two paragraphs later while telling the reader to tolerate it.

Both instructions were right, and together they guaranteed a permanent list a human re-reads and re-dismisses forever. Measured on one adopter repo: two audits three hours apart, four commits between them, byte-identical three-line findings — one entry being this step's own worked example. That collided with the step's own alarm (*"if a check re-derives the same non-finding on consecutive runs, fix the check"*), which would have sent an adopter to loosen the extractor — the one edit the step calls most dangerous.

### What ships

- **Two markers.** `<!-- placeholder -->` on the line, mirroring the `<!-- verify: -->` idiom; and an angle-bracket segment (`filters/<name>/<version>/config.yaml`), which announces itself and costs the author nothing.
- **A counted section**, `Skipped as declared-placeholder`, separate from asserted-absent. Skips stay visible: the step's own rule is that a skip is the one outcome with no rung to name.
- **A marker on a path that resolves is a finding**, not a skip — mislabelling is how this change could hide a real break.
- **The marker is span-scoped**, covering the nearest eligible path before it — the way the strikethrough and deletion markers already are. The first draft was line-scoped, and a review lens showed it relabelling a co-located genuine break as intentional: `copy \`template.py\` <!-- placeholder --> and register it in \`wire_up.py\`` silenced `wire_up.py` too. That is the defect this step had already measured once for strikethrough, reintroduced by the new skip and specified in its prose.
- **An ineffective marker is a finding too** — a marker with no extractable path before it. Its message names the possible causes rather than asserting one, because a directory, a glob, a URL and a non-whitelisted extension all reach it and only the last is a whitelist gap.
- **A mentioned marker is not a used one.** Code spans are masked before the marker is searched for, so any document explaining the convention — including this step, and the adopter's own copy of it — does not report itself.
- **The two contradicting paragraphs are reconciled**: prove the check is alive by seeding a break first; a repeat that survives a caught seed is residue, and residue gets *marked*, not loosened away.

### The extractor had to widen, and that is the interesting part

`<slug>` paths were never captured at all — `PATH_RE` did not admit `<` or `>`. So the first fixture run showed the angle-bracket negatives passing, and they were **vacuous**: "not reported" meant "never extracted", which is indistinguishable from a working skip and is counted nowhere.

Widening it once was not enough either. The *leading* character class was still `[A-Za-z0-9_.]`, so the commonest real form — a path that begins with the bracket, `` `<root>/memory/MEMORY.md` `` — remained invisible; across the author's ~30 repos that is 36 of 114 backticked angle-bracket paths. The fixture could not see the gap, because its negatives only asserted "not in findings". It now asserts that each declared placeholder appears in the **counted** section, which is the only form of the assertion that distinguishes skipped from never-seen.

**Measured, no new phantoms**: across every `*.md` in ~30 repos the widened pattern admits zero tokens that are not angle-bracket placeholders.

`tests/fixtures/reference-integrity/` gains T12, T13, T14 (the failures this loosening newly permits) and N8, N9, N10 (the skip working) — 22 seeded cases, all behaving correctly. Per the seeded-true-positives rule, a loosening is licensed by the breaks it still catches, not by a quiet run.

## v1.22.0 (2026-08-11)

`templates/curate.md` Step 0 sub-step 5 ships the verify runner instead of describing it, and Step 0 gains a sub-step that asks whether the memory index agrees with itself. The step executes the `<!-- verify: ... -->` annotations in the memory files, and every hand-written implementation of it observed so far reported *nothing wrong having checked nothing* — a silent, self-certifying pass. Closes #32, #34, #35, #42, #43 and #44.

**Adopter action: run the new runner over your memory files before anything else, and expect it to find things.** In one measured adopter repo every annotation reports ERROR. Read them against the new writing rules — more are affected than you would guess.

> **Clarification added 2026-08-12, after this wording cost an adoption its first triage.** An adopter (76 annotations, 64 of them in the `… && echo PASS || echo FAIL` shape this framework taught from v1.9.0) drafted a **decline** on the strength of the paragraph above, having concluded that upgrading meant rewriting 64 probes as a precondition. It does not. **All 64 score correctly today** via the deprecated first-line-`FAIL` compatibility rule; nothing breaks, and the rewrite is a recommendation rather than a gate. The decline was reversed only after reading the runner itself rather than this entry.
>
> The 0-pass/8-error repo cited above is the *worst* case — guards that succeed in silence — not the common one. The common one is the shape this framework taught, and it is handled. If you are triaging this release: the compatibility rule is load-bearing for you, and the upgrade is cheap. A command that succeeds in silence is now reported ERROR rather than passing; `\|` is un-escaped only inside table cells, because outside one it is shell's or awk's escape and not GFM's; and `… && echo PASS || echo FAIL` — the shape this guide itself taught from v1.9.0 — exits 0 on its failure branch, so it was never a failure signal. That last one is caught by a deprecated compatibility rule rather than silently rescored, but the commands still want rewriting.

### Versioning rationale

**MINOR — decided 2026-08-11 on the v1.20.0 precedent, with the measurement that argues for MAJOR left on the record.**

The first draft of this entry said "no adopter has to edit anything to keep working." That was written from this repo, whose two annotations both pass. Running the shipped runner against real adopter memory trees refutes it:

| Repo | Result |
|------|--------|
| adopter B | **0 pass, 8 error** — every annotation it has. Its guards are silent on success, which the new rules score ERROR |
| adopter A | 26 ran: 12 pass, 9 fail, 5 error, 3 malformed |

Nothing breaks and no annotation stops working — but until they are rewritten, one measured adopter's Step 0 reports every claim as broken. That is real adopter action, and under `templates/release.md` rule 1 it is an argument for MAJOR.

It ships MINOR on the v1.20.0 precedent, which carried a two-part adopter action including a required structural edit to an artifact adopters already held. Two things make this weaker than that, not stronger: the annotations still run and still report, and every ERROR the runner now emits is a claim that was **already** not proving what it said — a silent guard reported PASS before this release and proved nothing then either. Changing the report is not the same as changing the contract. If an adopter reports being blocked, this table is the argument to re-read.

It is not PATCH because the step gains a shipped artifact and three rules that change what a run reports.

### The defect

Six causes, each sufficient on its own, each producing output indistinguishable from "there are no state claims to check":

1. A verify command containing `exit` ends the runner's own loop mid-iteration. The command in the issue is *good practice* — it distinguishes "cannot verify" from "verify failed", which the step explicitly asks for. The runner is what had to change.
2. `ssh` — or any stdin-reading command — swallows the rest of the command list when the loop reads from stdin.
3. Prose that merely *mentions* the syntax is executed as shell. Of five `verify:` hits in this repo's memory files at the time of filing, **three were prose** — including the gotcha entry documenting a previous extraction bug — and they reported ERROR, the disposition meaning "the verify command may be stale", which invites someone to fix a line of prose.
4. `[^>]*` extraction truncates at the first `>`, mangling every command with a redirect. This repo's `memory/gotcha-log.md` records that bug **three times**, twice in the same file on the same day.
5. A table cell's `\|` escapes run as literal `echo` arguments, so the fallback branch is dead code. Found by measuring this repo's own two annotations; both were in this shape.
6. A command that succeeds in silence has proved nothing, yet exits 0. Inbound from agent-ready-papers and a sibling estate, which shipped `ops/run_verifies.sh` for exactly this after finding checks that passed by not running.

Sub-step 2 already warns that an empty `git log` means "the check did not run", not "nothing is stale". Sub-step 5 had the same trap one step over, with no warning.

### What ships

- **The runner itself**, as a four-backtick block in the step: extraction that ignores fenced blocks (indented, `~~~`, and nested inside a longer fence) and code spans (including CommonMark's multi-backtick form), requires a closing `-->`, and un-escapes `\|` inside GFM tables only, detected by their delimiter row; execution in a per-command subshell with stdin closed, its own output file and a timeout; and a summary line reconciling commands run against the annotations present.
- **A disposition table**, plus MALFORMED in four shapes — no closing `-->`, a second opener before the first closes, an odd number of backticks on the line, and an empty command — each loud rather than skipped, because a dropped annotation is a claim nobody checked. The `CANNOT VERIFY` prefix now wins *regardless of exit status* — a guard is free to `exit 2`, which the previous text forbade because without isolation a non-zero guard scored ERROR. The runner also prints each command's first line of output: the rule asks for evidence, so the report has to show it.
- **An exit status.** 2 means the run itself cannot be trusted — no files, an operand that is not a readable file, nothing extracted, or nothing that produced a verdict because every annotation was manual or unreachable. 1 means a claim failed, errored or was malformed. 0 means something was verified and nothing failed. The first draft always exited 0 — carrying its own disposition in words nothing parses, which is exactly what it forbids in the commands it runs.
- **Three new writing rules**, joining the three that were already there, for six: print evidence on success and fail with a non-zero exit rather than a word; keep the annotation on one line; assume nothing about the working directory. The existing pipe rule gains its converse — escape `\|` in table cells and *only* there.
- **"Zero commands extracted is a defect, never a pass"** — and so is a count the reader cannot account for, which is what the reconciliation line is for. Step 6 carries it into the report.

### New fixture — `tests/fixtures/verify-runner/`

Thirty-two positives, ten negatives, four malformed cases, seven structural cases, four timing cases and twenty-nine ablations — most of them added by three rounds of review that refuted the drafts before them. The negatives assert via canary files that the shell never happened, not merely that no row appeared; two of them are the exact strings this repo was executing out of its own gotcha log. The harness **extracts the runner from `templates/curate.md`** rather than copying it, so it cannot drift from what adopters run — the drift trap that cost this repo lint rule 6.

Its README records the rejected predicate: un-escaping `\|` everywhere. That version was refuted by running against agent-ready-papers, whose `awk -F'|' '/^\| P[0-9]+ \|/…'` row-count check is correct, passing, and not in a table — un-escaping it produced an alternation with an empty operand and reported **FAIL on a healthy claim**. Two further defects were found the same way and are stated as writing rules, since no fixture over the runner can see them: a failure branch that exits 0 is a false PASS — `docs/GUIDE.md` has shipped one in its worked example since v1.9.0, four months, and this release fixes it — and `git ls-remote origin` passed from the project root while reporting ERROR one directory over.

### The adversarial lens now requires a negative to carry its own check (closes #35)

The framework had derived this rule four times, each scoped to one of its own instruments: *"a rung you cannot run is not a pass"* and *"report what the extractor dropped"* in `templates/audit-context.md`, *"a run that finds nothing cannot distinguish a fixed check from a disabled one"* in `CLAUDE.md`, and *"report NOT REFUTED only after a thorough attempt"* in `templates/review-changes.md`. A principle re-derived four times in scoped form is one worth stating once in general — and the general case is the one that keeps costing, because it fires on the *adopter's* codebase, where the instrument is unfamiliar.

`templates/review-changes.md`'s adversarial lens now carries it: **state the check before the claim, on any negative.** Report the claim, the command that produced it, and what a non-empty result would have looked like; if you cannot state the shape of a positive, the claim is not ready. It is deliberately a change to the *sentence* rather than a new step — a separate "verify your negatives" step is skippable in exactly the cases where it matters, and this repo already has the evidence that a probe nobody runs is worse than none.

The evidence is from an adopter, not from here: five instances in one session, every one a negative, every one cheap to refute, and in every case the refuting command was run *after* the claim was asserted. `"50 of 50 publishers have a native feed"` was 18/50, because a candidate **generator** was read as a **validator**. `"All rows conform"` had 1,461 violations in the window, because neither violating source emitted during that run. The mechanism is not carelessness: a partial view is usually sufficient to form an answer, and forming one is cheaper than checking it.

**Also added to `CLAUDE.md`, alongside a maintainer-local sibling for #39** — *an absolute in an instruction is a decision; an absolute in a description is a measurement, and it needs one*. That one deliberately does **not** ship to `templates/` yet: its evidence is all from this repo, and per the #16 closure this repo does not ship a pattern on enthusiasm. It gets promoted when it catches something elsewhere. #39 stays open on that basis.

### `templates/project-file.md` gains an "Active work" section (closes #44)

Work items are tool-independent — `docs/work-items/` is a `docs/` path and `templates/work-item.md` is written tool-agnostically — but every artifact that said where the *pointer* goes said the same unconditional thing: the memory index's Current State section. `templates/project-file.md` shipped no such section. An adopter on Codex, Cursor, Windsurf, Copilot or Aider who followed every template therefore had work-item files and, by construction, nowhere a pointer could have gone.

This surfaced as the placeholder in #32's fix: a review lens refuted a first draft that had `audit-context` Step 5 audit the project file for pointers the framework never told anyone to write, which would have flagged every work-item file in a conforming adopter.

- **The project file gains `## Active work`** — one line per *in-progress* item, with the section marked for deletion where the tool has auto-memory, because keeping both copies is how the two start disagreeing.
- **Bounded on purpose.** A completed item loses its pointer; its Outcome section is the durable residue. This is the one section that would otherwise grow every session, and in the project file it is charged against the size budget — so the constraint is stated where the section is defined, not left to `curate` to clean up afterwards.
- **Eight files named the index unconditionally, not the four the issue listed**: `templates/work-item.md` (twice), `templates/README.md`, `docs/GUIDE.md` (twice, 470 lines apart), `docs/work-items/README.md`, `templates/curate.md` Steps 3 and 4, and `adopt.md`, which creates the project file and never mentioned the section at all — so every adoption produced whatever the agent happened to copy. All now name both homes, and `adopt.md` gains a step that decides between them.
- **The example pointer ships inside the comment, not below it.** Left in the body it is a live reference to `docs/work-items/slug.md`, which never exists — a guaranteed false positive in `audit-context` Step 4 and `curate` sub-step 1, planted by the framework into every fresh adoption. The template already keeps its optional checklist rows inside comments for the same reason.
- **`audit-context` Step 2 contradicted the new section outright** and had to gain an exception. Its wrong-layer list says *"Session navigation in the project file: Current State, task progress → should be in the memory index"* — which is exactly what the Active work section puts there. The rule now distinguishes session narrative (still wrong-layer) from the pointer list (right-layer where there is no Layer 3), and flags the section as wrong-layer only when a memory index exists too, since *then* there are two lists and they will disagree.
- **`audit-context` Step 5's work-item half becomes unconditional again**, reporting which artifact it read, and flagging pointers to finished work.

The alternative — declaring work items a Layer 3 feature — was rejected: it removes the pattern from five of the six tools this framework names — Codex, Cursor, Windsurf, GitHub Copilot and Aider — to avoid adding one bounded section.

### `audit-context` Step 5 and `curate` Step 0.2 stop assuming Layer 3 exists (closes #32)

Both steps addressed `memory/` unconditionally, which is Claude Code's location. The obvious fix — naming a `docs/` alternative — is wrong, as issue #32 records: `templates/README.md`'s naming map has no topic-file row, `docs/GUIDE.md` says everything goes into the project file for those tools, and `docs/` is where this framework keeps essays. In this repo that glob matches twelve files, so a Codex or Cursor adopter would have had every essay reported as an orphaned topic file — a bulk false-positive generator in the audit's cheapest step, which is the class v1.15.1 spent a release removing from Step 4.

- **The step looks for Layer 3 rather than guessing the tool**, and does not gate on one hardcoded path: this framework's own naming map says `MEMORY.md`, `adopt.md` writes `memory/MEMORY.md`, and a gate on either reports "no Layer 3" for a project that has a complete one. **Topic files with no index is the finding, not a reason to skip** — gating on the index would silence the step on the most broken Layer 3 state there is.
- **What does not apply is reported not applicable, with the reason.** Skipping is honest; skipping silently is not, because a skipped check and a passing check are indistinguishable unless the step says which happened.
- **The work-item half does not fall back to the project file.** That was the first draft and it was refuted: `templates/work-item.md`, `templates/README.md` and `docs/GUIDE.md` all say the pointer lives in the memory index's Current State section, unconditionally, and `templates/project-file.md` ships no such section. An adopter without Layer 3 who followed every template has work-item files and, by construction, nowhere the pointer could have gone — so checking it would have flagged every one of them, committing the exact error the paragraph above it warns against. **The step now reports that as a gap in the framework rather than a finding about the project**, which is what it was. **Fixed in this same release** — see the #44 section above: the project file now ships an "Active work" section and every artifact names it, so the work-item half is unconditional again.

`curate` Step 0.2 gets the same treatment, and one bug the first draft walked straight past: three lines below the sentence it fixed, `git check-ignore -q memory/ && … || echo "tracked — git log is fine"` takes the *tracked* branch on a project with no `memory/` at all, so a missing directory is answered with advice about how to read its history. Both of that sub-step's example commands — `stat` and `ls` — fail the same silent way there: stderr only, empty stdout, which reads exactly like "nothing is stale".

`docs/GUIDE.md` gains the sentence the issue asked for: it described Layer 3 as absent for these tools without saying what the audit should therefore do.

### The adversarial lens now requires a negative to carry its own check (closes #35)

The framework had derived this rule four times, each scoped to one of its own instruments: *"a rung you cannot run is not a pass"* and *"report what the extractor dropped"* in `templates/audit-context.md`, *"a run that finds nothing cannot distinguish a fixed check from a disabled one"* in `CLAUDE.md`, and *"report NOT REFUTED only after a thorough attempt"* in `templates/review-changes.md`. A principle re-derived four times in scoped form is one worth stating once in general — and the general case is the one that keeps costing, because it fires on the *adopter's* codebase, where the instrument is unfamiliar.

`templates/review-changes.md`'s adversarial lens now carries it: **state the check before the claim, on any negative.** Report the claim, the command that produced it, and what a non-empty result would have looked like; if you cannot state the shape of a positive, the claim is not ready. It is deliberately a change to the *sentence* rather than a new step — a separate "verify your negatives" step is skippable in exactly the cases where it matters, and this repo already has the evidence that a probe nobody runs is worse than none.

The evidence is from an adopter, not from here: five instances in one session, every one a negative, every one cheap to refute, and in every case the refuting command was run *after* the claim was asserted. `"50 of 50 publishers have a native feed"` was 18/50, because a candidate **generator** was read as a **validator**. `"All rows conform"` had 1,461 violations in the window, because neither violating source emitted during that run. The mechanism is not carelessness: a partial view is usually sufficient to form an answer, and forming one is cheaper than checking it.

**Also added to `CLAUDE.md`, alongside a maintainer-local sibling for #39** — *an absolute in an instruction is a decision; an absolute in a description is a measurement, and it needs one*. That one deliberately does **not** ship to `templates/` yet: its evidence is all from this repo, and per the #16 closure this repo does not ship a pattern on enthusiasm. It gets promoted when it catches something elsewhere. #39 stays open on that basis.

### `audit-context` Step 5 and `curate` Step 0.2 stop assuming Layer 3 exists (closes #32)

Both steps addressed `memory/` unconditionally, which is Claude Code's location. The obvious fix — name a `docs/` alternative — was attempted on 2026-08-08 and reverted, correctly: `templates/README.md`'s naming map has no topic-file row, `docs/GUIDE.md` says everything goes into the project file for those tools, and `docs/` is where this framework keeps essays. In this repo that glob matches twelve files, so a Codex or Cursor adopter would have had every essay reported as an orphaned topic file — a bulk false-positive generator in the audit's cheapest step, which is the class v1.15.1 spent a release removing from Step 4.

The issue offered three answers and called none obviously right. What ships combines two of them, because each alone has a hole the other fills:

- **Determine the mode first and report it.** Skipping is honest but a skipped check and a passing check are indistinguishable unless the step says which happened — so both halves that do not apply are reported *not applicable, with the reason*, never silently.
- **The work-item half runs either way**, because `docs/work-items/` is tool-independent. Only its target changes: the memory index's Current State section where Layer 3 exists, the project file's "Active work" section where it does not (#44). Report which one was read, and report it as a finding if *both* exist.
- **The topic-file half and the index-reachability half are Layer 3 only**, and explicitly do not fall back to `docs/*.md`.

`curate` Step 0.2 gets the same treatment for the same reason, and one that is sharper there: `stat` on a `memory/` that does not exist prints to stderr and nothing to stdout, which reads exactly like "nothing is stale" — the failure mode sub-step 2 already warns about for `git log`, one line up.

`docs/GUIDE.md` gains the missing sentence: it described Layer 3 as absent for these tools without saying what the audit should therefore do.

### `audit-context` Step 5 names the row it provisions, and lint gains rule 7 (closes #42)

Step 5 reports a missing memory-index pointer as its finding. An agent then adds a row to satisfy that finding, and the only wording available is the one the finding used — so when Step 5 described the row by *category* ("a row whose trigger fires at session start") it reliably manufactured category-shaped triggers. In a real adopter it produced `| Starting any session (project state) |` directly above that project's existing `| Starting any session (framework drift) |`: two rows with the same trigger prefix separated by a parenthetical, which is the exact collision v1.20.0 identified, argued against, and removed from this framework's own `CLAUDE.md` — **one day earlier**: v1.20.0 was tagged 2026-08-10 and the adopter incident is 2026-08-11. (The issue body says three weeks; `git log` says otherwise, and this entry originally repeated the figure without checking.)

Both halves shipped in **v1.20.0**, in the same range: `templates/project-file.md` renamed the row *to* a situation, and `templates/audit-context.md` added the check that described it as a category. The release whose review battery found the weak-trigger shape simultaneously shipped the checker specifying it.

- Step 5 now **quotes** the canonical row from `templates/project-file.md` and says why a category is not an acceptable substitute.
- **Two rows sharing a trigger prefix are a finding on their own** — the observable form of the collision, and cheap to detect.
- `docs/task-triggered-pointers.md` gains the generalisable rule the issue offers: **presence is not adoption; for a row whose function is to fire on a situation, the wording is the artifact.** It bites hardest where a skill provisions the row, because the skill's description of what it wants is what an agent writes.

**New lint rule 7** covers the class, not just the instance — with a stated boundary. Rule 6 (#23) compares `templates/<name>.md` against `.claude/skills/<name>/SKILL.md`; here those two agreed with each other and contradicted a *third* file. Rule 7 asserts that a section provisioning a canonical row quotes it verbatim, and fails loudly if the row is renamed, deleted, or duplicated rather than silently comparing nothing.

Three of its design decisions were forced by its own review, and each is a defect the first draft shipped:

- **The canonical trigger is derived, not hardcoded** — it is the trigger cell of the row whose target is the memory index. A hardcoded prefix quoted a *decoy* the moment a second situation-shaped row started the same way, which is a shape Step 5's own prose recommends.
- **The check is scoped to the provisioning section, not the file.** A file-wide grep passed while the instruction reverted to a category, because the canonical string survived in an appendix.
- **Sections declare themselves** with `<!-- provisions: memory-index-row -->` rather than being inferred from wording. Inference was tried and refuted by the fixture: a cue of "names the index and mentions a row" fired on four sections that merely discuss reachability. Dropping the marker fails the same way dropping the section does.

**`adopt.md` is covered too** — it is the *primary* provisioning site, since it creates the project file, and the first draft omitted it while claiming to close the class. Three sites are checked; the boundary is that rule 7 knows about the memory-index row only, not every canonical row the framework might grow.

Fixture at `tests/fixtures/provisioning-quote/` — 9 positives, 4 negatives, committed and re-runnable, per `tests/lint/README.md`'s own checklist for adding a rule.

**Adopter note:** if you added a standing caution that `/audit-context` will re-add a category-shaped row on its next run, it can go once you adopt this version.

### `curate` Step 0 gains sub-step 6 — index self-consistency (closes #43)

Every other check in Step 0 compares the index to something *outside* it: paths on disk, file mtimes, gotcha ages, ground truth, a verify probe. None asked whether the index agrees with itself, so two entries could assert opposite things indefinitely while each passed every check individually — both paths resolve, both files are fresh, neither is tagged as a state claim.

The founding instance sat in an adopter's index for five days and several `/curate` runs: two entries 28 lines apart, one asserting that a feature renders to readers and one asserting it does not, the second citing the same issue id and instructing the reader not to re-derive it. A probe against the sibling repo settled it in seconds. **A stale entry is wrong; a self-contradicting index is wrong while also carrying its own correction**, so which version an agent acts on depends on read order rather than on evidence — and the `@memory/MEMORY.md` import that `templates/memory-index.md` offers puts both versions into every session's context.

- **The cheap cluster first**: a `grep -on … | sort -u | cut | uniq -d` pipeline lists every identifier cited by more than one *entry*, and those entries get read *together* rather than in place. Three details are load-bearing and each was wrong in the first draft: counting per line rather than per mention (an entry repeating `#34` four times is not a cluster), keeping a qualified id distinct from a bare one (`adopterrepo#76` and a local `#76` are different trackers), and printing a warning when the index is not at the path given — an empty result from a missing file is otherwise indistinguishable from a clean index, the trap sub-step 2 already warns about for `git log`.
- **Scope, measured honestly.** Across all 31 memory indexes on the author's machine the identifier pass returns 0–21 clusters, not the 3–12 of the four repos first sampled. And it is only the cheap half: clustering by *entity* is a pairwise read of the whole index with no bound but the index's size. The step now says which half to cut short, and at what size.
- **Then by entity** — a repo, a path, a component, a host — asking "can all of these hold at once", not "is each plausible", which is what reading them in place amounts to.
- **The contradicting pair is reported verbatim and left unresolved** unless a probe settles it. The more emphatic entry is not the more likely one: in the founding instance the false entry was the emphatic one *and* the one that told the reader not to check.

Sub-step 5 gains the other half, because it is why the false entry had no probe: **a negative existence claim — or a count — is a state claim**. "There is no reader-facing count", "that endpoint doesn't exist", "nothing references the old path" read as settled fact rather than as claims about a world that moves, so nobody attaches a probe and the decay rule never reaches them — and they are disproportionately claims about *another* repository, where you cannot see the change that falsified them. **An instruction not to re-derive a claim is a reason to probe it, not a licence to skip it.**

Dog-fooded on this repo's own index while writing it: **no contradicting pair**, and the identifier pass returned five clusters that all held. What the reading did surface was `Issue tracker: 4 open` — wrong by two at the moment it was read. That is a finding for sub-step *5*, not this one: a single entry, internally consistent, wrong only against an external tracker, and carrying no probe. It is offered as evidence for the negative-existence-and-count paragraph above, not as evidence that the contradiction check works — which remains untested against anything but the founding instance, and is stated here as such.

The hypothesis-log and size-budget sub-steps renumber from 6 and 7 to 7 and 8.

### What the review battery changed

Four review lenses ran over the first draft and refuted it; the fixture above is roughly twice the size it was as a result, and every case below was added because a lens found the guard missing rather than merely unablated. Three were silent false PASSes — the failure this change exists to eliminate, in the artifact built to eliminate it:

- **Backtick command substitution was deleted from the command.** Stripping code spans could not tell a code span from a command, so `` <!-- verify: [ "`printf x`" = x ] && echo OK --> `` ran as `` [ "" = x ] ``. Code spans are now *masked* at preserved offsets and the command is taken from the original line.
- **Any stderr output defeated the `CANNOT VERIFY` prefix.** stderr was merged into stdout and arrives first, so an `ssh` guard's `Warning: Permanently added …` — the commonest line in exactly this situation — turned an unreachable host into a PASS. The two streams are now captured separately.
- **One unclosed fence blanked every later file.** `fence` was a single toggle across the whole input list, and `memory/*.md` is alphabetical, so an unterminated ``` in an early file silently dropped every claim after it while the run reconciled as prose. Fence state now resets per file.

Also: with no file arguments the runner read stdin and hung forever (the documented `memory/*.md` invocation produces none under `nullglob`); an unreadable file was invisible in the reconciliation line, which is the step's only defence; a forked child held the output pipe open indefinitely; `~~~` fences were executed; and `istable` missed GFM's legal pipe-less table form, leaving the dead-fallback-branch defect live for anyone who followed the escaping rule inside one.

**One deprecated compatibility rule.** A command whose entire first line is `FAIL` and which exits 0 is scored FAIL. This framework's own guide taught `… && echo PASS || echo FAIL` from v1.9.0 until v1.21.0, and that idiom exits 0 on its failure branch; without the rule, every such annotation in every adopter's memory files would read as a pass on upgrade. The measured case: agent-ready-papers carries five annotations in that shape. They pass today — and on the day one of them stops passing, it would print the word FAIL and be scored a pass, which is precisely the failure that motivated self-verifying memory in the first place. It matches the bare word only, and it is documented as deprecated at the point of use.

**`templates/test-verify-memory.md` and its fixtures are updated in the same release, and that is the finding worth keeping.** They are this repo's shipped behavioral test for this exact sub-step, and the first draft left them asserting the old dispositions: `echo FAIL` scored PASS, `echo ERROR && exit 1` scored FAIL, and one fixture modelled the `A && B || C` guard shape the same step forbids. An adopter running the shipped test against the shipped runner would have been invited to "fix" the runner. The cross-step contract in `CLAUDE.md` names this precisely — after editing step N, re-read what consumes its output — and it was not followed.

## v1.21.0 (2026-08-11)

`scripts/install-global-skills.sh` refuses to install when the bytes it would copy into `~/.claude/skills/` are not the bytes the highest release tag reachable from HEAD holds; `templates/release.md` Step 7 now says when the refresh is safe, and Step 1's tag selector answers the same question the guard does instead of contradicting it. Closes #33 and #41.

**Adopter action: if you use the script, refresh your global skills after the release tag is pushed and verified, not before.** `--force` installs from the working tree when you mean to run a draft knowingly.

### Versioning rationale

**MINOR — decided 2026-08-11, with the case for MAJOR left on the record because the bump is genuinely arguable and `templates/release.md` rule 1 says an existing consumer needing to act outranks everything below it.**

For MAJOR: an invocation that succeeded before — running the installer mid-session, from a tree that is ahead of the last tag — now exits 2. Anyone with that in a script or a habit has to add `--force` or reorder their release.

For MINOR: the behaviour that changed is a *refusal to perform an unsafe action*, not a change to an interface. The install still installs from a released tree with the same flags and the same output; the adopter-facing changes here are additive — a new Step 7 sub-step in `templates/release.md` (which renumbers the three below it) and a sentence in `docs/GUIDE.md`; and the reordering the guard forces is one that same step now states. v1.18.0 shipped `update-drift` as MINOR with "Adopter action: install it", and v1.20.0 shipped a changed table shape as MINOR with a two-part adopter action, so "adopter action exists" has not by itself meant MAJOR here.

**Decided on precedent, not on re-deriving the rule** — which is what Step 2 prescribes when the two disagree. v1.20.0 shipped MINOR carrying a two-part adopter action, one part of which was *reorder your existing rows to match* a changed table shape: a required structural edit to an artifact adopters already held. That is more disruptive than anything here, and it set the line. The affected population is also narrower than the MAJOR case implies: the script binds to this repo (`cd "$(dirname "$SELF")/.."`, then refuses if the result is not this tree), `scripts/` is not in `CLAUDE.md`'s list of normative surfaces, and `templates/update-drift.md`'s own worked example records a downstream repo declining to adopt it as "belongs upstream, where the globals live". The discrepancy with rule 1 is flagged here rather than buried, per Step 2's last line.

### The defect

The script copies from the **working tree** into `~/.claude/skills/`, where the copy shadows a project-local skill of the same name. Its header promised the install was derived from the tracked source, which was true of the *path* and said nothing about the *content*. On 2026-08-08 a global `curate` carried an uncommitted draft for ~42 minutes, and v1.17.0's release notes record that draft's rule as attempted and reverted — so during that window the skill sessions loaded instructed the opposite of the shipped one. `--check` reported agreement throughout, because it compares the install against the same working tree.

v1.20.0 got this right by discipline: the refresh ran after the tag was pushed, and `git diff v1.20.0 -- .claude/skills/` was empty first. The script contained no `git` invocation at all, so it checked neither fact.

### The guard

- **The release** is `git tag --sort=-v:refname --merged HEAD --list 'v[0-9]*'` with hyphenated names skipped. The sort order is the one `templates/release.md` Step 1 uses, and **Step 1 now carries the same three filters** — see the #41 entry below; until that landed, the guard and the release procedure answered the same question differently. What Step 1 does establish is the prohibition the guard follows: **not** `git describe --abbrev=0`, because it returns the *nearest* tag: after a hotfix tagged `v1.0.1` merges in behind `v1.1.0` it answers `v1.0.1`, and the guard would then measure a correct tree against a superseded release. The hyphen filter drops prereleases and hyphenated scratch tags such as `v2-spike` (a non-numeric one like `wip` is dropped by the glob); it also drops hyphenated CalVer (`v2026-08-11`), which a project tagging that way would have to widen.
- **The comparison is on git's object ids**: `git rev-parse <tag>:<path>` against `git hash-object --path=<path>`, per source. Two predicates were tried and refuted first, each answering a question adjacent to the one the install poses — the fixture README records both, and each of their five demonstrated failure modes is now a seeded case. What the shipped comparison proves is that the worktree *cleans to* the released blob, which is weaker than byte equality: a lossy `clean` filter such as `ident` satisfies it with arbitrary injected text, so a path carrying one is refused rather than compared (P16).
- Scoped to the three files the install copies. Widening it to `.claude/skills/` refuses whenever a project-local skill is mid-edit, which is most of a working session, and a guard that gets `--force`d as a matter of routine has stopped being one.
- Nothing is written to the destination on a refusal, but the **verify pass and the estate scan still run** — neither writes to the destination or the estate, and a #33 guard that suppressed the #36/#37 scan would be a poor trade. On that path the verify loop also compares the *installed* copy against the release, which is the only check that can see #33 having already happened: install and source both carry the draft, so comparing them to each other reports nothing.
- Undeterminable states refuse rather than pass: no `git` on `PATH`, a directory that is not a work-tree *root* (a checkout nested in an unrelated repo answers `--is-inside-work-tree` with "true"), no release tag, and a source that cannot be read.
- `--check` warns instead of refusing and keeps its exit code. It answers whether the install matches the tracked source, which is a separate question, and it is run mid-session.
- **Two limits worth stating.** It compares against a *local* tag, so a tag that was never pushed still passes — which is why the release procedure puts the refresh after a verified push. And it says nothing about whether the released content is correct; what it rules out is shipping bytes no release contains.

### New fixture — `tests/fixtures/installer-release-guard/`

Seventeen positives and fifteen negatives, each building a throwaway git repo in a known state. Thirty-two ablation rows are recorded in its README, each measured against the shipped code by disabling an arm and re-running the whole fixture — three of them were wrong at some point, in three different ways, and the README names all three. Three of the negatives assert the state they seeded before trusting the result; two positives assert that their seeded injection survives the clean filter, and a third asserts both halves of its own state; two of those assertions have fired on bad seeds.

### `templates/release.md` Step 1 — the same three filters (closes #41)

The guard picks a release tag with `--merged HEAD --list 'v[0-9]*'` and prereleases dropped. Step 1 of the release procedure — the step that establishes the baseline every diff, every bump classification and every changelog entry is computed against — picked one with `git tag --sort=-v:refname | head -1`. So one change added a guard refusing three tag states while leaving this repo's own procedure selecting them. Both close in v1.21.0, so no published release carried the divergence — but it sat in the working tree for a release cycle. Measured, on seeded repos:

| repo state | `\| head -1` answers | hardened selector answers |
|---|---|---|
| a `v1.1.0-rc1` prerelease exists | `v1.1.0-rc1` | `v1.0.0` |
| a `wip` scratch tag exists | `wip` | `v1.0.0` |
| `v2.0.0` on an unmerged branch | `v2.0.0` | `v1.0.0` |

Each wrong answer mis-scopes the release rather than failing: a baseline of `wip` produces a diff, a plausible bump and a changelog entry, all of them wrong, with nothing anywhere that reads as an error.

**Two decisions, since this is a normative template and not the installer.**

- **An empty answer has two causes and they take opposite fixes**, so Step 1 names both. A **shallow clone** may reach no tag, because `--merged HEAD` walks the history a `--depth` clone truncated; `git fetch --tags` adds refs but not the history that reaches them, so the fix is `git fetch --unshallow`. Not an absolute — `--depth 1 --branch <tag>` resolves fine, and a shallow clone whose HEAD carries a CalVer tag is fixed by widening after all — which is why Step 1 says to unshallow and *re-check* rather than treating `true` as a verdict. Separately, a **scheme these filters do not match** — hyphenated CalVer (`v2026-08-11`), which the prerelease filter drops — is fixed by widening. Either way the instruction is *stop*: an empty answer is indistinguishable from a first release, and the paragraph below it would otherwise have you cut `v0.1.0` over a project with a hundred releases behind it. Dotted CalVer (`v2026.08.11`) was never affected.
- **`--merged HEAD` is right for a changelog baseline**, not only for a release-state guard, and for a plainer reason: the baseline must be the release this one supersedes. A tag on an unmerged branch supersedes nothing on HEAD, and diffing against it is wrong in both directions — it reports changes that are not in this release and hides changes that are.

**The filter is `sed '/-/d'`, not `grep -v -- '-'`.** ⚠️ **Corrected 2026-08-26 (#91): the measurement below was an artifact of the reviewing agent's own `grep` wrapper, not of this maintainer's machine.** Re-measured on the same shape — `grep -v -- '-'` works correctly under **GNU grep 3.12**, which is what `/usr/bin/grep` actually is here, and under busybox; it prints nothing and exits 1 only under the harness wrapper, which re-execs `ugrep` with injected flags. The conclusion below stands — `sed '/-/d'` is correct on every implementation tried and nothing shipped broken — but the *reason* given for it does not. Left in place rather than rewritten, because the error is the point: the same undetected cause produced a second false claim in v1.28.0, and the pair is what makes it a class rather than a slip. The original text follows.

The first draft used grep and was measured to fail outright on **ugrep**, which is a real `grep` on a real machine — this maintainer's: it parses `-- '-'` as "no pattern specified", exits non-zero, and prints nothing, so the selector silently yields an empty baseline and the reader is sent down the first-release path. Caught by running the command rather than reading it, in the same session that wrote the paragraph telling adopters to run it. This is the same "hostile environment, not the clean one" rule the project file already carries, arriving from an angle it did not name: not a hostile *repo*, a hostile `PATH`.

The guard and Step 1 are deliberately **not** shared code — one runs under `set -u` in a script, the other is a command a human reads and checks — so `tests/lint/run.sh` cannot see them drift apart. That is a known limit, not an oversight; what keeps them together is that each now states the other's existence at its own site.

**The review battery refuted the first draft of this section, on the defect the same commit had just fixed one file over.** Step 1 gained `--merged HEAD` and with it the shallow-clone failure — and the "read the output" paragraph diagnosed the resulting empty answer as *probably CalVer, widen the filter*, which is measurably useless: dropping any or all of the filters still returns nothing, so an adopter widens, gets nothing, and lands on the first-release paragraph. So the maintainer-only script carried the correct diagnosis while the normative, adopter-facing half carried the wrong one, in a change whose stated purpose was making those two agree. The bullet above is the corrected version. Three further findings from the same battery: the fixture README still carried the "#41 filed, not done" paragraph — the third copy of a sentence whose other two were updated here, and the one file `CLAUDE.md` tells you to read before changing the comparison; the framing sentence claimed all four table rows were "states this framework's own installer refuses" when two of them (N11, N14) are states it must get right *without* refusing; and `before-refactor`, one of two scratch-tag examples, does not actually win the sort, because `b` sorts below `v`. The corrected row says so.

**A second pass then refuted the correction**, which is why this paragraph is worth reading rather than skipping. The rewritten diagnosis opened "An empty answer *while `git tag` lists tags*" — and a plain `git clone --depth 1` fetches **no tag refs at all**, so the commonest shallow state was excluded by the very sentence written to catch it, and the reader still fell through to the first-release paragraph. The gate is gone: the ordering is now explicit that a bare `git tag` is not the test, and the first-release paragraph itself requires `--is-shallow-repository` to answer `false`. The same pass found the scratch-tag example under the glob row was dropped by the *hyphen* filter, not the glob (`v2-spike` matches `v[0-9]*`) — so the template contradicted the changelog one section away; the row now uses `wip` and `zz-backup`, both measured. It also found **two ablation rows that had gone stale inside this same change**: tightening the P5/P10 needles made them sensitive to the shallow branch (that row is now P4, P5, P10) and adding P18 gave `--merged HEAD` a second pinning case (now N14, P18). New rows were measured; existing rows were not re-measured after the fixture grew under them — which is the table's own stated discipline, missed.

Also from the battery, in the guard itself: the shallow fallback used `--git-dir`, which in a **linked worktree** points at `.git/worktrees/<name>/`, where the `shallow` marker does not live — so on pre-2.15 git in a worktree the branch would have printed the tagless remedy, i.e. this entry's own defect, one layer down. Now `--git-common-dir` (git ≥ 2.5, older than the 2.15 gap it covers). The fallback arm is inert on modern git by construction and cannot be pinned by a case there; what shows it works is running the whole fixture with the *first* arm disabled, which passes. That is recorded as an ablation row rather than left to look like coverage.

### Found by running it, not by reading it

Four review batteries refuted this change before it was committed, and four further passes — the session that picked it up to release it — each refuted it again. Recording the defects because the pattern is the argument, not the list.

- **The refusal's own remedy was wrong for half the states it named.** `A shallow or tagless clone needs \`git fetch --tags\`` fixes only the tagless half: a shallow clone fetches every tag **ref** and reaches none of them, because `--merged HEAD` walks the history the truncation removed. Measured on this repo — 37 tags present after the advised command, selector still empty, guard still refusing. Someone following printed advice that visibly fails reaches for `--force` next, which is the single outcome the line exists to prevent. Now branches on `--is-shallow-repository` and advises `git fetch --unshallow` for that half. **The guard's predicate had been rebuilt three times and was, by then, right; this defect sat one step further out — in the consumer-facing recovery instruction, which is the part no battery ever ran.** Found by running the installer from a real `git clone --depth 1`, not by reading the line.
- **The predicate was wrong twice.** A name-based comparison (`git diff` + `ls-files`) misses `--assume-unchanged`, `--skip-worktree`, untracked paths, and both symlink shapes. A raw-blob comparison (`git show` + `cmp`) then refused *pristine* release checkouts under any checkout filter — `core.autocrlf=true` is the Git-for-Windows default, and this framework is explicitly tool-agnostic. A Windows maintainer would have passed `--force` from day one, which is the failure mode the design section above names.
- **The tag selector was the one this repo's own release procedure forbids**, in the same change that adds a step to that procedure.
- **The guard failed open on any git error**, found independently by all four lenses of the first battery: unreleased bytes installed, exit 0, `OK — global skills match the tracked source`. Later, the accumulation of findings was funnelled through `printf | grep .`, which made a *missing `grep`* empty them and let the install proceed — the same defect class, re-created two rounds after it was fixed. The findings are now accumulated with builtins.
- **A refusal cancelled the read-only checks**; **`--check`'s own advice contradicted the guard** ("run without `--check` to refresh" is the install the guard refuses); and the **path list under a refusal printed nothing**, because `printf '%s'` leaves the last line unterminated so `read` never runs the loop body on it. The headline still read correctly and three cases passed while naming no file.
- **Two arms measured inert** at different times: `--is-inside-work-tree`, replaced with a work-tree-*root* comparison, and `command -v git`, kept for its message and given the case that isolates it.
- **A fixture needle could never fail**: P9 matched `symlink`, which appears in its own case id inside the destination path every refusal prints. **A fixture case could not distinguish what it claimed**: N11's first topology answered `v1.1.0` under both tag selectors. **An ablation row was published without being measured**, with an explanation that is false.
- **The fixture wrote to this repository.** `git -C` loses to an inherited `GIT_DIR`/`GIT_WORK_TREE`, which a git hook or `git rebase --exec` exports — so a throwaway repo's commits, `tag` and `tag -d` landed on `master` during review. Fully restored (all 37 local tags verified byte-identical to origin, `master` back at `da767c4`); the harness now unsets those variables and pins `core.hooksPath`.

### Pre-existing bugs, found by the new cases

- **A CRLF checkout read as "no frontmatter".** The check compared `head -1` against `---`, and `head -1` yields `---\r`. Lint rules 4 and 6 strip `\r` deliberately; this script never did. Now a builtin-only `first_line` helper (N10).
- **`cp` and `mkdir` statuses were discarded**, so an unwritable destination printed `installed` for every skill while nothing was copied — the verify pass contradicted it four lines later (N12, N13).
- **`$HOME` unset aborted with bash's own message and exit 1**, this script's "N issue(s) found" code. Now an explicit error and exit 2.

### Also

- **`templates/release.md` and `.claude/skills/release/SKILL.md`** — Step 7 gains "refresh any copy installed outside the repo", after the tag-is-live check. The ordering the guard enforces was in no procedure in this repo (`git grep` over the docs finds one prior statement, and it states the *wrong* ordering — fixed below); v1.20.0 got it right from memory. The Step 7 warning about an unpushed tag named "steps 2–4" and was left stale by the insertion — three lenses flagged it, and it matters because the newly inserted step is the one whose failure mode *is* #33: refreshing after a tag that never pushed installs content no published release contains, and a local tag satisfies the guard.
- **`CLAUDE.md`** — the skill-installation row states the refusal and the `--force` escape; the `tests/fixtures/` subtree and Key Paths entry cover the new fixture; "How to Work Here" lists all four self-test commands, which were nowhere written down together; and the self-certification Hard Constraint is re-counted against `memory/gotcha-log.md`, which had moved ahead of it, with `scripts/install-global-skills.sh` added to the list of shipping procedural artifacts it governs.
- **`docs/GUIDE.md`** — the "global installs must be derived from a tracked source" rule now says *released*, with the reason.
- **The fixture README cited a case `P13` that has never existed** — the ids run P1–P12, P14–P18. A dangling id in the one table whose stated rule is "re-run a row before citing it" is that table's own failure mode, so it is corrected in place with a note rather than silently. The protection it meant to name is P14.
- **`docs/work-items/model-fit.md`** — an open checklist item said to refresh the global install "after committing", which the guard now refuses. Corrected.

## v1.20.0 (2026-08-10)

MINOR — closes #40, #23, #38, #36 and #37. **The Layer 3 memory index is not auto-loaded, and had not been since ADR-001.** The claim survived across the guide, the templates, the four-page visual walkthrough, the public README and the adopt prompt — 16 files corrected here; an exact site count was published twice with two different numbers before being dropped in favour of one that can be checked. **Adopter action: add the "Picking up where the last session left off" row to your project file** — without it your memory index is never read, and nothing tells you.

### The defect

ADR-001 moved Layer 3 from the tool's own memory path into the repo. At the old path it genuinely was auto-loaded; at the new one it is reached by a task-triggered pointer, like any other in-repo file. The files moved and the word did not. So the framework's own Layer 3 sat on the wrong side of the auto-loading cliff — the concept this framework named — for months.

**ADR-001 already stated the correct position** (in its consequences: "referenced there, not auto-loaded by path convention"). Nothing propagated it. That makes this unpropagated language rather than a design disagreement, and it is why the fix is a sweep rather than a decision.

Two things kept it alive. `docs/GUIDE.md` hedged it as "auto-loaded **if your tool supports it**", which reads as a statement about *tools* when the real variable is *which path the file sits at*. And `audit-context` Step 1 opened with "Check the auto-loaded files (project file and memory index)" — the audit that would have caught it re-asserted the premise it needed to question, on every run.

**Claude Code makes it maximally easy to get wrong**: it auto-loads `~/.claude/projects/<slug>/memory/MEMORY.md`, so a project has *two* files named `MEMORY.md` and only the untracked user-level one arrives on its own. Verifiable from inside a session — the in-repo file is absent from context until something reads it.

### Measured cost, from one adopter

1. **A session handoff never arrived.** The index's `Open Handoff` section reached the next session only when pasted by hand — and once was pasted with a superseded version alongside the current one, which is precisely the drift a committed handoff exists to prevent.
2. **A context-budget metric ran ~50% high.** Five audits tracked `wc -c` over project file *plus* memory index as "auto-loaded context": ~71k tracked against ~47.7k actually loaded. The whole trajectory measures a file that never arrives, so curation went into ~23k that cost nothing while the loaded surface went unmeasured.

### Templates

- **`templates/project-file.md`** — new **"Starting any session (project state)"** row, placed first. This is the load-bearing half and the only part that is new behaviour rather than corrected prose: the framework routes by task, and *starting a session* was a task with no row, so nothing pointed at the memory index at the moment it mattered. Tool-agnostic. The existing drift row is renamed "Starting any session (framework drift)" so the two triggers stay distinct.
- **`templates/memory-index.md`** — the header comment said "Loaded every session." It now says the opposite and names the consequence: an index that was never loaded is indistinguishable from one with nothing to say.
- **`templates/audit-context.md` Step 1** (and the tracked skill) — establish what the tool *actually* auto-loads before measuring, record what was measured, and state plainly whether an earlier budget series measured the same set. A trajectory across a change in what is being measured is not a trajectory.
- **`templates/README.md`** — the `memory-index.md` description.

### Docs

- **`docs/GUIDE.md`** — Layer 3's **Auto-loaded** line now reads "No", with the reason and the same-basename trap; the navigation diagram, the session-start paragraph, the compression guidance, and both ~200-line truncation notes corrected. The truncation limit applies to the *user-level* file, not the in-repo index — the reason to keep the index lean is context economics, not truncation, and the two had been conflated.
- **`docs/guide/01-the-cliff.md`** — "Two places, both auto-loaded" was false for the second; the pointer *to* the index is exactly why it must exist.
- **`docs/guide/02-the-layers.md`** — prose and the mermaid node (`auto-loaded` → `pointer-loaded`).
- **`docs/decisions/ADR-001-...`** — the **same-basename collision** is now named as a consequence of the decision, with the cost above. Worth its own bullet: the adopter who found this wrote the correction and still got it wrong on the first pass, omitting the auto-memory file from an enumeration of what loads.
- **`docs/EXAMPLE.md`** — the same header comment.

### Found by the review battery, after the first draft

The first draft of this change was committed and then refuted by a three-lens battery on six counts. Recording them because the pattern is the point — and because two of them are this repo's own freshly-filed issues, committed against.

- **The sweep was incomplete.** Six live sites still asserted it, including `README.md`'s layer table under a literal "Auto-loaded?" column, the `docs/guide/01-the-cliff.md` diagram that is the framework's own picture of its own concept, and — worst — `docs/task-triggered-pointers.md`, which told adopters that the memory index *does not need a trigger* because it is always present. A release whose load-bearing fix is adding that trigger shipped a public page instructing readers to skip it. All swept.
- **Four shipped absolutes were false, which is [#39](https://github.com/ducroq/agent-ready-projects/issues/39) committed one day after filing it.** "This row is the only thing that loads it" and "Layer 1 is the only auto-loaded layer" are refuted by Claude Code's documented `@path` import syntax, by `.claude/rules/`, and by session hooks — one of which this framework's own guide recommends. A `@memory/MEMORY.md` import is a one-line, tool-native way to make the in-repo index genuinely auto-loaded, so the first draft steered adopters away from a better fix than the one it was shipping. Absolutes removed, and the import is now named in `templates/memory-index.md` as the deliberate context-budget trade it is.
- **The new row loaded all of Layer 3 on every session.** It read "the index, plus whatever it routes you to" — which instructs the agent to follow the on-demand topic pointers at session start, collapsing Layer 3 into always-loaded context and restoring the very cost this entry cites as the bug. It now says *the index itself, not the topic files it lists*.
- **The two rows collided as triggers.** Both began "Starting any session", disambiguated by a parenthetical *category* — the exact weak-trigger shape `docs/task-triggered-pointers.md` condemns. Renamed to a situation.
- **`adopt.md` was untouched, so new adoptions reproduced the defect.** The "Adopter action" reached existing adopters only. STEP 4 now creates the index and the row that reaches it in the same breath.
- **`audit-context` Step 5 could not see the orphan this change makes possible.** Every check in that step walks *outward from* the memory index, so a missing pointer *to* the index takes all of Layer 3 out of reach and disables the checks that would report it. Step 5 now verifies the inbound pointer first.

Also from the battery: the ~200-line truncation figure is **unsourced anywhere in this repo** and was being restated with more confidence than before, in two directions at once. It is now bounded to Claude Code's documented cap on the *user-level* file — 200 lines or 25KB, whichever comes first — with the in-repo case explicitly marked unmeasured rather than asserted either way. `templates/memory-index.md` had retained the contradicting truncation claim that the same commit removed from the guide; dropped. The `pointer-loaded` coinage appeared once, was defined nowhere, and is gone. ADR-001's amendment is now date-stamped and no longer carries an adopter's unreproducible figures into a permanent record — they stay in #40, where they are attributable.

And this repo now applies its own adopter action: `CLAUDE.md`'s "Picking up project state" row was the category-shaped version the release argues against.

### Still open

The adoption gate — `templates/README.md` "If your tool has auto-memory (currently Claude Code), also grab `memory-index.md`", and `docs/GUIDE.md`'s "tools without auto-memory fold Layer 3 into the project file" — was **derived from** the auto-loading premise this release removes. Since Layer 3 is now pointer-loaded, the derivation no longer holds and Layer 3 may be available to every tool. That is a design decision, not a correction, so it is left as it stands and noted on #40 rather than settled here.

### Promotion erases the rate (closes #38)

**`templates/gotcha-log.md`** — the Promoted table gains an **Occurrences** column, and grows from three columns to four. Two mechanisms in this framework compress the gotcha record, both correctly: v1.17.0's 2-3 line cap folds each recurrence into one lesson, and promotion folds N recurrences into one row. Together they destroy the rate — after promotion, "five times this week" and "twice since April" render identically, and the rate is the number that changes behaviour. This repo's own self-certification constraint is argued by its count, which survived only because someone wrote it into prose by hand; the table it points at could not express it.

**`templates/curate.md` Step 2** — the column would otherwise sit unmaintained. Step 2 now checks promoted patterns against the session and increments the count **every** session, not only when something is newly promoted: a pattern already in the table is the one most likely to have bitten again, and the one nothing else reports. Recurrences are dated in the cell rather than only bumping a number, so a rate is readable and not just a total. A promoted pattern that keeps recurring means the promotion did not take — the step says to state that plainly, because a quietly growing number persuades nobody.

**Adopter action, two parts.** The Promoted table's other three columns changed too — `| Entry | Promoted to | Date |` becomes `| Date | Gotcha | Occurrences | Promoted to |`, so `Entry` is renamed and every column moves. Appending a fourth column to an existing table produces a fourth distinct shape; pasting the new header over existing rows files descriptions under `Date` and renders cleanly with no error anywhere. Reorder your existing rows to match. Separately, **re-run `scripts/install-global-skills.sh`** — `curate` is user-global, so without a reinstall you never receive the new Step 2 and the column stays empty. (A first draft of this entry described the change as "gains a column", inheriting a misquote of the old header from issue #38 itself.)

**Not done, and deliberately.** #38 also proposed a self-correction tally in Step 1 and a "corrections this session" line in the Step 6 report. Only the report line shipped, folded into the Gotchas bullet. The Step 1 tally is a second counter over the same events as the Occurrences column and would need a reconciliation rule before it earns its place; noted on the issue rather than settled here.

Dogfooded in this repo's own log before being written into the template.

### Installer: an unreadable subtree reported a clean estate (closes #36, #37)

**`scripts/install-global-skills.sh`** — two pre-existing defects in the estate scan, both found by the shell-correctness lens of an earlier battery and filed rather than fixed there.

- **#36** — `find`'s stderr was discarded, so a subtree the scanner cannot read contributed zero hits and zero warnings. `scanned 0 candidate path(s)` printed identically for "nothing there" and "couldn't look", and the script exited 0 with `OK`. That is the **fifth** instance of this defect class in this one script — a non-existent scan root and a symlinked one (v1.15.0), a relative one (#24), an empty argument (v1.19.0, introduced by the #24 fix itself), and now an unreadable subtree. A first draft of this entry said "third" by dropping two of them, in the same release whose other half argues that occurrence counts are the load-bearing number. Errors are now captured, deduplicated (`find` runs once per global skill, so one unreadable directory produced one error per skill), classified, and counted on the evidence line: `scanned N candidate path(s), M unreadable, K skipped (loops/transient)`.

  **The first fix for this was worse than the defect, on three counts, and the battery caught all three.** Treating any `find` stderr as lost coverage is wrong: under `-L` a filesystem loop is *handled* — find skips the cycle, keeps walking, and misses nothing — so an ordinary virtualenv `bin/local -> .` or a `docs/current -> ..` turned the check permanently red on any real estate, and a permanently-red check gets ignored. A path vanishing mid-walk (a build, a `git clean`, an `npm install` in a scanned repo) did the same, uncapped, thousands of lines at a time. And when `mktemp` failed — full disk, read-only `TMPDIR`, restricted container — `2>>""` failed to open, **find never executed**, and the script printed `scanned 0` and `OK` and exited 0: #36 again with a wider blast radius, losing every real hit instead of one subtree. Only a permission error now counts as lost coverage; loops and transient disappearances are counted separately as skipped; an unrecognized message counts as lost, because assuming otherwise is how a silent miss gets built; `mktemp` failure is an explicit loud failure; the listing is capped at ten with the true total still reported; and `LC_ALL=C` keeps the matched strings stable. The maintainer's own `~/repos` happens to be loop-free, which is exactly the sample-of-one the hostile-repo rule warns about.
- **#37** — the scan read `find`'s newline-delimited output, so a path containing a newline was consumed as two records: two bogus `FAIL` lines for one real file, an inflated `scanned` count, and — because neither fragment stripped the path suffix — the "this repo is the source" self-exclusion could never match, so the framework's own tracked skills could be reported as inert with the user told to delete them. Now `-print0` / `read -r -d ''`.

Both reproduced exactly as filed before and after the fix; the self-exclusion and a normal estate scan were re-checked as regressions.

### Maintainer infrastructure — nothing detects template↔install drift (closes #23)

Maintainer infrastructure — `tests/` and `CLAUDE.md`. This rides the release rather than warranting one; no `templates/`, `adopt.md`, `README.md` or `docs/` surface changed. **Adopters need do nothing.** (`.claude/skills/audit-context/SKILL.md` does change, by nine arrow glyphs — see below.)

A skill lives in two files — `templates/<name>.md` and `.claude/skills/<name>/SKILL.md` — and until now nothing compared them. Lint rule 3 checks a template *carries* installable frontmatter; rule 4 checks an install *can register*; `install-global-skills.sh --check` compares the global install to the tracked one, so both read as current while diverging from the template. The drift this allows had landed twice, both times found by hand: two `description:` fields in v1.15.0, and v1.17.0's gotcha-length rule written to `templates/curate.md` and not to its install. `description:` is what the model reads to decide whether to auto-invoke a skill, so this is behavioural, not cosmetic.

New **`tests/lint/skill-sync.sh`**, wired as lint rule 6, with **`tests/fixtures/skill-template-sync/`** — 17 seeded positives and 7 negatives, every guard confirmed load-bearing by ablation. Also adds the missing rule-4 row to `tests/lint/README.md`, whose table had documented four rules against `run.sh`'s five since rule 4 was introduced.

It compares the body, and the **whole** frontmatter block rather than a list of known keys — an unanticipated field (`allowed-tools:`, `model:`) or a duplicated one drifts silently under a key list. Body normalization is confined to structure: strip the H1 and the `SAVE AS` comment from the template, the frontmatter from the install, and leading/trailing blank lines from both. Nothing rewrites a character inside a body line, so a `→` that becomes `->` still reports. The frontmatter comparison additionally strips leading indentation and trailing whitespace, because the template quotes its frontmatter five spaces deep inside a comment — one consequence, stated rather than discovered later, is that a multi-line block scalar whose continuation indent differs between the two files reads as equal.

**Three things came out of measuring rather than assuming:**

- **The check's starting state was already green.** All five pairs matched under the normalization #23 proposed — which is precisely what a broken check looks like, so the fixture is the evidence, not the clean run.
- **One of the three proposed normalizations was rejected outright.** #23 proposed normalizing the frontmatter/`SAVE AS` split, the `→`/`->` arrows, and blank-line runs. The first is the entire basis of the check; the third reduced to trimming leading and trailing blanks. The arrow was the wrong fix: the sole divergence in the whole repo was nine lines of `→` vs `->` in `audit-context`, and normalizing it away would have hidden a genuine instance of exactly what the check exists to detect. The install was regenerated from its template instead.
- **The obvious implementation is permanently red.** Stripping *every* HTML comment from the template body — the natural reading of "strip the `SAVE AS` block" — breaks `audit-context` and `curate`, because both quote `<!-- verify: -->` in running prose. Ablation confirmed it against the fixture and the repo. The strip has to select the block containing `SAVE AS`.

**A body comparison alone would have missed the founding defect.** The two v1.15.0 `description:` fields sit in the stripped regions on *both* sides — inside the template's `SAVE AS` comment and inside the install's frontmatter — so no body diff can see them. The frontmatter block is compared separately for that reason.

**The fixture's first run never executed the check** — the script was not executable and the harness used `2>/dev/null || true`. The positives failed loudly; **every negative passed vacuously**, since "expect no violation" is satisfied byte-for-byte by a checker that did nothing. Written negatives-first, the harness would have reported green while testing nothing.

**And the same hole was then left open in the path that ships.** A four-lens battery found it independently in all four lenses: the fixture asserted the checker had run, but `run.sh` rule 6 consumed it through `done < <(bash …)`, which discards the exit status. With the checker deleted, renamed, or exiting 3, `run.sh` printed **"All lint checks passed"** and exited 0 — while `CLAUDE.md` tells every session to run it before committing. That is this repo's own cross-step contract rule, violated one file away from the comment describing the trap. Rule 6 now fails when the checker exits above 1 or omits its coverage line, and `skill-sync.sh` exits 2 rather than 0 when a directory argument does not exist.

The battery also refuted three claims drafted for this entry (that the comparison was byte-for-byte with no normalization at all — `trim_blank` is normalization and is load-bearing; that trailing-whitespace stripping had been proposed — it had not; and that all five original negatives were load-bearing — only one was independently so), and found four defects in the checker itself: a `-->` in the `SAVE AS` prose desynchronized both awk state machines into four misdiagnosed violations, an unterminated `<!--` in body prose silently truncated the comparison so every later edit became invisible, CRLF made the rule permanently red where rule 4 strips `\r` deliberately, and the reported "first differing line" was usually the blank separator. All fixed, each with a fixture case.

**A second battery, run against the rewrite, refuted it again on six counts** — including a hole in the fix for the first battery's top finding. Rule 6's guard asserted the coverage *line* had appeared but never that the *number* was above zero, so an empty or renamed `.claude/skills/` reported "0 pair(s) compared" and passed green; the `-->` fix was half-done, because the body extractor still leaked the truncated comment's frontmatter as a second, bogus violation; a stray `<!--` in template prose *above* the block was a new false positive introduced by the rewrite; the diff line count double-counted every modified line, reporting nine drifted lines as eighteen; three guards described as ablation-confirmed had no fixture case at all; and a deleted reference install still passed as a coverage note. The last is now an explicit allowlist — one named template may be install-less, anything else is a violation — matching the "explicit allowlists, not blanket skips" rule the rest of this lint follows. The fixture gained a `HIT1` expectation asserting a seeded defect produces *exactly one* violation, which is what made the leaked-frontmatter defect visible at all.

`test-verify-memory` is a skill template with no reference install, so nothing compares it; rule 6 reports that as a coverage note rather than a failure, and whether it should have an install is a separate question. `CLAUDE.md` gains a "Editing a skill" row: edit both files, because an edit to one is drift until the other matches.

## v1.19.0 (2026-08-10)

MINOR — issue sweep of the oldest open items, closing #24–#29 (#23, older still, is triaged and deliberately left open — see *Not done*). One new deterministic step in `review-changes`, one new verification disposition in `curate`, and three corrections. **Adopter action: reinstall the global skills** (`scripts/install-global-skills.sh`) if you use `curate`; re-copy `review-changes` into your repo. Nothing breaks if you don't.

### Templates

- **`templates/review-changes.md` — new Step 1.5, structural pre-check** (closes #28). Every lens in this skill reads *content*; none asked whether the file is still valid markdown after the edit. A `|` added inside a table cell — a regex like `'recordfail|initrdfail'`, an `||` in a shell fragment — pushes the rest of the row into phantom columns. It reads fine as prose in the diff and is wrong only when rendered, so both a human reviewer and the adversarial lens pass it. Deterministic, runs at **every tier and every magnitude**, and it is a step rather than a lens because no model is needed to evaluate it.

  **The first draft of this check was wrong and the review battery refuted it by measurement.** It compared each row's pipe count against the row that opened the block and declared every mismatch corruption. GFM does not agree: a row with *fewer* cells than the header is spec-legal — empty cells are inserted, and the `| **PART ONE** |` divider row inside a wide table is idiomatic — while only a row with *more* cells loses anything, because the excess is discarded. **39% of the first draft's hits were that legal-and-short class.** A further 15% were files with no delimiter row at all (a scikit-learn tree dump is not a table). The claim "every hit is real" was mine, it was asserted without measuring the direction, and it was false.

  Rebuilt to anchor on the **delimiter row** and report only the lossy direction. Re-measured over the same scope (`find ~/repos -name '*.md'`, excluding `.git` and `node_modules`, 4381 files): **168 hits → 68**, every removed hit in a class the lenses had identified as legal, and each surviving class spot-checked as genuine data loss. Ten fixture cases now pin the behaviour — including 4-backtick fences, `~~~`-versus-``` fences, indented code blocks, tables without leading pipes, and the header/delimiter mismatch that the first draft could not see at all. The first real defect it found sat in *this repo's* own gitignored `memory/`: a `<!-- verify: … || echo FAIL -->` comment inside a table cell, where the unescaped `||` adds two cells and truncates the row. Fixed during the same session's `/curate` — the check found it, and the fix is the `\|` escape the step prescribes.

- **`templates/review-changes.md` — the `Unclassified` report slot** (closes #26). Step 1 has instructed since v1.15.0 that a file matching no tier row be named in the report under "Unclassified". The Step 4 report block had no such section; the word appeared exactly once in the template, in the rule, never in the output. A rule whose output has nowhere to go is silently dropped, which is the failure class the rule was written to prevent. The section now carries **never omit** — an empty one is evidence the check ran, a missing one is indistinguishable from a check that was skipped. Same reasoning added a `Structural pre-check` count line to the summary, so the new step could not repeat the defect.

- **`templates/review-changes.md` — the guarantee-lens invariant** (closes #27). Every file named in the guarantee lens must sit in the HIGH row. The lens is HIGH-gated, so a file it defines a guarantee for that tiers below HIGH has a guarantee that can **never** be checked — and the report renders "no HIGH files changed" as a clean pass. This bites on adoption: the skill is project-local precisely because both the tier table and the guarantee lens name files in your tree, so you rewrite both, independently. In the version shipped here the invariant holds, so the template never demonstrated the constraint it depends on.

- **`templates/curate.md` — writing a verify command** (closes #29). Three rules and a new disposition, at the point where verify comments are introduced.
  - **Avoid `--`; never emit `-->`.** The first draft of this rule, and issue #29 itself, said bare `--` is "not permitted in an HTML comment body". **That is false** — the HTML Standard forbids `<!--`, `-->` and `--!>` inside a comment, not `--`, and CommonMark imposes nothing; the adversarial lens refuted it against both specs. The hazards that *are* real: `-->` truncates the comment, XML/XHTML pipelines reject `--` outright, and — the failure #29 actually observed — a naive extraction regex stops early and returns *zero* commands, so the step examines nothing and completes cleanly. Long flags being the commonest construct in shell, that last one is near-certain. Workarounds in preference order: check the artifact instead of asking the tool, set an env var instead of passing a flag, use the short flag.
  - **No unescaped `|` in a table cell** — GFM splits a row on `|` before parsing inline content, so the idiomatic `&& echo PASS || echo FAIL` truncates the row. This is the same defect the new Step 1.5 detects, and it is currently present in this repo's own memory: two framework patterns that collide.
  - **Guard host-dependent checks** so an unreachable target emits `CANNOT VERIFY: <reason>` rather than a false PASS or a misleading FAIL. Without it, a machine that is merely powered off produces a FAIL every run, and the noise trains the reader to ignore the step. **The guard ships as an explicit `if`, because the first draft shipped `guard && check || echo "CANNOT VERIFY"` and that is inverted**: `C` runs when *either* operand fails, so a reachable host whose check genuinely FAILS was reported as un-checkable — a real defect converted into a shrug, two lines under a rule forbidding exactly that. Found by the adversarial lens; the new fixture could not have found it, since its guard and its CANNOT VERIFY branch are the same condition.
  - **New disposition: CANNOT VERIFY**, added to Step 0 sub-step 5 and to the Step 6 report. The dispositions are now explicitly **ordered**, with the prefix test ahead of the exit-status tests and a stated requirement that a guard exit 0 — otherwise `CANNOT VERIFY` and `ERROR` both match and nothing says which wins. The Step 6 line said "all six numbers" while listing five: `ERROR` had never been in that summary, and this change made the omission load-bearing. Both lenses that read it caught the same defect.

- **`templates/test-fixtures/memory/verified-cannot-verify.md`** (new) and **`templates/test-verify-memory.md`** — the new disposition ships with the fixture that exercises it; 10 fixtures → 11. The guarded command exits 0 and its output contains no `FAIL`, so anything keying on exit status alone scores it as a **pass** — an unreachable check reported as a satisfied one. That is the specific failure the fixture exists to catch, and it is named in the diagnose list. The prefix is `CANNOT VERIFY:`, not `SKIP:` as first drafted: `SKIP` already means "not a state claim, correctly ignored" in this same fixture suite, and shipping two meanings for one token in one protocol is how a disposition gets misread.

- **`templates/README.md`, `templates/physics-tests/README.md`** — **`physics-tests/` is now disclosed as unproven scaffolding** (closes #25, carried forward from the closed #13). Every other template here has been exercised by this repo or a downstream consumer; this family has never been run against a live simulator. The risk was real but recorded only in gitignored `memory/`, i.e. invisible to the adopters it concerns. Disclosed in both places, because an adopter who copies the directory never sees `templates/README.md`. Same category as the Hard Constraint on self-certification: an unexercised artifact passes every check its author thought to run.

### Tooling

- **`scripts/install-global-skills.sh`** — a **relative scan root now resolves against the caller's directory** (closes #24). `cd "$(dirname "$SELF")/.."` runs at line 19, argument parsing at line 28, so `readlink -f` resolved a relative root against the repo root. It usually failed loudly; but where a same-named directory existed under the repo root it scanned the wrong tree and printed `OK — global skills match the tracked source`, indistinguishable from a genuinely clean estate. That is exactly the "a clean estate and an unscanned one are byte-identical output" defect the v1.15.0 review fixed for the non-existent and symlink cases. **Reproduced against a decoy directory before and after**: the pre-fix script reports `scanned 0 … OK` and exits 0; the fixed script scans the caller's tree, finds the seeded inert copy, and exits 1.

- **`.gitignore`** — `memory/` → **`/memory/`**, anchored to the repo root. Unanchored it also matched `templates/test-fixtures/memory/`, so any **new** fixture added there was silently unaddable and showed nothing in `git status`. The ten existing fixtures predate the rule and were unaffected, which is why it went unnoticed for as long as fixtures were not added. Found by dogfooding the new Step 1.5, which reported the new fixture as out of scope. Verified in both directions: the maintainer's root `memory/` is still ignored, and anchoring exposes exactly one file.

- **`templates/review-changes.md` Step 1.5 covers untracked and non-ASCII paths.** The first draft used `git diff` alone, which never lists a file git has not seen — so a brand-new document, where fresh corruption is likeliest, was skipped; found by running the step on this very change. Three lenses then independently found the second half: git renders a non-ASCII path as `"caf\303\251.md"`, which fails `grep '\.md$'`, so the file vanished from **both** the check and the count that exists to detect exactly that. Fixed with `core.quotePath=false`. The count is now also documented as *files in scope*, not files edited.

- **`scripts/install-global-skills.sh` — an empty scan-root argument is now a loud error.** Caught by the adversarial lens as a regression introduced by the #24 fix itself: `--check "$ROOT"` with `ROOT` unset previously skipped the scan block visibly, but after the fix it resolved to `$INVOKED_FROM/` and printed `Scanning …` / `scanned 0` / `OK`, exit 0 — a confident report about a tree nobody asked to scan. The same defect class the fix was closing, re-created one line away from it.

### Not done

- **#23** (nothing detects `templates/*.md` ↔ `.claude/skills/*/SKILL.md` drift) stays open, per its own gate in `memory/hypothesis-log.md` H-002. <!-- Correction, v1.20.0: this reading was wrong. The gate is "the next template edit lands in only one of the two files", and it had already fired twice — v1.15.0 and v1.17.0 — both before this release. What that gate asks is whether the two files drift when nobody is watching, and the answer was already recorded in H-002; this entry re-derived it from the issue text, where the firings are not recorded. Built in v1.20.0. -->
   This release edited both files for every template it touched, but *deliberately*, having read the issue first — that is not a sample of whether they stay in sync unattended, and closing on it would be scoring a test whose answer was known in advance. For whoever builds it: the normalization is to strip the template's H1 **and its `<!-- SAVE AS: … -->` block** (14–27 lines, holding the frontmatter that `SKILL.md` carries as real YAML), after which four of five skills are byte-identical and `audit-context` differs only in `→` versus `->`.

- **Two pre-existing defects in `scripts/install-global-skills.sh`** were found by the shell lens and are filed rather than fixed here, to keep this change to its issues: `find`'s stderr is discarded, so an unreadable subtree reports `scanned 0 … OK` instead of an error; and the newline-delimited `find` loop splits a path containing a newline into two bogus FAIL lines that also defeat the self-exclusion check.

### Corrections to earlier entries

- **v1.15.0's `install-global-skills.sh` note claimed the relative scan-root case was fixed. It was not** — the symlink and non-existent cases were, but argument-parsing order was never changed. Corrected in place below; the real fix is in this release.

## v1.18.0 (2026-08-08)

MINOR — new **`update-drift`** skill: the framework-drift check, promoted from a copy-paste prompt to an installable skill. **Adopter action: install it** (`scripts/install-global-skills.sh`) — user-global, like `curate` and `audit-context`. Nothing breaks if you don't; `adopt.md` §3 still works as a prompt.

### Templates

- **`templates/update-drift.md`** (new) — Promotes `adopt.md` §3 *"Update — am I behind?"* into a skill. Of adopt.md's three prompts, §3 is the only one that fires **repeatedly** — assess and adopt fire once per project — which is what earns it a slot under the cadence rule in `docs/GUIDE.md`.

  Four things the prompt left out, each drawn from a real failure observed while running the workflow by hand across nine releases:

  - **Stamp-shape tolerance.** The prompt says "check the project file for the version line." Six shapes are in the wild, and a matcher keyed to one reports an *unstamped project* when the stamp is merely written differently — indistinguishable from "no framework adopted here." Step 0 ships a wide separator class and requires reporting stamps by file and line. It also handles projects pinning **more than one** framework, which the prompt assumed away.
  - **A four-way triage that forces a recorded reason.** *Adopt / decline-with-reason / not-applicable / already-in-force.* The prompt asked only "does this apply?", which invites a yes/no and loses the reasoning — and a decline without a recorded reason is re-derived next session, possibly differently. **"Already in force" is the outcome people forget**: a user-global skill updated outside the repo is current without anything in the repo changing, while the project file may still describe it wrongly. That case produced a real documentation correction in an adopter this week.
  - **The surfaces `git diff` cannot see.** `.claude/skills/`, `memory/`, `docs/work-items/` are gitignored in adopter repos, so a drift check driven by `git status` reports them unchanged because they are *invisible*, not because they are current.
  - **Verify by execution, not by reading.** A release's claims about behaviour are claims, and adopting one is adopting whatever is wrong with it. Prose describing a check is routinely wrong in ways that survive several readings by its own author.

  Stops before editing normative surfaces, and refuses to bump a stamp until the changes it describes have landed — a stamp running ahead of its content silences the check that would have caught the gap.

- **`templates/README.md`** — Naming map row and description, both carrying **user-global, never project-local**.

### Docs

- **`adopt.md`** — §3 now points at the skill and states why it exists, keeping the prompt as the portable fallback for tools with no skill mechanism.

### Tooling

- **`templates/update-drift.md`, `.claude/skills/update-drift/SKILL.md`** — Step 0's six stamp-shape examples now use `<framework>` / `vX.Y.Z` placeholders instead of real versions. Found by this release's own version sweep, which returned them as six hits to re-triage: what the examples illustrate is the **separator** — emphasis before or after the colon, a parenthetical, the word `framework` — not the number, so real versions there buy nothing and cost a triage pass every release. Same defect class as the hardcoded version the v1.14.0 `release.md` fix removed.
- **`scripts/install-global-skills.sh`** — `update-drift` added to `GLOBAL_SKILLS`. Worth stating plainly: that list is a **hardcoded discovery surface**, and a new global skill absent from it is invisible to both the installer and the inert-copy estate scan — the script would have reported a clean estate while ignoring the skill entirely. Verified by running `--check` before the change (correctly FAILs: specified but not installed) and after installing (clean).

### Verification

Written per the skill's own Step 4 — claims executed, not read. Lint suite passes including rule 4 (installed skills loadable). Step 0's grep was run against a real two-stamp project file and returns both stamps by line number. Every path the skill names resolves on disk.

### Versioning rationale

MINOR. Rule 1 does not fire — nothing breaks and no adopter must act to keep working. Rule 2 fires: a new template adopters install. Direct precedent: v1.13.0 (`release.md`) and v1.12.0 (`review-changes.md`), both MINOR for the same reason.

### Provenance

Prompted by external feedback (Raoul Grouls, [raoulg/codestyle](https://github.com/raoulg/codestyle)) asking whether the framework could be delivered as a skill with planning state in a `.yml`. Two parts of that were checked and declined. codestyle delivers via an **MCP server** plus markdown, not skills, and its only YAML is `.lefthook.yml` (pre-commit hooks), not planning state — so there was no planning-yml pattern to copy. The MCP delivery model had already been evaluated and declined in v1.13.1 (content is per-project by definition; file-based memory in git is what makes it reviewable), and that still holds. The **skill** half was the good idea, and it had a spec sitting unbuilt in `adopt.md` §3.

---

## v1.17.0 (2026-08-08)

MINOR — gotcha log entries get a length rule: **2-3 lines, the lesson and the action, not the narrative of the session that found it.** If an entry needs a page, that is the signal it belongs in a topic file or an ADR. **Existing adopters: re-install `curate` to pick this up.** Nothing breaks if you don't; entries just keep growing.

### Normative surfaces

- `templates/gotcha-log.md` — the rule added to the entry template comment. Worked examples unchanged.
- `templates/curate.md` Step 1, and the tracked reference install at `.claude/skills/curate/SKILL.md` — the same rule where entries are actually written, plus an explicit "new entries only; retrofitting the existing log is a separate, engineer-approved decision."

### Why this exists

An agent writing a gotcha log defaults to far more detail than is useful. Measured on this repo: median 255 words per entry against the 104- and 185-word worked examples the template ships — so entries drift longer than the template's own examples teach. The cost recurs, because a log is re-read in full on every load, and the surplus detail is disproportionately the specifics that don't generalise.

### Attempted and reverted: a longer version of the same rule

The first draft added a cut-list — "cut how you found it, **what you ruled out**, **who noticed**" — and shortened both worked examples. A three-lens review battery refuted it and it was reverted rather than patched. Four separate defects, each worth recording because each is a way this kind of edit fails:

- **"who noticed" contradicted `templates/coordination.md`**, which *mandates* tagging entries with a contributor handle, and `docs/GUIDE.md`, which uses those handles for a promotion rule ("a gotcha in two contributors' sessions is as strong a signal as three recurrences"). Stripping the handle would have silently disabled that rule.
- **"what you ruled out" contradicted `docs/GUIDE.md`'s dead-ends guidance** — "the gotcha log captures what you *tried and walked away from*" — which is the same content under a different name.
- **The shortened examples lost their only concrete commands** (`ProtectHome=read-only`, `systemctl start` / `docker run` / CI trigger) and replaced a working verify command with an empty `<!-- verify: -->`, which `curate` Step 0.5 runs and reports as **ERROR**. The template would have shipped a permanent false positive.
- **It ran 329 words to enforce a 100-word cap**, on surfaces loaded every session.

The shipped rule is three lines and adds no cut-list. Its line budget is 2-3 lines to match `docs/GUIDE.md`, which already said so in two places — the first draft said "three or four" and contradicted it.

### Versioning rationale

Rule 1 does not fire — no consumer must act. Rule 2 gives MINOR: a new documented convention that changes agent behaviour, which the bump table lists under MINOR. Follows v1.11.0, also MINOR for new documented principles. Not the v1.16.1 PATCH precedent — that covered *defect fixes* inside shipped skill prompts, not a new rule.

## v1.16.2 (2026-08-08)

PATCH — three of the maintainer's private repositories were named in shipped files. Removed and replaced with neutral placeholders. **No action required**: nothing changed except example text, and an adopter who never re-installs keeps working behaviour identical.

### Normative surfaces

- `templates/audit-context.md` and the tracked reference install at `.claude/skills/audit-context/SKILL.md` — Step 4's rung-4 worked example used a real private repository name. Renamed to the placeholder `SiblingRepo`. The rule, the rungs and the matching behaviour are unchanged; only the name in the example differs.

### Documentation

- `docs/decisions/ADR-001-in-repo-memory-over-auto-memory.md` — the auto-memory path example now reads `C--local-dev-<project>/memory/`.
- `CHANGELOG.md` — the v1.11.0 origin note no longer gives a private repository path.

Public siblings (`agent-ready-papers`, `augur`, `podcast-generator`) are deliberately retained; that decision is recorded under v1.14.0.

### Why a release for an example rename

The names entered *after* the v1.14.0 de-identification pass, while writing the v1.15.x Step 4 examples — real repositories are the examples nearest to hand. A one-off sweep cleans; it does not prevent. No check currently guards this boundary, so the same thing can happen again on the next release that adds an example.

### Versioning rationale

Rule 1 does not fire — no consumer must act. Rule 2 gives PATCH: no new artifact, changes confined to existing ones. Follows the v1.10.1 doc-only precedent and v1.16.1, also a PATCH for edits inside shipped skill prompts.

## v1.16.1 (2026-08-08)

PATCH — two skill-prompt defects fixed, both found by running the framework's own review battery on itself. **Existing adopters: re-install `curate` and `review-changes` to pick these up.** Nothing breaks if you don't; you keep the old behavior.

### `review-changes` — the adversarial lens contradicted itself (#30)

The lens prompt said `Default stance: refuted=true` and, in the same breath, `Only mark as REFUTED if you find a concrete problem`. Those set opposite defaults. A capable model resolves the ambiguity sensibly; a weaker one may not, and this framework is tool-agnostic by constraint — ambiguity in a shipped procedure is a portability defect, not a style issue.

Now one stance, stated once: go in assuming the change is refutable, report REFUTED with a concrete failure, report NOT REFUTED only after a thorough attempt fails to produce one.

**The wording matters more than it looks, and two attempts got it wrong.** The first removed the contradiction by deleting *both* halves — which dropped the only concreteness gate on REFUTED and left the surrounding text pushing hard toward refuting. That is a loosening in the false-positive direction: the same failure v1.15.1 had just finished removing from `audit-context` Step 4. The second added a gate phrased as *"name the input that triggers it"* — unachievable for a static contradiction between two prose files, which is the dominant defect class in a framework that ships prose. It would have suppressed every finding the review battery actually produces. The shipped text names contradictions explicitly and says not to withhold one for lacking a repro.

### `curate` — Step 0.6 scanned a path this framework does not use (#31)

Step 0.6 read only `docs/hypothesis-log.md`. Step 1 of the same skill already handled the dual path correctly for the gotcha log; Step 0.6 never got the same treatment. Under this framework's own in-repo-`memory/` Hard Constraint, `memory/hypothesis-log.md` is where the file belongs — so the step looked in the one place it would not be.

Observed here: this repo's hypothesis log has an open entry whose `Review by:` condition fired on 2026-08-08, and `/curate` would never have surfaced it. It was found by hand. That is precisely the failure the step exists to prevent.

Step 0.6 now checks **both** paths unconditionally, which is correct wherever a project actually keeps the file.

### Attempted and reverted: a wider sweep

Issue #31 also asked for a sweep for the same single-path defect elsewhere. The obvious candidate — `audit-context` Step 5's `every topic file in memory/` — was changed to name a `docs/` alternative, and then **reverted**, because `docs/*.md` as the topic-file location is not a thing this framework defines: the naming map has no topic-file row, and `docs/GUIDE.md` states that for a tool without auto-memory everything goes into the project file. Applied to this repo it would have reported all 12 files in `docs/*.md` — the guide, the rationale doc, ten essays — as orphaned topic files.

The real question is now **issue #32**: what should Step 5 do when the project's tool has no Layer 3 at all? Three candidate answers are recorded there; none is obviously right, and guessing produced something worse than the bug.

### Consumer notes

- **New adopters**: nothing to do — the templates carry the fixes.
- **Existing adopters**: re-install `curate` (user-global) and `review-changes` (project-local). No action required to keep working; the old copies behave as before.
- No memory-layout, step-numbering, or naming-map changes. `curate` Steps 0-6 and `audit-context` Steps 1-8 are unchanged in structure.

### Versioning rationale

Rule 1 does not fire — no existing consumer must act to stay working. Rule 2: no new artifact; both changes are refinements confined to existing templates → PATCH. Direct precedent: the v1.13.0 entry records the structurally identical `curate` Step 0.2 fix as *"would have been PATCH on its own (refinement of an existing template)"*.

## v1.16.0 (2026-08-08)

MINOR — a magnitude gate for `review-changes`, so a small diff no longer spawns the full lens battery. **Adopter action: none.** Existing installs keep working; re-install the project-local skill to pick up the gate. No memory-layout or template-structure changes.

### The problem

`review-changes` picked depth from **path** alone. Any diff touching `templates/**` or `.claude/skills/**` got 3–4 concurrent review subagents, each re-establishing context from zero — whether the change was a full template rewrite or a two-line typo fix. Measured against this repo's last 40 commits, **12 were under 20 lines and touched no dangerous path**, and every one of them paid for four reviewers.

### The gate, and why the exceptions come first

Step 1 gains a magnitude gate: under 20 changed lines gets one adversarial pass, 20–200 keeps the path tier, over 200 gets the full battery regardless of tier.

The exceptions are stated **before** the size rule and override it, because the changes most likely to cause harm are the ones smallest by line count:

- `.gitignore` — one line here has exposed private content in a public repo
- Renames, moves, and permission changes — `git diff --stat` reports these as **zero insertions and zero deletions**
- Binary files and submodule pointers — the other two members of the zero-line class
- Any shell script or executable, in `scripts/**` or `tests/**` — code that runs on someone else's machine, and shell breaks in one character
- Any non-frontmatter edit under `.claude/skills/**` — a defect there ships to every install derived from it
- **Any diff that removes or loosens a check** — loosenings are characteristically a handful of lines, and this is the class the seeded-true-positives rule exists for

Step 1 now also runs `git diff --summary`. `--stat` alone cannot see a mode change, a rename, a submodule, or a binary — three of those are carve-outs, and a carve-out you cannot observe is not in force.

Size means the whole change that will land: staged, unstaged, **and local commits not yet pushed**, with a stated fallback for a branch with no upstream. Line count is a weak proxy in these one-sentence-per-line templates, so the gate says plainly that when the count and your read of the change disagree, the count is wrong.

The trimmed pass still runs in a **fresh context**. Reviewing your own edit in the context that produced it is the self-certification failure the skill exists to prevent; the saving comes from one independent reviewer instead of four, not from dropping independence.

### Measured

Against this repo's last 40 commits: **12 trimmed** from four lenses to one, **6 small commits correctly held at full depth** by a carve-out, 7 at or over 200 lines unaffected. The carve-outs catch a third of all small commits, so they are load-bearing rather than decorative. That ratio reflects this repo's commit pattern; a project that works in larger chunks will see less.

### Also in this release

- `templates/README.md`, `CLAUDE.md`, and `docs/GUIDE.md` each described review depth as path-driven only. All three now mention the gate — they were describing behavior that no longer matched the skill.
- `tests/fixtures/reference-integrity/refcheck.py` (maintainer-only, not templatized) — four defects fixed in the Step 4 test oracle: a rule classifying any lowercase top-level `.json` as runtime state, so `package.json`, `tsconfig.json` and `package-lock.json` read as correctly-absent; unhandled `PermissionError` / `UnicodeDecodeError` / `NotADirectoryError` killing a run mid-audit; exit 0 when zero documents were read, indistinguishable from a clean audit; and rung-4 coverage now disclosed as a fact (`scanned N sibling repositories`) rather than left implicit. A wrong oracle certifies wrong prose, so these harden the sensitivity harness that gates Step 4 changes.

### Attempted and shelved: `refcheck.py` as the Step 4 runtime

Promoting the reference-integrity script from test oracle to the actual runtime for `audit-context` Step 4 was built, reviewed twice, and unwound. Recorded here so it is not rediscovered cold.

The idea holds — the model walking ~70 references through four resolution rungs, including a traversal of every sibling repository, is the most expensive step in the framework, and a script gives every model the same answer. It failed on **distribution**, not design:

- `scripts/install-global-skills.sh` copies only `SKILL.md`. A user-global skill cannot depend on a repo-relative script, so Step 4 would have been un-runnable in every adopter repo while the prose that made it portable was deleted.
- The manual fallback written to cover that case carried the resolution rungs but omitted the report-shape split — silently reproducing the v1.15.0 defect that v1.15.1 had just fixed.

The general lesson: **determinism is a portability win only for code that travels.** Nothing deterministic currently ships to adopters at all — `scripts/` holds one Claude-Code-specific installer and `adopt.md` scaffolds nothing executable. That gap is the prerequisite for any future attempt. Design record in `docs/work-items/model-fit.md`; a note in the script's own docstring points there.

### Versioning rationale

Rule 1 does not fire — no existing consumer must act. Rule 2 does: the magnitude gate is a new documented behavior in a normative template. MINOR, following the `v1.12.0` precedent that shipped `review-changes.md` itself, and above the `v1.10.1` doc-only-is-PATCH line.

## v1.15.1 (2026-08-06)

PATCH — `audit-context` Step 4, plus the first committed test fixture for it. Adopter action: re-install the global skill (`scripts/install-global-skills.sh`). No template or memory-layout changes.

### The failure this fixes

Step 4 put **139 items** in front of a human on one adopter repo — 47 reports plus 92 references labelled "written stale" — and **none of the 47 was real**. It was the second consecutive audit of that repo to find nothing, which is the signal that the check, not the repo, is broken. After this release the same documents yield **12 findings**, with 129 references enumerated as resolved-below-rung-1 and 1 asserted-absent.

Both numbers come from `tests/fixtures/reference-integrity/refcheck.py`, which implements the old rules under `--legacy`, so the "before" is re-derivable rather than remembered. That matters here: the first attempt at this fix quoted a before-number that no committed instrument could reproduce.

### The central defect was a sentence, not a mechanism

*"A path that resolved at rung 2 is still written stale and worth correcting."* Two populations resolve at rung 2 — a file that **moved** (decay), and prose naming a file by its meaningful suffix under an established base (**house style**). Nothing about a single reference separates them.

A first attempt classified each *document* by the share of its references resolving at rung 1 and suppressed fragments below a cut-off. **That was withdrawn before release**, because an adversarial fixture showed it was worse than the problem: on the repo it was calibrated against no document crossed the cut-off, so the "list the outliers" branch was dead code and the rule was 100% suppression; it created a blind band where a 4-reference document with one stale fragment can never cross; and it hid **deletions**, because where a same-suffix twin survives in another package, deleting one file *reduced* the report by downgrading a collision to a silent resolution.

The shipped fix suppresses nothing. Output splits into **findings** (unresolved and collisions), **resolved below rung 1** (every weak resolution, enumerated with what it matched, so a wrong-twin match is visible), and **skipped as asserted-absent**. No constant, no blind band, nothing hidden.

### Six mechanical defects

- **Rung 3 joined exactly instead of suffix-matching inside the sibling** — "SiblingRepo's `deploy_filters.sh`" is `SiblingRepo/scripts/deploy_filters.sh`.
- **Rung 3 did not carry rung 2's collision rule** across with its matching, so two sibling files matching one fragment came back as a clean hit.
- **Rung 3 outranked rung 4**, letting a neighbour claim a file the audited repo's own runtime writes — a provenance that is simply false.
- **The cross-repo marker was a substring, and a path could mark itself** — "infrastructure" marked a repo called `infra`, and `docs/DEPLOY.md` marked a sibling repo named `docs`, after which any broken `docs/X.md` resolved next door.
- **No extension whitelist** — every dotted identifier (`re.sub`, `json.dumps`), bare domain (`storm.mg`) and version number (`3.1`) became a phantom reference. 20 of them on the measured repo.
- **Sibling discovery globbed one nesting depth**, missing repos at `~/repos/<repo>` when the audited repo sits at `~/repos/<org>/<repo>`.

Deletion markers (`> **Deleted**:`, `~~struck~~`) now join `! test -f` as assertions of absence — but **scoped to the marked span, not the line**. Line-scoping was itself a regression: it silently dropped 4 references on 2 lines of the measured repo, 3 of them load-bearing files, because session logs use `~~done~~` as their completion convention and so carry strikethrough on their densest reference lines.

### Guardrails

Because this makes the step **more permissive**, and the evidence for that is a run that found nothing — which measures specificity and cannot measure sensitivity — the release ships a fixture instead of a claim:

- `tests/fixtures/reference-integrity/run.sh` seeds **11 genuine breaks** and **5 cases that must stay silent**, and asserts all 16. Crucially it seeds the failures the change newly *permits* (a deletion with a surviving twin, a path that supplies its own marker, an unlisted extension, an ambiguous cross-repo match), not just the ones it was designed to preserve. The first attempt's fixture tested only the latter and passed 7/7 while carrying six defects.
- Step 4 now requires reporting **what the extractor dropped** — extensions present in the tree but absent from the whitelist — because a skip is the one outcome with no rung to name.
- **Zero is not the target.** Instructional placeholders and files a runbook tells you to create are meant not to resolve; a change driving the count to zero has disabled the check.

## v1.15.0 (2026-08-06)

> **Added retroactively 2026-08-25 (#78).** `curate` sub-step 8's formatter-padding check shipped in this release (`7002a26`, 2026-08-06) and was never given a changelog entry. It is present in every tag from `v1.15.0` onward, so adopters pinned at or above this version already have it — but the project file tells every session to triage drift against this file, and `/update-drift` does exactly that, so the change was unreachable by the route the framework prescribes. An adopter found it only by reading the installed skill body after a human asked whether it had been solved upstream. Logged here so the CHANGELOG route reaches it.
>
> **What it does**: before proposing any content cut for a project file over budget, measure the de-padded size. A markdown formatter pads table cells to align columns; the budget is counted in characters, so that padding is charged in full against it every session. Two projects measured: 12,685 chars (35% of 36.3k) and 21,030 chars (61% of 34.7k), both content-identical after de-padding.

Skill **scope** becomes a framework decision rather than an adopter guess: `curate` and `audit-context` install user-globally, `review-changes` and `release` stay project-local, and the reference installs in `.claude/skills/` become tracked so a global install can be derived from something versioned. Plus the `audit-context` step that closes the loop `adopt.md` §3 opened. MINOR — new artifact (`scripts/install-global-skills.sh`), new lint rule, new skill step; nothing existing breaks, but adopters have real work to do.

### The failure this fixes

A user-global skill **shadows** a project-local one of the same name — it wins, silently, with no merge and no warning. That fact appeared nowhere in this framework, while `docs/GUIDE.md`, `adopt.md`, and `templates/README.md` all instructed adopters to install every skill *project-locally*. The result across one adopter estate: **45 shadowed local copies in 23 repos**, each reading as the authoritative version while never being loaded, and each free to drift from the copy actually in use. Three of them had diverged in three different directions before anyone noticed. Separately, the only frontmatter-correct copies of these skills lived in this repo's **gitignored** `.claude/`, so the canonical artifact was invisible to git since the initial commit, and had drifted from `templates/` without anything able to detect it.

### Docs
- **`docs/GUIDE.md`** — New `### Where a skill lives: user-global or project-local` under The Documentation Rhythm. States the shadowing rule and the consequence that follows from it: installing globally *forecloses* per-repo variants, so the question is not "is this generic today?" but "will any repo ever need its own version?" Ships the per-skill scope table, the two safety rules (derive globals from a tracked source; never leave an inert local copy), and a measurable generic-vs-specific test — count references to paths that exist in only one repo. The four install paragraphs above it were rescoped to match; they had all said project-local. TOC updated.
- **`adopt.md`** — STEP 6 rewritten. Installs `curate`/`audit-context` to `~/.claude/skills/`, and explicitly forbids copying `templates/*.md` into a `SKILL.md` path: those carry their frontmatter *inside* a `<!-- SAVE AS: -->` comment, so a verbatim copy has no frontmatter and never registers. One adopter shipped three skills that way and none had ever loaded. Also: if a global install already exists, do not create a local copy.
- **`templates/README.md`** — Naming map and descriptions carry the scope for **all five** skills, including "project-local, never global" for `review-changes`. This took two passes: the first gave three of the five a scope marker and left `release.md` and `test-verify-memory.md` reading "save as `.claude/skills/…`" with no scope — the exact guess this release exists to remove — and the naming *map* row for `test-verify-memory` kept the bare path even after its prose bullet was fixed. The table is the surface adopters copy from; a scope stated only in the prose below it is not stated.
- **`CLAUDE.md`** — New Hard Constraint stating the shadowing rule and the two normative consequences; new Before You Start row routing skill moves through the new script. The architecture diagram still labelled `.claude/` "gitignored — not shipped", contradicting both the new Hard Constraint and the not-shipped table in the very next section; `scripts/` was absent from the diagram and from Key Paths entirely. Both fixed — a new shipped directory has to appear in the map an agent orients from, or it does not exist.
- **`docs/GUIDE.md`** — The `audit-context` capability list had gone stale against this same unreleased version: it omitted Step 6 (framework version drift) and still said "topic file reachability" for what is now topic-file *and work-item* reachability. The scope table gained a `test-verify-memory` row — `scripts/install-global-skills.sh` had been treating it as project-local while the table that is supposed to be normative did not list it at all.

### Templates
- **`templates/audit-context.md`** — Two additions. **Step 4** gains three false-positive exclusion classes (cross-repo paths; negated `! test -f` assertions inside `<!-- verify: -->` comments; runtime state absent from a dev checkout), which existed only in this repo's live skill and had never been promoted upstream — so every adopter installing from `templates/` got the version that cries wolf. **New Step 6, Framework version drift**, closing the loop `adopt.md` §3 opens: it compares the project's stamp against this changelog. It explicitly refuses to assume one stamp format — at least four are in use in the wild (`agent-ready-projects: v…`, `framework: agent-ready-projects v…`, a bullet, and prose; two further shapes were found after that count was written) and a matcher keyed to one reports an *unstamped* project when the stamp is merely written differently. It also treats "reviewed and declined" as current rather than stale. Steps renumbered 6→7, 7→8; `review-changes`' guarantee lens updated to match.

  **Step 4 was then rewritten again**, after running the new version against a real adopter repo. The per-class exclusions were the wrong shape: every class keyed on a *fully-qualified* path, and almost no reference in prose is fully qualified. The audit flagged 9 broken references and **all 9 were false** — 4 cross-repo paths written as bare basenames (no repo prefix for class 1 to check), 2 runtime-state files written bare (class 3 matched only `data/<name>.json`), and 3 path *fragments* of files that exist (`models/temporal.py` for `src/models/temporal.py`), a shape no class covered at all. Pattern matching is replaced by a **resolution order**: try the path as written, then as a path *suffix* of a file in this repo, then in a sibling repo, then as runtime state (gitignored **and** generated at runtime is sufficient — reaching the deployment host is confirmation, not a requirement). Negated `! test -f` assertions are decided *first*, before the order runs, because they turn on the reference's intent rather than on whether the path resolves — an earlier draft placed them last and justified it with "they fail all four resolutions by design", which is simply false: `! test -f docs/OLD.md` resolves at rung 2 the moment any `archive/OLD.md` exists. Two rules keep the loosening honest: **a rung you cannot run is not a pass** (no sibling repos, a sandboxed agent, an unreachable host → report *unresolved* and name the rung, never suppress and never confirm), and a path that resolved below rung 1 is still written stale and gets reported as such. The trade is stated plainly in the step itself — this is a strictly *more permissive* check that buys specificity with sensitivity, which is right for a check nobody trusts but is not a free improvement. Also fixes the grammar bug the third class introduced ("three classes … **both** recurred").

- **`templates/review-changes.md`** — Risk tiers had no row for `.claude/skills/*` or `scripts/*`, both of which this release turns into shipped content, and no defined behaviour when a changed file matched no row at all — so new shipped surfaces were reviewed at whatever tier something else in the diff happened to trigger. The HIGH row is now stated as *the normative surface* and carries `adopt.md` and `/README.md` (which `CLAUDE.md` names normative but no tier listed), plus `scripts/**`, `.claude/skills/**`, and `.gitignore` — that last one because a single line there decides what is published at all, and in this very release a `.gitignore` change published private repo names into a public repo. The glob semantics are now stated rather than assumed: `**` crosses directory levels, a leading `/` anchors, and the most specific pattern wins. The first draft wrote `.claude/skills/*`, which under the table's own semantics matches the *directory* and not the `SKILL.md` inside it — the row was decorative, and the two skill files in this diff were only reviewed at HIGH because a template happened to change alongside them. Unmatched files default to MEDIUM, are named under "Unclassified" even when a HIGH file makes the tier moot, and escalate to HIGH if they are executable or copied into an adopter's tree. The guarantee lens gains entries for `adopt.md` and `scripts/*.sh`.

### Tooling
- **`scripts/install-global-skills.sh`** (new) — Installs the global skills *from* the tracked `.claude/skills/`, verifies they match, asserts no project-local-only skill has been installed globally, and with a root argument scans an estate for inert local copies. Hostile-repo tested against 20+ repos including ones with lockfiles and vendored trees: found 45 real issues, now returns clean. `_archive/` is excluded by design and is **not** scanned; copies there are left alone deliberately.
- **`tests/lint/run.sh`** — New rule `[4/5] installed skills are loadable`: every `.claude/skills/*/` has a `SKILL.md`, opens with frontmatter, and its `name:` matches the directory. Rule 3 checks that a *template* carries installable frontmatter; nothing checked that an *install* converted it. Verified against all three real defect shapes (missing `SKILL.md`, template copied verbatim, `name:` mismatch) rather than only against a passing tree.
- **`.gitignore`** — `.claude/` → `.claude/*` + `!.claude/skills/`. The reference installs are the framework's own dogfooding and the copy adopters install from, not maintainer-local state; `memory/` and `settings.local.json` stay ignored.

### Adopter notes

**Existing adopters, act on this:** if you installed `curate` or `audit-context` project-locally *and* have a global copy, the local one is inert — delete it, don't reconcile it. Verify with `scripts/install-global-skills.sh --check <your repo root>`. If you have no global copy, install one from `.claude/skills/` rather than converting the template by hand. If you customized a local `curate`, that customization has not been in effect; move the content to your project file instead.

**`review-changes` must not be installed globally.** Its risk tiers and guarantee lens name files in a specific tree; one global copy would silently disable every repo's own.

### Versioning rationale

MINOR. Rule 1 does not fire — nothing breaks and no adopter *must* act to keep working, though many should. Rule 2 fires three times over: a new shipped script, a new lint rule, and a new step in a shipped skill are each new artifacts or new behavior under the v1.10.1 precedent. The `.gitignore` change is packaging, not content, and would not have justified a bump alone.

### Review notes

A full 4-lens `/review-changes` battery **was** run on the first draft of this change, and found the change shipping the very failures it describes. All fixed here; the numbers are recorded because the pattern is the point.

- **The commit re-introduced private repo names into a public repo.** `.claude/skills/audit-context/SKILL.md` named three sibling projects; the *template* version of the same passage had been correctly de-identified in v1.14.0. Tracking a previously-gitignored file published content that had never been reviewed as public. Fixed by de-identifying the tracked skill and amending rather than following up — a later commit does not remove names from history.
- **The tracked `release` skill was committed already stale** — pre-v1.14.0 content, missing the version-agnostic sweep. The premise of the change is that tracking makes drift visible; it committed a drifted artifact and no check could see it. Resynced.
- **`adopt.md` STEP 6 was unexecutable as written**: it named a bare relative path with no URL while forbidding the only previously-available route. The adopt prompt reaches agents over GitHub URLs with no clone step, so an agent following it literally could install nothing. Raw URLs added.
- **Three surfaces still stated the old policy**: `docs/GUIDE.md`'s tool-specific concept map, both skill templates' `SAVE AS:` headers, and `CLAUDE.md`'s "what is intentionally not shipped" table — the last actively contradicting the Hard Constraint two sections above it. A policy change lands in more places than the paragraph that states it.
- **`install-global-skills.sh` reproduced its own target failure**: `--check` exited 0 on a scan root that did not exist or was a symlink — a clean estate and an unscanned one were byte-identical output. A symlinked global install compared byte-identical to itself, making drift structurally undetectable, which is the exact configuration the script exists to replace. Both fixed, plus `pwd -P` (a symlinked invocation flagged the framework's own tracked skills as inert and told you to delete them).

  **Correction (v1.19.0):** this entry originally also claimed the *relative* scan-root case was fixed. It was not. The `cd` still preceded argument parsing, so a relative root kept resolving against the repo root; see issue #24 and the v1.19.0 entry. The claim stood for four releases because nothing re-ran the case it described — the same shape as the defect it was describing.
- **Lint rule 4 passed unclosed frontmatter** — the fields were harvested from the body, so a file that cannot register scored green — and false-failed on `name: "quoted"`, a trailing space, and CRLF checkouts. A Windows adopter would have seen every skill fail with a message naming the wrong cause.

The lens findings that produced this list were each verified by reproduction before being accepted, and each fix was re-tested against the reproduction rather than against a clean tree. Two lens claims were **not** accepted: that the `${hit%…}` expansion and the process-substitution `ISSUES` counter were buggy — both were traced and found correct.

A **second** battery was then run on the Step 4 rewrite and the tier-table change, and found the same shape a third time: the fix for a cries-wolf check had itself become a check that could never fire. Basename matching would have silently resolved a deleted `.claude/skills/curate/SKILL.md` against any other `SKILL.md` in the tree — the precise defect this release exists to make visible. An unrunnable rung had no defined disposition, so the step could read as either "report everything as before" or "never report anything", with nothing in the text choosing. `.gitignore` matched no tier row at all. And the changelog's own justification for the negation rule was false. All fixed above. Two findings were **not** accepted: that `README.md` and `scripts/` are wrong to put at HIGH in an adopter-facing template — anchoring `/README.md` addresses the real ambiguity, and an adopter whose `scripts/` is ordinary build tooling can retier it, which is why the skill is project-local by design.

**That gap is now closed, and closing it changed the artifact.** The Step 4 rewrite was executed verbatim over **1877 real path references in 26 repos**, against **311 seeded genuine breaks** chosen to be adversarial — paths that do not exist but whose basename does exist elsewhere in the same tree. The first run **refuted** it at 96.6%: 10 real breaks slipped through, and none was noise. Eight came from rung 4 treating *gitignored* as sufficient — one repo gitignores `.claude/`, so every fabricated path under it resolved, including a literal `ZZ-DEFINITELY-GONE.md`; the text said "gitignored **and** generated at runtime" but gave no way to establish the second half, so the checkable half won. Two came from rung 3 having no cross-repo marker, letting a bare `.claude/README.md` resolve against a neighbouring repo by coincidence. A third defect surfaced from ground-truthing the reported breaks: rung 2 searching the git *index* rather than the working tree made four live references in this very repo report broken, because `memory/` is gitignored — this framework's own recommended setup.

All three are fixed in the shipped text, each re-validated by re-running: **311/311 seeded breaks caught**, with 54.3% of real references resolving as written, 24.7% resolving only as a fragment (reported as *written stale* rather than broken — these are the references the old check called broken one hundred percent of the time), and 20.9% reported. What remains unmeasured is precision on that 20.9%; spot-checking found every sampled break genuine once the index bug was fixed, but no exhaustive audit was done. That is a smaller claim than the one that was open.

Worth recording for the versioning rationale, because it is the reusable part: two full review batteries read this text closely and found neither the gitignore hole nor the index bug. **Running the artifact found all three defects in one pass.** For a procedural artifact, execution is not a nice-to-have on top of review — it is a different instrument that sees a different class of defect.

Also corrected in this pass: GUIDE.md now records that directory-scoped skills are *namespaced* (`apps/web:curate`), not shadowed, so the blanket "a local copy is inert" claim does not hold in monorepos.

---

## v1.14.0 (2026-08-03)

New **Verification Hooks** section in `docs/GUIDE.md` — the deterministic counterpart to session hooks, closing the edit → check → fix loop without a human relaying the error. Plus a release-skill fix for the class of staleness that let two templates sit three minors behind, and a full de-identification pass over this public repo. MINOR — new concept and new skill behavior, nothing breaks.

### Docs
- **`docs/GUIDE.md`** — New `## Verification Hooks` section, placed after Session Hooks (orientation at session start; verification at edit end). Covers what the mechanism buys (the agent carries its own error message, correcting while the reasoning that produced the bug is still in context), a fast/diagnostic/actionable test for what's worth wiring, three failure modes — the silent hook, the green-at-any-cost loop where the agent weakens the check rather than the code, and the tightened leash — and the rule that hook output feeds the gotcha log only when it surprised you or recurred. Tool-support table states the honest limit: most tools have no native mechanism, and an instruction is a request where a hook is a guarantee. Added to the TOC and to the concept-mapping table.

### Templates
- **`templates/project-file.md`, `templates/coordination.md`** — Framework stamp corrected from `v1.10.0` to the current version. Both had been stuck since v1.10.0 while the repo moved three minors ahead. The consequence was adopter-facing and self-inflicted: `project-file.md`'s own "Before You Start" table tells the agent to compare that stamp against this changelog and surface drift. An adopter scaffolding from the template got current template *content* carrying a three-minor-old *stamp*, so their first session reported drift against files that were in fact up to date.
- **`templates/release.md`** — Step 3, check 5 now runs **version-agnostic** greps after the current-version grep. The step already warned in prose that a file stuck at an older version wouldn't appear; it gave no command that would find one. Two targeted patterns are used — the project's own stamp string, and version-labelled lines — rather than a bare version-shaped match, which returns hundreds of dependency pins in any repo with a committed lockfile and gets skipped for that reason (git grep's gitignore-awareness doesn't help: lockfiles are committed). Caveats added for untracked files (invisible to `git grep`), for deliberately dated snapshots, and for the fact that these greps have no pass/fail state to stop on. **Step 5 amended in the same pass** — it said "update every file found in Step 3, check 5," which combined with the new greps would have instructed bulk-rewriting of historical citations, and its "confirm no stale references remain" exit criterion was unreachable by construction. Step 5 now scopes to files meant to track the current version, names template stamps explicitly as the category releases habitually miss, and re-runs only the current-version grep.

- **`templates/physics-tests/`** (all five files) — Removed the named triggering project and its experimental citation throughout. The worked examples are unchanged in substance and now read as generic scenarios ("a bare-pendulum simulation," "a fixed-step RK4 pendulum integrator") rather than a case study of a specific repo; the Tier 6 source entry now points the reader at *their own* primary experimental reference, which is the more useful instruction anyway. No test logic, tier mapping, or tolerance changed. Same de-naming applied to `docs/archive/METHODOLOGY.md`, `docs/archive/COMPARISON.md`, and the historical v1.1.0 changelog entry, which now credit "an early adopter project."

### De-identification

This repo is public. It named several private repositories and one third-party contributor, in files that had been published for months. All of it is now removed; the evidence it supported is unchanged.

- **A named contributor** appeared in `docs/decisions/ADR-002`, `docs/it-starts-with-markdown.md`, `docs/vv/verification-log.md`, and a v1.8.0 changelog entry — by first name and GitHub handle, in connection with a PR that broke rendering and a standards proposal that had to be negotiated down. Now "the second contributor" / "the contributor's agent" throughout, with the personal constitution file referred to generically.
- **Private repositories** (a community platform, a report-scoring project, a simulation project) were named and hyperlinked from a public repo — links that 404 for readers while still disclosing that the projects exist and what they do. Replaced with descriptors: "a community-platform project," "a report-scoring project." The `docs/vv/` claim registry, which catalogued private-repo internals as verification evidence, now cites "Case-study repo (private)."
- **A dead link** to a repository that no longer resolves was de-linked.

Retained: links to `agent-ready-papers`, `augur`, and `podcast-generator`, all public.

The case-study evidence keeps its specificity — 102 commits versus 2, 17 ADRs, 820 tests, the 64-report calibration run, the exact failure mechanisms. Only the identifiers are gone, and they were unverifiable to a reader anyway, since the repos are private.

### Tests
- **`tests/lint/README.md`** — The "deliberately does not check" list stated that template version stamps "are allowed to lag the current repo version intentionally — bumping every template on every release would be noise." That position is retired: it's what let two stamps sit three minors behind. The bullet now explains why lint still can't check it (distinguishing a tracking stamp from a dated snapshot needs judgment) and routes ownership to `release.md` Step 5.

### Adopter notes

New adopters: nothing to do — you get the corrected stamps and the new guide section by default.

Existing adopters: **re-install your `release` skill** if you installed it from v1.13.0 — the old Step 3 could not detect a file stuck at an older version, which is exactly the bug this release fixes in its own templates. The Verification Hooks section is new guidance, not a change to anything you already have; if you adopt it, add the "tests are not modified to make them pass" Hard Constraint at the same time, not after.

### Versioning rationale

MINOR, provisionally. Rule 1 does not fire — nothing breaks. Rule 2 is the judgment call: the v1.13.1 precedent made a new GUIDE section alone a PATCH ("no new artifact, only a new section in an existing document"), which taken alone would put this at PATCH too. What tips it to MINOR is the `release.md` procedure change — new steps and an amended Step 5 in a shipped skill are new behavior under the v1.10.1 rule — combined with Verification Hooks introducing a named concept adopters are meant to act on rather than a clarification of an existing one. Reclassify at release time if that reads as overreach.

### Review notes

The first draft of this change shipped three defects that a pre-commit review caught, all worth recording because they are the same *kind* of error: **a fix that recreates its own bug class one level up.** (1) The `release.md` sweep was a bare version-shaped grep — 601 hits against a 300-dependency lockfile, i.e. a check no agent would run. (2) Step 5 was left un-amended and directly contradicted the Step 3 it depends on. (3) The GUIDE's Verification Hooks section told readers to use a Claude Code `PostToolUse` command hook for the edit → error → fix loop; on exit 0 that hook's output goes to a debug log the agent never reads, making the recommended configuration an instance of the section's own "silent hook" failure mode. Corrected to name the exit-2 / `continueOnBlock` / `Stop`-hook mechanisms that actually deliver feedback.

---

## v1.13.1 (2026-08-03)

Documentation: new **"How deep to go: layer depth by project stage"** section in `docs/GUIDE.md`, plus two naming-map omissions fixed in `templates/README.md`. PATCH — no new template, no behavior change, no adopter action required.

### Docs
- **`docs/GUIDE.md`** — New subsection under "The Layered Model", before Layer 1. The guide's per-layer "when to add" triggers describe when a layer *starts paying off*; nothing said when adopting one early *costs* you. Adds a four-stage table (Explore / Consolidate / Cooperate / Deploy) whose load-bearing column is **Premature**, with three concrete failure modes: a runbook written before operations stabilize goes stale faster than it gets fixed (and the agent then runs the documented command instead of asking); memory topic files created before there's anything to remember fill with restatements of the code and charge for it every session; coordination structure with one contributor has no team-truth-versus-personal-preference distinction to draw. Closes with a "friction, not calendar" rule — stage tells you what to expect, friction tells you what to do.
- **`README.md`** — One-paragraph cross-reference under the layered-model table, per the CLAUDE.md requirement that guide and on-ramp stay in sync.

### Templates
- **`templates/README.md`** — Two long-standing omissions in the naming map: **`coordination.md`** was absent from the file entirely (both map and descriptions) despite being referenced in `README.md` and `adopt.md`, and **`test-verify-memory.md`** appeared in the descriptions but had no naming-map row. Both added. No content change to either template.

### Adopter notes

No action required. The guide section is new guidance for deciding *when not* to adopt a layer; nothing existing changed meaning. If you previously looked for `coordination.md` in the naming map and didn't find it, it's there now — save as `COORDINATION.md` at the project root.

### Versioning rationale

PATCH per the v1.10.1 precedent. Rule 1 does not fire — nothing existing breaks. Rule 2 resolves to PATCH: no new artifact, only a new section in an existing document and corrections to an existing map. A per-stage column in `templates/README.md` was considered and **declined** — it would have made this MINOR and widened the normative surface for a benefit no adopter has requested.

### Provenance

Adapted from [raoulg/codestyle](https://github.com/raoulg/codestyle), evaluated 2026-08-03, which applies the same four-stage axis to Python coding standards with per-stage 🐌 / 💡 / 🏅 marks. Zero content overlap with this repo — universal language standards versus project-specific memory — but it supplies the project-maturity axis the guide lacked, and specifically the idea that **the mark can be negative, not merely absent**. Its MCP delivery model (guidelines as a queryable server) was evaluated and declined: this framework's content is per-project by definition, and file-based memory in git is what makes it reviewable. Full working notes at `docs/work-items/guide-stage-depth.md`.

---

## v1.13.0 (2026-08-03)

New **release** skill for cutting versioned releases, completing the skill set's cadence coverage. Plus the guide's Documentation Rhythm table gains the two cadences it was missing. New template = MINOR bump. Closes #22.

### Templates
- **`templates/release.md`** (new) — Release skill. Classifies the semver bump, verifies preconditions (clean tree, correct branch, tag free locally *and* on the remote, tests actually run, version references located), drafts the changelog entry, syncs version strings, commits — then **stops before tagging or pushing**. Ships `disable-model-invocation: true`: the first template deliberately user-invoked only, since an agent deciding on its own that it's time to cut a release is a failure the stop-gate cannot catch. For Claude Code, install as `/release`; for other tools, run as a deliberate release-time prompt.
- **`templates/curate.md`** — **Step 0.2 fix.** The staleness check told the agent to read memory-file dates with `git log -1 --format=%ci -- <file>`. When the memory directory is gitignored — the setup the v1.10.2 Hard Constraint recommends — that returns empty with exit 0 for every file, so the check reported nothing stale having examined nothing. Now reads filesystem mtime by default, names the empty-output failure mode explicitly, and keeps `git log` for the tracked case behind a `git check-ignore` probe.
- **`templates/README.md`** — Added `release.md` to the naming map and file descriptions.

### Docs
- **`docs/GUIDE.md`** — Documentation Rhythm table gained two rows: **Before committing** (never added when `review-changes` shipped in v1.12.0) and **Cutting a release**. Added "Pre-commit review" and "Releases" paragraphs matching the existing `curate` / `audit-context` ones, plus a **"Why these four and not more"** note stating the cadence rule — skills attach to recurring moments with a real decision in them; single writes with no branching don't earn a slot, because skill names and descriptions occupy context every session.
- **`README.md`** — `release.md` added to the progressive-adoption list and the template catalogue.
- **`CLAUDE.md`** — `release.md` in the architecture diagram and Key Paths; the "Cutting a release" row now routes to `/release`. Also listed the previously-missing `templates/adr.md` in the diagram.
- **`CHANGELOG.md`** — Corrected three false issue references: v1.12.0 claimed "Closes #22" (which did not exist at the time) and both v1.11.0 and v1.11.1 claimed "Closes #21" (open, and about unrelated news-aggregator memory-audit patterns). Restored the missing `## v1.11.0` and `## v1.11.1` version headings — both were tagged but appeared only as untitled blocks after a `---`.

### Adopter notes

New adopters: `release.md` is available in `templates/`. Install as `/release` (Claude Code) or use as a release-time prompt.

Existing adopters: **re-install your `curate` skill** from the updated template if your memory directory is gitignored — the old Step 0.2 staleness check silently passed without checking anything. `release.md` itself is additive and optional.

### Versioning rationale

MINOR. Rule 1 does not fire — nothing existing breaks and no adopter must act to stay working. Rule 2 does: `release.md` is a new artifact adopters install. The `curate` fix would have been PATCH on its own (refinement of an existing template) and rides along here.

### Provenance

The stage framework that prompted this session's guide work came from evaluating [raoulg/codestyle](https://github.com/raoulg/codestyle), which has zero content overlap with this repo but supplies a project-maturity axis the guide lacks. That change is **not** in this release — it is drafted at `docs/work-items/guide-stage-depth.md` pending review.

A 3-lens `/review-changes` battery found 6 blockers in the first `release.md` draft, two of them self-contradictions between steps: the Step 3 discovery grep was restricted to `*.md` and so could not find the manifests Step 5 tells you to update, and its `| grep -v CHANGELOG` filtered on line *content* rather than filename — silently dropping `README.md:3` and `docs/GUIDE.md:3`, both version badges written as `**Version X** | [Changelog](CHANGELOG.md)`. Recorded in the gotcha log as a recurrence of the 2026-07-09 "author green-lights own artifact, battery finds it holed" entry.

---

## v1.12.0 (2026-07-28)

New **review-changes** skill for diff-driven pre-commit review. Picks review lenses based on what changed — templates touched → full 3-4 lens battery, docs-only → two lenses, CHANGELOG-only → single adversarial pass. New template = MINOR bump.

### Templates
- **`templates/review-changes.md`** (new) — Diff-driven pre-commit review skill. Four lenses (guarantee-preservation, adversarial, doc-accuracy, shell-correctness), risk-based scoping (HIGH/MEDIUM/LOW), concurrent subagent execution. For Claude Code, install as `/review-changes`; for other tools, run as a pre-commit prompt.
- **`templates/README.md`** — Added `review-changes.md` to naming map and file descriptions.

### Docs
- **`CLAUDE.md`** — Updated "Before committing structural changes" row to include `/review-changes` as the complementary LLM review step after `tests/lint/run.sh`.

### Adopter notes

New adopters: `review-changes.md` is available in `templates/`. Install as `/review-changes` (Claude Code) or use as a pre-commit prompt (other tools). Run before committing structural changes — it complements `tests/lint/run.sh` (deterministic) with judgment-based review.

Existing adopters: no action required. The skill is additive and optional.

### Versioning rationale

MINOR per the v1.10.1 precedent. New template (`review-changes.md`) is a reusable artifact adopters install.

---

## v1.11.1 (2026-07-28)

Template refinement: **curate** and **audit-context** skills updated to cover the work-item pattern introduced in v1.11.0. PATCH — no new template, existing templates refined.

### Templates
- **`templates/curate.md`** — Two updates:
  - **Step 3** (Memory index update): New "Active work items" bullet — agent updates work-item Current Status savepoints at end-of-session, fills Outcome for completed items, creates work-item files for new multi-session initiatives.
  - **Step 4.4**: Replaced vague "Backlog / active work tracking" with explicit work-item check — scans `docs/work-items/` for incomplete files, flags abandoned items (14+ days stale), checks MEMORY.md pointer consistency.
- **`templates/audit-context.md`** — **Step 5** extended from "Topic file reachability" to "Topic file and work-item reachability" — catches orphaned work-item files (no MEMORY.md pointer) and stale pointers (target file missing).

### Adopter notes

Existing adopters who adopted v1.11.0: update your installed `curate` and `audit-context` skills from the updated templates. The v1.11.0 work-item template works without these skill updates — the refinements automate the savepoint convention at end-of-session and catch orphaned files at audit time.

### Versioning rationale

PATCH per the v1.10.1 precedent. Template refinement only — no new template, pattern, or behavior. The work-item pattern itself shipped in v1.11.0; these changes wire existing skills to support it.

---

## v1.11.0 (2026-07-28)

New **work-item template** for tracking multi-session work, adopted from patterns observed in [Plastic](https://github.com/zalom/plastic) (zalom/plastic, MIT). Plus two new principles in the guide: "memory as residue" framing and "index wins" canonical-source rule. New template = MINOR bump.

### Templates
- **`templates/work-item.md`** (new) — Lightweight savepoint for multi-session work (features, migrations, refactors, investigations). Five sections: What & Why, Current Status (the savepoint), Decisions, Open Questions, and Outcome. Not a lifecycle state machine — just enough structure to resume after a context reset. Save as `docs/work-items/[slug].md` and add a one-line pointer in the memory index's Current State section.
- **`templates/README.md`** — Added `work-item.md` to naming map and file descriptions.
- **`templates/memory-index.md`** — Updated Current State section comment to show work-item pointer format and "index wins" convention.

### Docs
- **`docs/GUIDE.md`** — Three additions + one update:
  - Expanded the one-paragraph "Feature-level context" mention into a full **"Work items (feature-level context)"** subsection within Layer 3. Covers the savepoint convention, the five-section structure, memory-index integration, and when to create one (more than two sessions).
  - New **"memory as residue, not choreography"** framing in the Self-Learning Loop section — names the goal the loop already implements. After multi-session work, what persists beyond code: ADRs/gotchas, the work-item Outcome, and the memory index.
  - New **"The index is canonical"** principle in Layer 3 — the memory index wins when it disagrees with a topic file. Index is curated at end-of-session; topic files are written during work and can go stale.
  - Updated "Long-lived feature branches" to cross-reference the work-item template.
- **`templates/README.md`** — Added `work-item.md` to the naming map (all tools: `docs/work-items/[slug].md`) and file descriptions.

### Adopter notes

New adopters: `work-item.md` is available in `templates/`. Create one when work spans more than two sessions — it replaces the ad-hoc todo file you're probably using now. Save as `docs/work-items/[slug].md` and add a one-line pointer in the memory index's Current State section.

Existing adopters: no action required. The new template and guide prose are additive. To adopt, copy `templates/work-item.md` and create your first work-item file for your next multi-session initiative.

### Origin

Analysis of [Plastic](https://github.com/zalom/plastic) (zalom/plastic, MIT) — an intent-driven development tool with a "memory as residue" philosophy and a four-stage pipeline (What → Why → How → Exec). Three patterns identified as adoptable; all three shipped here:
1. **Work-item savepoints** — Plastic's intent files inspired the five-section structure. Plastic's full intent lifecycle state machine (brainstorming → speccing → grilling → locking, 14 skills) was deliberately NOT adopted — it would make the framework into a development methodology, which is BMAD-METHOD and Superpowers territory.
2. **"Memory as residue, not choreography"** — Plastic's core philosophical framing, adopted as a named principle in the Self-Learning Loop.
3. **"Index wins"** — Plastic's rule that `INDEX.md` is the single-writer status authority, adapted here as the memory index being canonical over topic files.

### Versioning rationale

MINOR per the v1.10.1 precedent. New template (`work-item.md`) is a reusable artifact adopters install — same category as the coordination template (v1.5.0) and hypothesis-log (v1.7.0). The two new guide principles alone would be PATCH; the template makes this MINOR.

---

## v1.10.6 (2026-07-09)

Documentation: new **"The agent-write boundary"** principle in `docs/GUIDE.md`, adopted from BDS's `ai-wiki` (an independently-built instance of this framework) via #19. States crisply what the framework previously only gestured at: agents may write the derived/memory layer autonomously (gotchas, index, lint, session notes) but must not edit human-authored knowledge surfaces (project file, guide, templates, runbook, ADRs) or commit without in-session human approval. No template or behavior change; no adopter action required. Closes #19.

### Docs
- **`docs/GUIDE.md`** — New "The agent-write boundary" paragraph after the in-repo-memory / commit-by-default block. Maps `ai-wiki`'s `raw/ → wiki/ → CLAUDE.md` layering onto this framework's layers: the memory layer is the agent's regenerable working notes (cheap to correct, reviewed at curate time); the project file is the contract every future session inherits (a wrong edit propagates silently). Decision rule: "could a human reasonably need to disagree with this edit?" — if yes, it's human-authored, ask first. Version badge bumped to 1.10.6.

### Adopter notes

No action required. Templates and `adopt.md` are unchanged. Pinned consumers do not need to bump their adopted version line.

### Origin

Filed as #19 (2026-07-08) from a learn-from-BDS pass (a private sibling repo's `LEARN-FROM-BDS.md`, capability #1). BDS's `ai-wiki` proposed two transferable rules; **only the content-write boundary was adopted.** The other — quantified note decay (`confidence × exp(−days/τ)` frontmatter) — was **declined on principle**: it reintroduces the frontmatter schema this guide deliberately rejected ("lightweight by design. No frontmatter schema, no mandatory fields") and its `confidence` score is unsourced precision of the kind removed in v1.10.5/#18; the framework's existing `<!-- verify: -->` comment checks ground truth (PASS/FAIL) rather than time-since-touch, a stronger staleness signal. A third folded-in note (esm.sh single-file demo shape) was declined as out of scope for a tool-agnostic layered-memory methodology.

### Versioning rationale

PATCH per the v1.10.1 precedent. Explanatory reference prose articulating a boundary the framework already implied (commit-by-default, normative templates) — no new template, skill, `adopt.md` step, or adopter action. Same category as v1.10.4's "Two Kinds of Context" section. In this framework's vocabulary a *pattern* is a reusable artifact adopters install; this is a principle, so PATCH not MINOR.

---

## v1.10.5 (2026-07-09)

Documentation: removed the unattributed "60–80% reduction in session-start token usage" figure from `docs/GUIDE.md`. The number appeared in two places with no source, method, or n anywhere in the repo, and its restatement in the v1.10.4 "Two Kinds of Context" section risked a future reader mistaking text-convergence for evidence-convergence. No template or behavior change; no adopter action required. Closes #18.

### Docs
- **`docs/GUIDE.md`** — Two edits, both dropping the fabricated figure:
  - "Two Kinds of Context" intro — the anchor link "60–80% session-start reduction" becomes "session-start reduction" (keeps the pointer, drops the number).
  - "Context budget, not line count" — "measured 60-80% reduction in session-start token usage" becomes a qualitative claim grounded in the mechanism ("can substantially cut what an agent pays at session start, since the bulk of deep detail moves below the cliff and is read only when a task calls for it").
  - The two locations no longer read as two independent measurements. Version badge bumped to 1.10.5.

### Adopter notes

No action required. Templates and `adopt.md` are unchanged. Pinned consumers do not need to bump their adopted version line.

### Origin

Filed as #18 by the adversarial reviewer during the v1.10.4 review battery: restating the same unsourced number in a second location was flagged as a provenance risk, but the pre-existing gap was out of scope for the v1.10.4 doc-only PATCH. Resolved here after a repo-wide grep confirmed the figure has no attribution, method, or n anywhere — so it was hedged rather than cited (per the issue's resolution options, "downshift the language if no measurement exists").

### Versioning rationale

PATCH per the v1.10.1 precedent. Documentation-only correction: no new template, skill, `adopt.md` step, or adopter action. Removing an unsupported claim tightens the guide's evidentiary discipline without changing what adopters install or do.

---

## v1.10.4 (2026-06-24)

Documentation: new "Two Kinds of Context" section in `docs/GUIDE.md` distinguishing persistent (curated) from ephemeral (per-turn) context and naming mechanical context-compression tools as a complementary layer, plus a fourth "Prefix stability" principle folded into the existing cache-hierarchy section. No template or behavior change; no adopter action required.

### Docs
- **`docs/GUIDE.md`** — New section "Two Kinds of Context (and What This Method Reduces)", placed after "The Auto-Loading Cliff": names the boundary between what curation reduces (persistent/auto-loaded context) and what it does not (ephemeral per-turn context — tool output, large reads, inline images/PDFs), and positions mechanical context-compression tools as a complementary layer with two cautions — profile your actual bloat before adopting (savings depend on matching the tool to your bloat category), and keep compression off auto-loaded files (the faithful-read premise). New **"Prefix stability"** principle added to "Why a hierarchy works" — the provider-side version of that section's existing eviction discipline: churn at the top of an auto-loaded file can invalidate a cached prompt prefix, so keep the head stable. Caching is framed provider-agnostically (some providers cache automatically, others require marking the span; magnitude is provider-dependent). Version badge bumped to 1.10.4; TOC updated.

### Adopter notes

No action required. Templates and `adopt.md` are unchanged. Pinned consumers do not need to bump their adopted version line.

### Origin

Prompted by a maintainer question (2026-06-24) about adopting Headroom (an open-source context-compression tool) to reduce Claude cost. Adopting the tool was declined for the maintainer's own use — same category as `lean-ctx`, already rejected: the maintainer's session bloat is inline images/PDFs, not the tool output these compressors target (maintainer-local memory). But mining Headroom's design surfaced a real gap: the guide only ever addressed persistent context and never named the ephemeral layer or its different economics. Headroom's prefix-alignment feature motivated the prefix-stability principle. Tool-agnostic: no compression tool is named or depended on in the adopter-facing text — the section names the *category* with a functional definition. Draft was pressure-tested by a four-lens review battery (framework fidelity, tool-agnosticism, adversarial claims, voice/structure) before landing; the battery caught a false cross-reference, an over-stated caching claim, and an "estimated"-vs-"measured" evidence slip, all corrected here.

### Versioning rationale

PATCH per the v1.10.1 precedent. The change is documentation-only: a new conceptual section and a new principle in the reference guide, with no new template, skill, `adopt.md` step, or adopter action. The "is a named concept a new pattern?" question resolves to **no** — in this framework's vocabulary a *pattern* is a reusable artifact adopters install (hypothesis-log, coordination, curate), whereas this is explanatory reference prose. New templates/patterns/behaviors would be MINOR; this is neither.

---

## v1.10.3 (2026-06-09)

Maintainer infrastructure: structural-lint self-tests at `tests/lint/`. Four deterministic checks (no LLM) for drift between `CLAUDE.md`, `memory/MEMORY.md`, templates, and disk state. No template, guide, or adopter-facing surface changed. No adopter action required.

### Maintainer-only additions
- **`tests/lint/run.sh`** — Four-rule structural lint, exits non-zero on drift:
  1. Every path referenced in `CLAUDE.md` (Before You Start, Key Paths, backticked refs) resolves on disk
  2. `memory/MEMORY.md` index integrity — no orphans (project file without index entry), no stale links (index entry without project file)
  3. Skill-shape templates (`curate.md`, `audit-context.md`, `test-verify-memory.md`) retain their embedded `name:`/`description:` lines inside the `SAVE AS: .claude/skills/...` HTML comment
  4. Templates that open with `---` close it within first 30 lines
- **`tests/lint/README.md`** — Rule catalog with what each rule catches and what is deliberately *not* checked (semantic pairing between Hard Constraints and Before You Start, version-pin coherence, content correctness, LLM-driven behavioral testing).
- **`CLAUDE.md`** — New row in Before You Start: "Before committing structural changes → run `bash tests/lint/run.sh`". Architecture diagram updated to surface `tests/` and the existing `templates/test-verify-memory.md` + `templates/test-fixtures/` (now visible as the Phase B/C behavioral-test precedent).
- **`.gitignore`** — Added `.pytest_cache/`.

### Adopter notes

No action required. Templates, guide, and `adopt.md` are unchanged. Pinned consumers do not need to bump their adopted version line.

### Origin

Same 2026-06-09 session as v1.10.2. After dog-fooding the in-repo memory adoption, the question surfaced: how do we *test* the methodology this repo teaches? Initial design discussion landed on a hybrid plan — structural lint (deterministic, cheap) plus eventual multi-vendor behavioral fixtures (LLM-in-the-loop, expensive, validates the tool-agnostic claim via cross-vendor independence). The reviewer-battery idea (extending "fire up a battery of multi-model reviewers" to Gemini and Copilot CLIs) and the methodology-test idea converged on the same harness: a script that fans out a fixture + prompt to multiple vendors and compares results. v1.10.3 ships the deterministic Phase A only. Phase B/C (behavioral fixtures + cross-vendor harness for the four load-bearing tricks: `curate`, `audit-context`, memory recall, `hypothesis-log`) is deferred — Phase A earns its keep standalone and Phase C has unresolved design choices best made after seeing Phase A drift get caught in real session use.

The existing `templates/test-verify-memory.md` is the Phase B/C precedent — single-trick behavioral fixture with 10 expected-outcome fixtures under `templates/test-fixtures/memory/`. Generalizing that pattern to the other three load-bearing tricks + adding a cross-vendor wrapper is the Phase C scope.

### Versioning rationale

PATCH per the v1.10.2 precedent: no template, pattern, or behavior change for adopters. Maintainer infrastructure only. The new `tests/lint/` is repo-specific (not templatized) and the new Before You Start row is in the maintainer's own `CLAUDE.md`, not in `templates/project-file.md`. If Phase C templatizes a per-trick behavioral-test pattern that adopters can copy, *that* would be MINOR.

---

## v1.10.2 (2026-06-09)

Maintainer infrastructure: the framework that teaches the layered memory method finally applies it to itself. Root `CLAUDE.md` + in-repo `memory/` directory + `.gitignore` entry. No template, guide, or adopter-facing surface changed. No adopter action required. Closes #17.

### Maintainer-only additions
- **`CLAUDE.md`** — New file at repo root. Header pin (`agent-ready-projects: v1.10.2`), Hard Constraints (in-repo memory rule + templates-are-normative + patch-vs-minor precedent + don't-re-promote + tool-agnostic adopter content), Before You Start table with task-triggered pointers to `memory/`, `templates/`, `docs/`, etc., Architecture section, "What is intentionally not shipped" honesty note, Key Paths, How to Work Here.
- **`memory/`** — New directory (gitignored). Holds maintainer's project-typed state: `MEMORY.md` index plus three topic files migrated from user-level Claude Code auto-memory at `~/.claude/projects/C--local-dev-agent-ready-projects/memory/`:
  - `project_framework_pivot.md` — April 2026 wrapper-archive decision
  - `project_session_bloat_profile.md` — token-bloat measurements; basis for rejecting `lean-ctx`
  - `project_dead_end_pattern_rollout.md` — PAUSED 2026-06-05 pending #16 gate 4
- **`.gitignore`** — Added `memory/` line. Consistent with the framework's own guidance in `adopt.md` STEP 7 ("If the memory/ directory is user-specific, add it to .gitignore").

### Adopter notes

No action required. Templates, guide, and `adopt.md` are unchanged. Pinned consumers do not need to bump their adopted version line.

### Origin

Surfaced 2026-06-08 evening during the agent-ready-papers v1.5.0–v1.6.3 session, where the same structural failure mode prompted the downstream Hard Constraint at agent-ready-papers v1.6.2. Without root `CLAUDE.md` routing to in-repo `memory/`, the global Claude Code instruction ("you have a memory system at `~/.claude/projects/<slug>/memory/`") wins by default — same precedence default that bit agent-ready-papers and was codified there. The source framework had the same gap; the downstream repo fixed it first.

Filed as #17 with the proposed ~30-minute fix (CLAUDE.md + memory/ + 3-file migration + .gitignore + user-level cleanup). Executed 2026-06-09. The user-level files at `~/.claude/projects/C--local-dev-agent-ready-projects/memory/` are preserved as historical record but the user-level `MEMORY.md` index now marks them as migrated, pointing at the in-repo canonical copies.

### Versioning rationale

PATCH per the v1.10.1 precedent: no template, pattern, or behavior change for adopters. The change is bounded to maintainer infrastructure (one new committed file `CLAUDE.md`, one new gitignored directory `memory/`, one `.gitignore` line). Framework *teaching* unchanged.

---

## v1.10.1 (2026-05-30)

Documentation: verification rationale doc names the three principles organizing the framework's verification patterns. Adopts the category-theory framing landed upstream in `agent-ready-papers#12` and `#13`. No template or slash-command content changed; no adopter action required. First patch-version release.

### Docs
- **`docs/verification-rationale.md`** — New design-rationale doc. Three structural principles, each with an explicit decision rule:
  1. *Multi-pass verification is a limit of functors.* Each verification layer preserves invariants the others do not; the battery's strength is invariant coverage, not redundancy. Makes adding, skipping, or retiring a layer decidable.
  2. *Citation drift is tier-monotonicity failure.* Manuscript language must sit at or below the registered confidence tier. Subsumes the separate rules of thumb in the writing-guide and anti-hallucination templates.
  3. *Validation is compositional, not monolithic.* Verification of a complex artifact factors as composition of verifications of its parts. Organizes the layered memory system (`docs/decisions/ADR-001` + `docs/self-verifying-memory.md`).

  Plus an explicit out-of-scope section (task-triggered pointers, Before-You-Start tables, versioning/CHANGELOG discipline). Category-theory vocabulary stays in the rationale doc; templates and slash commands are untouched. Closes #15.

### Pointers
- **`templates/checklists/qa-checklist.md`** — Rationale pointer in the header, principle 1.
- **`docs/vv/anti-hallucination.md`** — Rationale pointer in the intro, principle 2.
- **`templates/review-agent.md`** — Rationale pointer in the template guidance, principle 1 applied to batteries of review agents.

### Origin

Upstream sibling issues `agent-ready-papers#12` (writing-guide tier-monotonicity) and `#13` (DR-011 functorial-composition rationale) opened 2026-05-28 and closed 2026-05-29 via commits `a294361` and `74d7976`. The anchor doc `agent-ready-papers/docs/category-theory-as-design-lens.md` (commit `f79b6f0`) was already in place. The framework's verification rationale was implicit before this: adopters wanting to reason about whether to add a fourth review agent, or why three checklist sections rather than one, had to reconstruct it from examples. The new doc lets downstream consumers cite a single principle.

### Versioning precedent

This is the framework's first patch-version release. Going forward, documentation-only changes (new rationale docs, clarifications, cross-reference adds) go to patch versions; new templates, patterns, or behaviors continue to get minor bumps. The maintainer release-tagging process (`git tag v1.10.1 <commit>; git push --tags`) in the CHANGELOG header applies unchanged.

---

## v1.10.0 (2026-05-11)

Three additions: hypothesis log (first-class home for provisional positions), session-start framework-drift check, and project-file size budget enforcement.

### Templates
- **`templates/hypothesis-log.md`** — New template. Format: Position / Alternative / Method / Revisit trigger / Review by / Domain / Status. `open` → resolved (close or promote to ADR). Distinguished from gotcha log (problems solved), ADRs (decisions accepted), and TODO (tasks ready to execute) by the future-evidence frame.
- **`templates/project-file.md`** — "Before You Start" gains a new top row: **Starting any session** → compare the `framework: agent-ready-projects vX.Y.Z` header line against `CHANGELOG.md` (GitHub URL or local clone). If behind, surface the drift before starting work. Don't auto-update — adopting changes is the engineer's call. Closes the gap where adopted projects could fall multiple versions behind without anyone noticing (e.g., the news-aggregator project ran on v1.7.0 from adoption through 2026-05-09, never flagged).
- **`templates/curate.md`** — Two extensions to Step 0 freshness check:
  - Sub-step 6 ("Hypothesis log surface"): `/curate` flags entries past their `Review by:` date and entries whose `Revisit trigger:` has fired. The skill surfaces — it does not resolve — to keep the hypothesis-log discipline (engineer applies Method, agent doesn't shortcut it).
  - Sub-step 7 ("Project file size budget"): `/curate` checks the project file against the 40k Claude Code perf threshold. The most common cause of bloat is session-narrative footers (`_Last updated: ..._` / `_Earlier ..._`) accreting across sessions while the same content already lives in `memory/project_session_*.md` and is indexed in `MEMORY.md` — pure duplication. Rule: keep at most one footer block, drop older `_Earlier_` blocks. Step 3 gets a paired discipline note: don't accrete narrative onto the project file footer in the first place; it belongs in session-memory files.

### Guide (`docs/guide/04-the-rhythm.md`)
- "During work" diagram + prose updated: provisional positions get a fourth capture path alongside gotchas, topic-file learnings, and ADRs. Explicit contrast with ADRs ("decision frozen") to prevent confusion.
- End-of-session flowchart: new step "3.5 Hypothesis log surface" between memory-index update and doc sync.

### Origin

**Hypothesis log** emerged on a news-aggregator project (`docs/hypothesis-log.md`, first commit 2026-04-19) where Claude was scheduling cron-style reminders for predictions that needed to be tested. The cron approach checked *that* you remembered, not *whether the prediction was right*. The Method field — written before the data — turns each entry into a small pre-registered experiment. After several months of use it became clear the pattern wasn't project-specific. The augur EXP-009 milestone-3 review battery surfaced multiple "we'll see how this performs in 14 days" cases that were good fits, prompting promotion here.

Compared to existing tools:
- ADRs freeze rationale at decision time. Hypothesis entries are the *bet* before the rationale fully settles.
- Gotcha log captures problems with known root causes. Hypothesis entries capture predictions whose root cause is *what we're trying to learn*.
- TODO captures tasks. Hypothesis entries capture *expectations*, with the trigger that brings them back.

**Session-start drift check** emerged when one adopter's CLAUDE.md hit Claude Code's 40k perf warning on 2026-05-09 and inspection showed the project still pinned to `agent-ready-projects: v1.7.0` — two minor versions behind, undetected for months. The intent that adopters track framework drift had no enforcement: the "Update" prompt in `adopt.md` requires the user to manually paste it into a session, while the version line in the header was inert metadata that no instruction told the agent to act on. The fix is the cheapest possible mechanism: a task-triggered pointer in "Before You Start" that uses the same idiom as every other row in the table. Tool-agnostic; works for Claude Code, Cursor, Codex, Aider, Copilot.

**Project-file size budget** emerged in the same session: the bloat that triggered the 40k warning was 7 accreted `_Last updated_` / `_Earlier_` session-narrative blocks, each duplicating a `memory/project_session_*.md` file already indexed in `MEMORY.md`. The trim was straightforward (keep one, drop six) but the question that surfaced was structural: nothing in `/curate` told the agent *not* to keep adding these, and nothing told it to detect the bloat. Step 0 sub-step 7 closes the detection side; Step 3's discipline note closes the prevention side.

---

## v1.9.0 (2026-04-14)

Self-verifying memory — agents embed verification commands in state claims on write, run them on read, and audit them on curate. No user-facing ceremony.

### Guide (`docs/GUIDE.md`)
- New subsection "Self-verifying memory" under Layer 3. Covers the write/read/curate protocol, claim-type detection table (State/Observation/Decision/Pattern), worked example, and lightweight design rationale.
- Version bumped to 1.9.0.

### Templates
- **`templates/curate.md`** — Step 0 sub-step 5 (Unverified state claims) extended with three-outcome protocol: PASS/FAIL for embedded verify commands, MANUAL CHECK NEEDED for manual-only claims, UNVERIFIED for claims without verification. Step 6 report template updated with verification summary row.
- **`templates/test-verify-memory.md`** — New skill that tests the self-verifying memory protocol against fixture files with known expected outcomes. Validates claim-type detection, verify command execution, and three-outcome classification.
- **`templates/test-fixtures/memory/`** — Ten fixture files exercising all curate verification branches: passing verify, failing verify, manual verify, erroring verify, unverified state claim (×3 — covering "deployed"/"running", "live", and "working in production" trigger words), decision, observation, and pattern.

### Landscape (`docs/LANDSCAPE.md`)
- Added "Self-verifying memory" to the gap analysis table — no other framework embeds verification in memory entries.
- Added to "Ahead" positioning section with reference to the news-aggregator incident and ETH Zurich finding.
- Added Superpowers (151K+ stars) to Category 3 and positioning diagram.

### README
- Version bumped to 1.9.0.

### Origin

Issue #10, building on issue #8. The v1.8.1 fix (distinguish observations from deployed state) was guidance-only — it told agents what to do but provided no mechanism. Self-verifying memory closes the loop: verification commands travel with the claim, are executed when the claim is consumed, and are audited during curation. The news-aggregator incident (230 articles affected by a false "shipped" memory) demonstrated that guidance alone is insufficient when future sessions trust memory entries unconditionally.

---

## v1.8.1 (2026-04-14)

Memory hallucination prevention — distinguishing session observations from deployed state, plus landscape update.

### Guide (`docs/GUIDE.md`)
- New paragraph "Distinguish observations from deployed state" in Layer 3 memory guidance. Explains the observation-vs-state conflation, advises qualifying claims with verification commands, warns against unqualified "shipped" entries.
- Version bumped to 1.8.1.

### Templates
- **`templates/gotcha-log.md`** — New worked example: memory claimed "shipped" but feature only existed in a running process (based on news-aggregator incident, 230 articles affected). Shows the pattern and the fix.
- **`templates/curate.md`** — Added freshness check step 5: "Unverified state claims." The `/curate` skill now scans memory for "shipped"/"deployed"/"live", flags entries without verification commands, and runs existing verification commands to check for failures.

### Landscape (`docs/LANDSCAPE.md`)
- Added [Superpowers](https://github.com/obra/superpowers) (151K+ stars) under Category 3 (Frameworks and methodologies). Workflow-discipline framework complementary to this guide's knowledge-structure approach.
- Updated positioning diagram and narrative to reflect the orthogonal relationship.

### README
- Version bumped to 1.8.1.

### Origin

Issue #8: A news aggregator's ML logo classifier endpoint was tested during a dev session and memory recorded "shipped." The endpoint only existed in the running process — after restart it returned 404, silently failing for 230 articles (10%) until a human noticed. The memory system had no mechanism to distinguish a session observation from verified deployed state.

---

## v1.8.0 (2026-04-11)

Multi-contributor coordination — Layer 5 for projects where multiple developers use AI agents on the same codebase.

### Templates
- **`templates/coordination.md`** — New coordination template for multi-contributor projects. Five sections: Contributors (who's active and how they work), Shared Constraints (team-agreed rules promoted from project file), Convention Proposals (lightweight staging for proposed changes), Work in Progress (collision-avoidance signals), Memory Conventions (shared vs personal memory, gotcha log tagging). Layer 5: opt-in, not auto-loaded, accessed via task-triggered pointer.
- **`templates/project-file.md`** — Added commented-out "Before You Start" row for `COORDINATION.md` (opt-in for multi-contributor projects).
- **`templates/memory-index.md`** — Added comment block for multi-contributor memory conventions (shared vs personal memory, gotcha log tagging).

### Guide (`docs/GUIDE.md`)
- New subsection: "Multi-contributor projects" under Tool-Specific Setup — Layer 5 explanation, three friction points grounded in the multi-contributor case study, self-learning loop deduplication phase, scope boundaries, setup guide.
- Table of contents updated with multi-contributor projects entry.
- Version bumped to 1.8.0.

### Adoption (`adopt.md`)
- Assess prompt: added question 6 — multiplayer readiness (multiple contributors? coordination infrastructure?).
- Adopt prompt: added STEP 6.5 — if multiple contributors detected, create `COORDINATION.md` from template and add pointer to project file.
- Template URL list updated with `coordination.md`.

### Decisions
- **ADR-002** — [Multiplayer coordination layer](docs/decisions/ADR-002-multiplayer-coordination-layer.md). Design stance: opt-in Layer 5 over extending existing layers or personal overlay files. Grounded in three observed friction points from the multi-contributor case study.
- **`docs/decisions/README.md`** — Decision index created, listing ADR-001 and ADR-002.

### README
- Layered model table extended with Layer 5 row.
- Growing-from-there list includes coordination template.
- Version bumped to 1.8.0.

### Origin

Observed in a community-platform project: a second contributor joined a well-documented agent-ready project and still hit coordination friction — a PR broke a documented constraint because there was no agreement mechanism, a convention proposal required negotiation that had no staging area, and work overlap had no visibility. Research (April 2026) confirmed the gap: all existing multi-agent frameworks solve single-user orchestration; no framework addresses multi-user-multi-agent coordination for small teams.

### References

- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) — security framework for agentic systems (complementary, not overlapping)
- [Microsoft Agent Governance Toolkit](https://github.com/microsoft/agent-governance-toolkit) — runtime security for AI agents (April 2026)
- [Cooperative AI: Multi-Agent Risks from Advanced AI](https://www.cooperativeai.com/post/new-report-multi-agent-risks-from-advanced-ai) — research on multi-agent coordination risks

---

## v1.7.2 (2026-04-11)

YAML frontmatter for project file and review agent templates — machine-parseable metadata for any AI tool.

### Templates
- **`templates/project-file.md`** — Project metadata (`stack`, `status`, `repo`, `framework`) moved from inline bold list items to YAML frontmatter. Any tool or script can now parse project identity without markdown interpretation. Version bumped to 1.7.2.
- **`templates/review-agent.md`** — Added YAML frontmatter (`domain`, `artifact_type`, `tags`) so tools can discover and select review agents programmatically. Added to tool-naming table in `templates/README.md`.
- **`templates/adr.md`** — Fixed `[ trigger ]` placeholders that rendered as GitHub checkboxes (removed interior spaces).

### Guide (README.md)
- Step 8 in the adoption ladder renamed from "ADR index" to "Decision index" for consistency with the template's own terminology.
- Version bumped to 1.7.2.

### Guide (docs/GUIDE.md)
- Version badge bumped to 1.7.2.

### Motivation
The ADR template (v1.7.1) introduced YAML frontmatter for machine-readable lifecycle state. Reviewing the remaining templates through an AI-agnostic lens revealed that project-file and review-agent metadata was locked in markdown formatting only humans (or LLMs) could parse. Frontmatter makes this structured data accessible to any tool — Obsidian, static site generators, linters, CI scripts — not just the AI reading the document.

## v1.7.1 (2026-04-11)

ADR template — codifies the decision record pattern that was previously demonstrated by example only.

### Templates
- **`templates/adr.md`** — New Architecture Decision Record template with YAML frontmatter (`status`, `date`, `deciders`, `superseded_by`), options comparison tables, consequences (positive/negative/risks), "Revisit If" triggers with concrete conditions, implementation steps, and an embedded decision index template. Synthesized from ADR patterns across three adopter projects.

### Guide (README.md)
- Step 8 in the adoption ladder now links to `templates/adr.md` instead of being a bare mention.
- Version bumped to 1.7.1.

### Templates README
- `templates/README.md` — Added `adr.md` to the tool-naming table and the file descriptions list.
- `templates/project-file.md` — Version bumped to 1.7.1.

### Origin
Investigated ADR/DR practices across three adopter repositories. One adopter contributed the "Revisit If" pattern with concrete trigger conditions. A community-platform adopter contributed status badges, decision matrices, and a battle-tested template across 17 decisions. `agent-ready-papers` contributed YAML frontmatter with `superseded_by` tracking. The framework had ADRs at step 8 of adoption and one example (ADR-001) but no reusable template — this closes that gap.

## v1.7.0 (2026-04-08)

Structural health audit — `/audit-context` skill catches framework-level issues that version drift checks and session-level curation miss.

### Templates
- **`templates/audit-context.md`** — New skill template for periodic structural audits. Seven-step check: document size, cross-layer duplication, wrong-layer placement, reference integrity, topic file reachability, gitignore correctness, and severity-grouped report. Complements `/curate` (session-level) with framework-level health checks. Install as `.claude/skills/audit-context/SKILL.md`.

### Adopt prompt (adopt.md)
- STEP 6 now installs both `/curate` and `/audit-context` skills. "Before You Start" table instruction includes both: "Ending a session → Run /curate" and "Monthly or after major restructuring → Run /audit-context".
- Template URL list updated with `templates/audit-context.md`.
- Update prompt PART 2 (Structural Health) now references the `/audit-context` skill instead of inlining duplicate checks — single source of truth for audit logic.

### Guide (README.md)
- Version bumped to 1.7.0.

### Templates
- `templates/project-file.md` — Version bumped to 1.7.0.

### Motivation
Observed across multiple adoptions: version drift checks catch framework updates, and `/curate` catches session-level staleness, but neither catches structural decay — bloated auto-loaded files, duplicated facts across layers, content in the wrong layer, orphaned topic files, or gitignore mismatches. These issues accumulate silently between sessions. A periodic structural audit closes this gap.

## v1.6.0 (2026-04-04)

Doc sync step — `/curate` now catches documentation drift from code changes, not just memory staleness.

### Templates
- **`templates/curate.md`** — Added Step 4 (Doc sync check) between memory index update and reference verification. Checks project file architecture section, key commands, runbook operational details, and backlog against current repo state. Steps 4-5 renumbered to 5-6. Report template updated to include doc sync findings.

### Guide
- **`docs/guide/03-the-loop.md`** — Surface phase now lists "Doc sync" as the fifth agent action during end-of-session curation.
- **`docs/guide/04-the-rhythm.md`** — `/curate` flowchart updated with Step 4 (Doc sync check) between memory index and report. Full-picture diagram updated to show doc sync in end-of-session subgraph.

### Guide (README.md)
- Documentation Rhythm table updated: end-of-session action now includes "doc sync."
- Version bumped to 1.6.0.

### Templates
- `templates/project-file.md` — Version bumped to 1.6.0.

### Motivation
Observed in [podcast-generator](https://github.com/ducroq/podcast-generator): a large session with 18 file changes, new modules, renamed CLI flags, and changed defaults left CLAUDE.md and RUNBOOK stale. The existing curate steps (gotcha log, memory index, references) didn't catch documentation drift because they focus on the memory layer, not the project documentation layer. Adding a doc sync step closes this gap — inline updates prevent drift, curate catches what slips through.

---

## v1.5.0 (2026-04-06)

Validation checklists, adversarial QA, git-reality validation, and deployment context gotcha.

### Templates
- **`templates/checklists/`** — New directory with definition-of-done checklists for each workflow stage: `architect-checklist.md` (context, design decisions, handoff), `test-checklist.md` (coverage, quality, execution), `implement-checklist.md` (completeness, architecture compliance, cleanup), `qa-checklist.md` (git-reality validation, minimum findings, deployment readiness). Each is 10-15 items — lightweight gates, not enterprise compliance. Closes #3.
- **`templates/checklists/qa-checklist.md`** — Includes **Git Reality Check**: cross-reference `git diff --stat` against claimed changes, flag discrepancies (files changed but undocumented, or documented but unchanged), verify each acceptance criterion has corresponding code. Closes #4.
- **`templates/checklists/qa-checklist.md`** — Includes **Minimum Findings Requirement**: review must surface at least 3 observations with severity classification (CRITICAL/HIGH/MEDIUM/LOW). If fewer than 3, reviewer must document what was verified and why. No "looks good" without evidence. Closes #5.
- **`templates/gotcha-log.md`** — Added worked example: "Tests pass locally but fail in deployment" — sandboxed execution contexts (systemd, Docker, CI) impose constraints that manual/local runs bypass. Closes #6.
- **`templates/RUNBOOK.md`** — Strengthened post-deploy verification: explicit guidance to test through the actual execution context (`systemctl start`, `docker run`, CI trigger), not manual invocation. Includes comment block listing common sandbox constraints.

### Guide (README.md)
- Templates section updated with checklists directory link and description.
- "Growing from there" list updated with checklists as step 10.
- Version bumped to 1.5.0.

### Templates README
- `templates/README.md` — Added checklists entry to "The files" list and `checklists/` row to the tool-naming table.
- `templates/project-file.md` — Added commented-out "Before You Start" rows for checklists (opt-in). Version bumped to 1.5.0.

### Origin
Issues #3–#6 filed after analysis of the BMAD framework's code review workflow (validation checklists, git-reality validation, adversarial review) and a real-world incident where systemd sandbox constraints broke a service that passed all local tests.

## v1.4.0 (2026-04-03)

Freshness check — `/curate` now catches context rot from previous sessions, not just current-session work.

### Templates
- **`templates/curate.md`** — Added Step 0 (Freshness check) before existing steps. Checks four types of staleness: dead references (paths that no longer exist), stale memory (files untouched 30+ days), lingering gotchas (unresolved entries older than 14 days), and ground truth drift (downstream artifacts newer than their canonical source). Step 0 reports only — the engineer decides what to fix. Step 4 (Verify references) now skips when Step 0 already ran. Report template restructured to surface freshness findings.

### Guide
- **`docs/guide/03-the-loop.md`** — Surface phase now lists "Freshness check" as the first of four agent actions. Monthly audit repositioned as "deep audit" since basic staleness is caught every session.
- **`docs/guide/04-the-rhythm.md`** — `/curate` flowchart updated with Step 0 before Step 1. Monthly section renamed "deep audit" with clarification that per-session freshness checks handle basic staleness. Added warning sign: "References point to files that no longer exist." Full-picture diagram updated to show freshness check in end-of-session subgraph.

### Motivation
Inspired by community discussion around automated overnight context maintenance ("dreaming" loops). The core insight — that context structures rot between sessions and manual maintenance doesn't scale — is valid. Our adoption: human-triggered staleness detection built into the existing `/curate` skill, not autonomous overnight loops. Fits the framework's design: the agent surfaces problems, the engineer decides.

## v1.3.4 (2026-03-29)

Fix curate command path for Claude Code — skills, not commands.

### Templates
- Updated `templates/curate.md` — changed Claude Code install path from `.claude/commands/curate.md` to `.claude/skills/curate/SKILL.md` with frontmatter example. The legacy `.claude/commands/` location is no longer discovered by Claude Code; skills require `SKILL.md` inside a named directory under `.claude/skills/`.

### Guide (README.md)
- Fixed three remaining references from `.claude/commands/curate.md` to `.claude/skills/curate/SKILL.md`: concept mapping table, "Automating the rhythm" paragraph, and "Growing from there" list.

### Adoption evidence
- [augur](https://github.com/ducroq/augur) hit the bug: `/curate` returned "Unknown skill" when installed at `.claude/commands/`. Confirmed working after moving to `.claude/skills/curate/SKILL.md` with frontmatter.

## v1.3.3 (2026-03-28)

Curate command template — automates the end-of-session self-learning loop.

### Templates
- Added `templates/curate.md` — end-of-session curation skill that automates gotcha review, pattern promotion, memory index update, and reference verification. For Claude Code, installs as `.claude/skills/curate/SKILL.md` giving a `/curate` skill. For other tools, use as an end-of-session prompt.

### Adopt prompt (adopt.md)
- Added Step 6: install the curate command during project scaffolding.
- Added curate template URL to the template list.

### Guide (README.md)
- Added curate command to the concept mapping table (Tool-Specific Setup).
- Updated "Automating the rhythm" paragraph to reference `/curate` instead of generic "please curate" phrasing.
- Added curate command to the "Growing from there" incremental adoption list.

## v1.3.2 (2026-03-27)

New anti-pattern: files with implicit runtime semantics.

### Guide (README.md)
- Added "Files with implicit runtime semantics" to What Doesn't Work — agents create config-format files "for documentation" that tooling auto-discovers and interprets at runtime (wrangler.toml, docker-compose overrides, .npmrc). Real incident: a review agent added wrangler.toml to document Cloudflare Pages settings; Cloudflare interpreted it at build time, breaking 7+ consecutive deploys.

## v1.3.1 (2026-03-27)

Negative results pattern, adoption evidence from a report-scoring adopter.

### Guide (README.md)
- Added "Negative results are knowledge" subsection under The Self-Learning Loop — documents the pattern of treating failed experiments as first-class findings that prevent future agents from retrying dead ends.

### Adoption evidence
- A report-scoring project adopted v1.3.0. Key evidence: LLM-assisted score adjustment calibrated on 64 held-out reports, proved harmful, documented as negative result in `memory/calibration-history.md`. INCOSE rule checker (Agent 6) calibrated on 186 reports — detectors tuned from 28 findings/report to 1 using corpus data.

## v1.3.0 (2026-03-26)

Self-learning review agents, non-code domain example, and three new patterns from adopting the framework for educational assessment.

### Framework
- **Self-learning agents** — New section in the self-learning loop: agents can surface their own blind spots. After completing a review, agents run a self-check against their issue categories and ask the user whether to promote new patterns. Closes the loop without requiring the user to notice patterns themselves.
- **Review agent pattern** — Formalized as a reusable skeleton. A review agent is an instruction document with: role + principles, typed issue categories, step-by-step procedure, structured output format, self-check step. Works for any domain (code review, rubric design, assessment audit, paper review).
- **Ground truth principle** — When multiple artifacts describe the same thing, designate one as canonical. Everything else aligns to it. Prevents drift when specs, rubrics, templates, and prompts all describe the same criteria.
- **Three-document pattern** — For structured evaluations, separate instructions (how to evaluate), criteria (how to score), and output template (what the result looks like) into three files. Prevents monolithic prompts that resist updates and drift from external criteria.

### Templates
- Added `templates/review-agent.md` — Reusable skeleton for domain review agents with operating principles, issue categories, review procedure, output format, self-check step, and rules. Includes comments explaining each section.

### Docs
- Added `docs/EXAMPLE-ASSESSMENT.md` — Second worked example: educational assessment system (non-code project). Demonstrates the layered model applied to university assessment with review agents, three-document pattern, ground truth principle, and self-learning loop in practice.

### Guide (README.md)
- Added "Self-learning agents" subsection under The Self-Learning Loop with flow diagram
- Added "Ground truth principle" and "Three-document pattern" under What Doesn't Work > Duplicating content
- Updated Templates section and Further Reading with new files
- Version bumped to 1.3.0

### Adoption evidence
- Framework adopted for an educational-assessment project: educational assessment system with 3 course modules (EVML ML/DL, EML), 4 review agents, and full self-learning loop. Non-code domain validates that the layered model works beyond software projects.

## v1.2.0 (2026-03-19)

In-repo memory by default, global file cliff guidance, and first ADR.

### Framework
- **In-repo memory over auto-memory** — Layer 3 location changed from "auto-memory directory (not in repo)" to in-repo `memory/` directory. Based on evidence from 28 projects where hidden auto-memory led to uncurated, orphaned, and invisible knowledge files.
- **Global file cliff** — new guidance on keeping the global instructions file lean and project-agnostic. Project-specific content belongs in project files, not the global file.
- **Commit by default** — replaced the "human benefit" heuristic for routing content. New guidance: commit memory to the repo by default; use auto-memory only for content you would never put in a repository.

### Guide (README.md)
- Layer 3 location updated to reference in-repo `memory/` with link to ADR-001
- Replaced auto-memory vs committed docs table with in-repo vs auto-memory table
- Added "The global file cliff" subsection under Cross-project knowledge
- Layer 4 location simplified to "in-repo `memory/`"
- Removed Claude Code-only note that directed non-Claude users to skip Layer 3

### Decisions
- Added `docs/decisions/` directory
- Added ADR-001: In-Repo Memory Over Auto-Memory — documents the decision, the three problems that motivated it, consequences, and migration guide

## v1.1.0 (2026-03-16)

Framework generalization, worked example, Cursor support, and adoption feedback from an early adopter project.

### Framework
- Generalized all guidance to be tool-agnostic — "project file" and "memory index" as primary terms, with tool-specific names as examples
- Agent-assisted framing throughout — retirement, course-correction, and monthly audits are agent-driven with human review
- Replaced domain-specific examples (GPU, calibration, scp/rsync) with universal scenarios (database migrations, auth patterns, debugging)

### Guide (README.md)
- Added "Works best for" qualifying section and "Minimum Viable Setup" guidance
- Added troubleshooting table (symptom → cause → fix) in Measuring Success
- Added parallel specialized review as a validation technique
- Added Cursor `.mdc` example with YAML frontmatter
- Added Layer 3 skip-ahead link for projects that don't need memory yet
- Added sections for multi-agent workflows, zero-doc projects, and feature branches
- Condensed processor cache analogy and reduced Documentation Rhythm / Self-Learning Loop redundancy

### Templates
- `memory-index.md` — "Recently Promoted" now says to retire entries immediately once they land in their destination, not at next audit
- `memory-index.md` — "Active Decisions" nudges toward creating an ADR if a decision survives more than one session
- `project-file.md` — "Before You Start" table gains an "Ending a session" row for end-of-session curation
- `gotcha-log.md` — defined `[PROMOTED]` and `[RESOLVED]` status tags
- `RUNBOOK.md` — added ~150-line document size heuristic (split and link when docs grow too large)

### Documentation
- Added `docs/EXAMPLE.md` — worked example showing populated files for a REST API project (Task Tracker)
- `METHODOLOGY.md` — added parallel specialized review as a validation technique; anonymized project references
- `templates/README.md` — points to adopt prompt for agent-assisted scaffolding

### Adoption
- `adopt.md` — review step reframed as "adjust what needs context only you have" rather than manual fill-in

## v1.0.0 (2026-03-13)

First stable release.

### Framework
- Layered model: project file (L1), runbook (L2), memory index + topic files (L3), gotcha log (L4)
- Auto-loading cliff concept with task-triggered pointers
- Self-learning loop: Capture > Surface > Promote > Retire
- Processor memory hierarchy analogy (miss cost asymmetry, eviction discipline, locality of reference)
- Promotion and retirement patterns for knowledge lifecycle
- Decision records (ADRs) as companion practice
- Session hooks and session strategy guidance
- Documentation rhythm (capture during work, curate at end-of-session)

### Templates (tool-agnostic)
- `project-file.md` — project identity, constraints, "Before You Start" table
- `memory-index.md` — auto-loaded index with topic file pointers, recently promoted section
- `gotcha-log.md` — structured problem/solution journal with promotion tracking
- `RUNBOOK.md` — operational principles and how-to

### Adoption
- `adopt.md` — agent-facing prompts for assess, adopt, and update workflows
- `templates/README.md` — tool-naming map (Claude Code, Codex, Cursor, Windsurf, Copilot, Aider)

### Documentation
- Tool-specific setup and concept mapping table
- Measuring success signals (working / failing)
- What doesn't work (anti-patterns)
- Landscape analysis, BMAD/spec-kit comparison, methodology docs
