# Flag memory claims when the files they rest on change

## What & Why

A memory line can go stale silently when the files it describes change after it was written.
Today only a verify probe catches that, and few lines carry one.
The idea comes from ACA Next (`github.com/niwrA/aca-next`), an outside reasoning engine.
There, a saved method is reused only while its dependencies are unchanged.
The proposal is that a memory line names the files it rests on.
A lint rule would then flag the line when any of those files changed after the line's date.
This is cheap and mechanical, and it targets the failure this repo keeps hitting: stale memory.

## Current Status

- [ ] Next: log each flag as a catch or noise. Propose to adopters after two catches.
  - 2026-12-07: 3 flags, 0 catches. All three lines were still true after a re-read. Two rest on `tests/lint/run.sh`, and a comment edit in another rule's block flagged them: a file shared by many rules is a noisy thing to rest on. The third rests on the rule 15 fixture, which did change near it.
- [x] 2026-12-06: 10 markers on real `memory/` lines (9 after one line was retired), each re-read first. None on `memory/MEMORY.md`: it loads every session, so a marker costs bytes there.
- [x] 2026-12-05: lint rule 25 (`tests/lint/rests-on.sh`) and fixture `tests/fixtures/rests-on/` (6 seeded flags, 3 mutants killed). The ask, verbatim: "finsih it, continue".
- [x] 2026-11-29: work item opened. The ask, verbatim: "yes pls", answering "Want me to open a work item for it?"

## Decisions

- 2026-11-29: Flag the line rather than delete it or auto-fix it. A changed file may still agree with the line, so a person or agent judges.
- 2026-12-05: Marker `<!-- rests-on YYYY-MM-DD: path ... -->` on the line it qualifies. The date is written, not taken from git, so a re-read clears the flag by moving the date.
- 2026-12-05: A file counts as changed when its last commit is on a later day, or it is dirty. A missing path is flagged too.
- 2026-12-05: Scope is maintainer `memory/` only, so no release bump. It sits beside verify probes and replaces none.

## Open Questions

- Ship to adopters? Reopen when the rule has flagged a line that was in fact stale, twice.
- Second trigger: a review-by date for claims no file change can stale (people, outside tools). Reopen on one such stale line found by hand.
- Noise: does a frequently edited file (CHANGELOG.md) fire too often to be read? Measure once ten markers exist.

## Outcome

**Status**: in progress
**Date**:

**What happened**:

**What remains**:

**Related**: Kith `BACKLOG.md` ACA Next entry (`c24fc64`).
