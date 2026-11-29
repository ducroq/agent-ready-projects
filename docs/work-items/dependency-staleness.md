# Flag memory claims when the files they rest on change

## What & Why

A memory line can go stale silently when the files it describes change after it was written.
Today only a verify probe catches that, and few lines carry one.
The idea comes from ACA Next (`github.com/niwrA/aca-next`, a friend's reasoning engine).
There, a saved method is reused only while its dependencies are unchanged.
The proposal is that a memory line names the files it rests on.
A lint rule would then flag the line when any of those files changed after the line's date.
This is cheap and mechanical, and it targets the failure this repo keeps hitting: stale memory.

## Current Status

- [ ] Next: decide the marker syntax and where the line's date comes from (see Open Questions).
- [ ] Then: a lint rule plus a fixture with seeded stale and fresh lines.
- [x] 2026-11-29: work item opened. The ask, verbatim: "yes pls", answering "Want me to open a work item for it?"

## Decisions

- 2026-11-29: Flag the line rather than delete it or auto-fix it. A changed file may still agree with the line, so a person or agent judges.

## Open Questions

- Marker syntax: an HTML comment like `<!-- rests-on: path ... -->`, or reuse the verify-probe shape?
- Date source: a date written in the line, or the commit date from `git -C memory log`?
- Scope: `memory/` only (maintainer), or a shipped pattern for adopters (MINOR bump, tool-agnostic)?
- Overlap: does this replace some verify probes, or sit beside them?
- Second trigger: should a line also carry a review-by date, for claims no file change can stale (people, outside tools)?
- Noise: does a frequently edited file (CHANGELOG.md) make the flag fire too often to be read?

## Outcome

**Status**: in progress
**Date**:

**What happened**:

**What remains**:

**Related**: Kith `BACKLOG.md` ACA Next entry (`c24fc64`).
