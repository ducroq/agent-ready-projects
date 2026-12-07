# Repositioning: reference material

Moved out of `docs/work-items/repositioning.md` on 2026-11-05 to keep the savepoint short. Status and decisions stay there.

## Where the repo sits

A harness runs the agent loop. This repo runs nothing. It is the part of harness engineering
that **lasts across sessions and across harnesses**.

| Discipline | In this repo | Strength |
|---|---|---|
| Context engineering | Layered memory, task-triggered pointers, curate pruning, session-start token ratchet | Core |
| Evaluation engineering | Seeded-defect fixtures, review-bench scoring, `docs/seeded-defects-and-ablations.md`, lint | Strong |
| Observability | Gotcha, hypothesis and dead-end logs; CHANGELOG. They record lessons, not traces | Partial |
| Tool engineering | Skills and scripts the agent runs (curate, review-changes, `verify-runner.sh`, `refcheck.py`) | Partial |
| Loop engineering | Work items and savepoints run the cross-session loop; the model↔tool loop is the harness's | Light |
| Safety engineering | Hard constraints and review tiers; permissions and sandboxing are the harness's | Light |

## Landscape, 2026-10-21

What changed since the April pivot, and what it means for the pitch:

1. **"Harness engineering" is the 2026 frame.** It sits after prompt and context engineering,
   and covers context, tools, guardrails, feedback loops and observability ([Faros][faros],
   [Noqta][noqta], [Lyzr][lyzr]). These are vendor and blog sources, not primary ones.
2. **Context files are now measured, and the result is unflattering.** The ETH Zurich /
   LogicStar study (ICLR 2026, [arXiv 2602.11988][eth]) found repository context files give
   little or no gain in task success and raise inference cost by over 20%. Human-written,
   minimal files did best. This *supports* the repo's lean-context and token-reduction stance,
   and the pitch should cite it rather than ignore it.
3. **"Memory must be checked against the code" is no longer a unique idea.** A 2026-10-03 survey
   ([Dell, dev.to][dell]) lists several approaches: a commit-vs-spec drift hook, Sentry's
   SOURCES.md, a refresh command in Every's compound-engineering plugin, `rulesync generate
   --check`, and okl's executable lessons. It also reports that Copilot Memory validates facts
   before use; that is second-hand and not checked here. The April memo counted
   self-verifying memory as unique. **It is now a crowded idea.**
4. **Structural linters for context files exist**: ctxlint, agents-doctor, AgentLint, ailint
   ([survey of results][lint]). These overlap with lint rules and `refcheck.py`.
5. **Memory products** (Cognee, Mem0, Zep) sell retrieval over MCP ([Cognee guide][cognee],
   vendor-written). That is a different layer: they store and fetch, they do not curate or
   verify.

**What still looks unclaimed:** testing the checks themselves. Every tool above checks the
context; none of the ones found shows that its checks catch seeded failures. That is the
argument of `docs/seeded-defects-and-ablations.md`: "a check that finds nothing has told you
nothing." The other gap is the **whole lifecycle** (capture, promote, verify, retire) in plain
files any harness can read, instead of a single linter or a hosted store.

## Drafts

### Problem sentence (pick one)

- A. *Your agent's project notes go stale, and it keeps acting on things that stopped being true.*
- B. *Every agent tool can load your project notes. None of them tells you when the notes are wrong.*
- C. *Context files cost tokens on every task and, measured, barely help. Keep only what earns
  its place, and prove it is still true.*

### One-line description

> **Agent-Ready Projects: persistent context engineering for any coding agent.** Project memory
> loaded by task, kept true by self-checks, improved session over session, and evaluated with
> seeded defects.

### Proof paragraph

> Most tools that check agent context have never been shown to catch anything. This one has.
> In its own repository, a structural rule matched 0 of the 4 references it existed to
> validate, for its whole life, and stayed green. A rule comparing a template to its installed
> copy passed for eight releases while both copies held the same syntax error. Neither was
> found by reading. Both were found by running the check against failures planted on purpose.
> Every check here ships with such a fixture, so "all clean" means something.

(Examples from `docs/seeded-defects-and-ablations.md`; keep them in step with that page.)

### Demo outline (about one minute of reading)

1. A small repo whose project file says "run tests with `make test`", backed by a verify probe.
2. The Makefile is replaced by `just`. Nothing else changes.
3. Next session: the probe fails and names the stale line before the agent acts on it.
4. The agent fixes the line; the probe passes.
5. Second beat: remove the probe's teeth (make it always pass). The seeded-defect fixture goes
   red. The check is itself checked.

[faros]: https://www.faros.ai/blog/harness-engineering
[noqta]: https://noqta.tn/en/blog/harness-engineering-ai-agents-production-ready-2026
[lyzr]: https://lyzr.ai/blog/harness-engineering-for-ai-agents/
[eth]: https://arxiv.org/abs/2602.11988
[dell]: https://dev.to/emeraldleaf/what-keeps-an-agent-setup-true-2ggp
[lint]: https://forum.cursor.com/t/built-a-small-cli-to-detect-agents-md-drift-missing-commands-dead-paths-conflicting-nested-files/159582
[cognee]: https://www.cognee.ai/blog/guides/memory-tooling-ai-coding-agents

## EXP-001 to EXP-003 history

Moved out of `docs/work-items/repositioning.md` on 2026-12-07, unchanged.

- [x] **Hand-check of 20 covered repeats, 2026-11-05**: yes 0, no 20, unclear 0. One rater, not blind.
  13 were pipe filters, such as `grep -v` on another command's output, which no note could answer.
  The other 7 needed live values or every use. So "covered" means named, not answered, and the
  "notes get ignored" claim stays out of the pitch. Details: lab folder, `hand-check-2026-11-05.tsv`.
- [x] **EXP-003 decided 2026-11-05 (owner): run it frozen, report both.** The parser counts pipe
  filters as searches. Dropping them moves EXP-002's M1 from 13.2% to 10.3%; also dropping searches
  of memory files (a rough path match) gives 7.0%, below the 10% bar that skips phase 2. Both are
  after the fact. EXP-003's frozen result stays the official one. Beside it, report M1 and M2 with
  `<stdin>` events removed, then with memory-file paths removed too, using the same match as
  `hand-check-sample.py` in the lab folder.
- [x] **EXP-003 run 2026-11-25: confirms EXP-002** (branch 4 in both). Pins passed, the instrument
  check passed, and the parser was identical to `b77b45e`. 512 pooled main sessions; no event shared
  with EXP-002. The parser only selects files before a cutoff, so it read a symlinked view of later files.
  The frozen text sets no upper bound; files changed after the run began (19:15 that day) were skipped.
  Artifact: `experiments/artifacts/exp003-grep-vs-memory.json` (its `experiment` field is hardcoded EXP-001).

  | Count | M1, EXP-002 | M1, EXP-003 | M2, EXP-003 |
  |---|---|---|---|
  | Frozen (official) | 13.2% | 13.4% | 28.5% |
  | No `<stdin>` (after the fact) | 10.3% | 9.96% | 29.8% |
  | Nor memory files (after the fact) | 7.0% | 7.2% | 33.6% |
  | Frozen parser, blob lines removed (after the fact) | not run | 13.6% | 29.2% |

  Branch 4 means repeats are mostly absent from memory; it does not say a note would have helped (the
  hand-check found 0 of 20). Without `<stdin>`, M1 sits on the 10% bar (9.96%; 10.3% with blob lines also
  removed). Without memory files too, it is below the bar (7.2%; 7.5%). The blob-free rerun read 2,606
  files against 2,611, because sessions still being written had passed the upper bound.
- [x] **Parser defect found in the run**: newer transcripts hold `api-request-blob` entries that repeat
  a tool call without a `cwd`. When one comes first, the parser keeps it and drops the real call (4,404
  pooled main events lost). It does not change the branch. EXP-004 pins the same parser. Across all
  repos, 72 of 911 main transcripts from before the cutoff hold such entries, against 559 of 564 after
  it (`blob-count.sh` in the lab folder). R7 alone was not measured. Pooled, the defect lowers M1 by 0.3 points, so it may lean toward "holds".
  Decided 2026-11-25 (owner): EXP-004 keeps its pinned parser. Report a second count with the blob
  lines removed beside it. The frozen count decides.
