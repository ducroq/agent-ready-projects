# Skill delivery: two lessons from Orca's skills

## What & Why

Orca (github.com/stablyai/orca, MIT) ships agent skills that are built in two ways ours are not. Both bear on goals this repo already holds: adopter token cost, and safe upgrades of installed skills.

1. **Stub plus on-demand guide.** The installed `skills/orchestration/SKILL.md` is ~4 KB. It mostly tells the agent to run `orca skills get orchestration`, which prints the guide matched to the installed binary. Reference sections load only when a step names them (`--reference references/<file>.md`). Our skill templates are read whole on every run: 7–20 KB each (`wc -c templates/{release,curate,audit-context,review-changes,savepoint,update-drift}.md`, 2026-11-23).
2. **Add-only ledger of released digests.** `resources/skills/released-digests.json` keeps the sha256 of every version of every skill ever shipped. An upgrade can then tell an untouched old install (safe to replace) from one the user edited (leave alone). The generator's comment: "Digest ledger is add-only or older untouched SKILL.md installs become unrecognizable." Our `scripts/install-global-skills.sh` copies over the destination without looking (`cp "$src" "$DEST/$s/SKILL.md"`, line 262). For adopters, `grep -niE 'local(ly)? edit|customi|modified|overwrit|diverg' templates/update-drift.md adopt.md` returned nothing on 2026-11-23, so neither file appears to address an edited install. That grep is a lead, not a measurement: the first task below checks it.

Source read 2026-11-23: `skills/orchestration/SKILL.md`, `resources/skills/*.json`, `config/scripts/skills/bundle-generation/generate-skill-bundle-manifest.mjs`.

## Current Status

Savepoint 2026-12-07. The digest lesson is measured and dropped. Next: a design pass on the stub lesson.

- [x] **Digests, measured 2026-12-07, then dropped** (engineer). The release tags already are an add-only ledger. `git ls-tree` over 87 tags gives 124 distinct `SKILL.md` blobs, and `git hash-object <installed file>` looks one up, so a clone needs no ledger file. On the maintainer's machine all 5 global installs matched a released blob, and no edited copy of a global skill existed outside `_archive/`. Not built: `scripts/install-global-skills.sh` still copies over a differing destination (`cp`, line 262) without asking whether it is a released version. No case of harm is recorded.
- [ ] **Stub, next.** Start with the two largest skills (`templates/curate.md`, `templates/review-changes.md`): list the sections that only one step needs. Orca's stub works because a binary serves the guide; our skills install as one file, and `adopt.md` Step 6 tells an adopter to copy one `SKILL.md`. Check against #46 (closed) and `templates/README.md`.

## Decisions

- [2026-12-07] Drop the digest ledger: git tags already hold every released blob, and no edited install was found.
- [2026-11-23] One work item for both lessons: both are about how a skill reaches an adopter and stays correct there.

## Open Questions

From a sibling project session (2026-11-23), to test before adopting:
- Can a skill's text drift from the script it drives (e.g. audit-context Step 4 and `refcheck.py`)? Orca avoids this by having the binary serve the guide.
- Should a skill's description say when *not* to use it: no fan-out to workers unless asked, and reads stay with the agent? Our cost lessons are in memory, not in any skill.
- Before retrying a state-changing step (deploy, paid run), check whether it already took effect.

- Does splitting a skill into stub plus reference files hurt tools that load a skill as one file? `templates/README.md` is the naming map to check.

## Outcome

**Status**: in progress
**Date**:

**What happened**:

**What remains**:

**Related**: Orca repo above; #46; #198.
