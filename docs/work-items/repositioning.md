# Repositioning: describe the repo in harness-engineering terms

## What & Why

Nobody outside the maintainer's own projects has adopted the framework. The 2026-04-14 pivot
(`memory/project_framework_pivot.md`) stopped promoting it for the same reason. Since then the
field has settled on a vocabulary ("harness engineering", with context engineering as one of
its pillars) that the README does not use. This item drafts a description that fits that
vocabulary and checks it against the October 2026 landscape. **Whether to re-promote is still
the maintainer's call.** Nothing here touches an adopter-facing surface yet.

## Current Status

Savepoint 2026-10-22. Done: the six-discipline mapping, the landscape scan, the drafts, the
decisions below, EXP-001/EXP-002 (13.2% of searches repeat an earlier session; 29% of the
checkable repeats were already in memory), and EXP-005/006, pinned (#252): five adopters' own
slim-downs (R1, R2, R3, R5, R6) as subjects, with EXP-004's controls narrowed to the other 11.
Switch commits are in H-032. 2026-12-06 (engineer): R5 dropped, never switched, so four subjects remain. EXP-004 dropped: EXP-005 tests the same hypothesis.

- [x] **EXP-001 to EXP-003, done 2026-11-25**: EXP-003 confirms EXP-002. Frozen counts: 13.4% of
  searches repeat an earlier session, and 28.5% of checkable repeats were already in memory.
  A hand-check (one rater, not blind) found 0 of 20 covered repeats that a note could have answered. So "covered" means
  named, not answered, and the "notes get ignored" claim stays out of the pitch.
- [x] **Parser defect, found 2026-11-25**: newer transcripts hold blob entries that hide real tool
  calls. Pooled, the defect lowers M1 by 0.3 points, so it may lean toward "holds". The owner
  decided that day, for EXP-004 only: keep the pinned parser and report a second count with the
  blob lines removed; the frozen count decides. EXP-004 is dropped. EXP-005/006 pin the same
  parser, and the same rule covers them (engineer, 2026-12-07). The after-the-fact counts and the defect's detail
  are in the archive file under "EXP-001 to EXP-003 history".
- [ ] **Open policy questions from the 2026-10-22 feedback; decide with EXP-005's result, not before**:
  a frozen/lite profile where not following every release is not drift; "never hand-maintain a
  number a script can derive"; curate/audit-context on a trigger, not every session; a
  meta-vs-code touch ratio per release; whether ADR-001 still holds (four of five wanted one index,
  three in auto-memory). Replies to adopters gave facts only. Defects found: #253 to #256.
- [x] ~~The EXP-004 switch in R7~~: dropped 2026-12-06 (engineer).
- [ ] **If EXP-005 holds**: draft the slim front door, build the demo, write the post. First, a
  deeper search for any context checker that tests its own checks (sentence B depends on it).
- [ ] **Only after outside uptake**: README/GUIDE edits, which are a CHANGELOG-noted release.

## Reference

The six-discipline mapping, the 2026-10-21 landscape scan and the drafts (problem sentences,
one-line description, proof paragraph, demo outline) are in
`docs/work-items/archive/repositioning-reference.md`. Read it when drafting the front door,
demo or post.

## Decisions

- [2026-10-21] Position as a layer *under* any harness, not as an "uber-harness". A harness
  runs the loop; this repo supplies durable context and its checks, so competing with Claude
  Code or Cursor would misdescribe it.
- [2026-10-21] Lead the pitch with seeded-defect evaluation, not self-verifying memory. The
  landscape scan shows the second has become common.
- [2026-10-21] Test before re-promoting: one post built on the demo, then watch for adopters
  outside the maintainer's projects. The README stays as it is until then.
- [2026-10-21] Problem sentence B. It avoids arguing over whether context files help at all.
- [2026-10-21] Answer the ETH Zurich study by using it: it measured one-off issue fixes, not
  memory across sessions or verified context. Its own advice (minimal, non-standard practices,
  evaluate before deploying) matches this framework's.

## Open Questions

- `templates/project-file.md` has `## Architecture` and `## Key Paths`: the repository overviews
  ETH found do not help, and grep can find. EXP-005's subjects slimmed theirs; decide after it reads.
- Where to post: the augmented-engineering site, dev.to, or Hacker News?

## Outcome

**Status**: in progress
**Date**:

**What happened**:

**What remains**:

**Related**: `memory/project_framework_pivot.md`, `docs/seeded-defects-and-ablations.md`, `docs/work-items/archive/repositioning-reference.md`
