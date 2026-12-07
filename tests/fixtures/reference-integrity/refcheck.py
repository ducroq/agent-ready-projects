#!/usr/bin/env python3
"""Reference implementation of audit-context Step 4 (reference integrity).

    python3 refcheck.py [--legacy] [--verbose] [--sibling-root DIR] [--ext a,b] <repo-root> <doc> [<doc> ...]

This exists so that a change to Step 4 can be *tested* rather than asserted.
Run run.sh in this directory to exercise it against a fixture that seeds the
failures Step 4 must catch.

⚠️ THIS IS STEP 4'S RUNTIME, since v1.40.0 (commit 6e24366). The step says
"Run the checker; do not re-derive its rules" and hands the adopter a path into
this framework's clone. A fix here reaches every adopter who runs the step AS WRITTEN --
which is not all of them; see the fallback gap in the next paragraph. It is not
an oracle any more, and a fix here counts against the issue it closes.
This paragraph said the opposite until 2026-09-14, two releases later (#185).

Distribution was the shelved blocker, recorded in docs/work-items/archive/model-fit.md
(which says the INSTALLER copies only SKILL.md; the "never reaches an adopter
repo" phrasing is this header's own former wording, not a quote from that file). It was solved
in the other direction -- the script is not shipped to the adopter, the adopter is
sent to the script. The second blocker is still live and still unsolved: there is
no manual fallback, so an adopter with no clone at that path gets a shell error
and no Step 4 at all. The last fallback written omitted the report-shape split and
silently reproduced the v1.15.0 defect it replaced, which is why none is written
here rather than a bad one (#185).

Since #332 the report explains itself: each section with members prints its own
legend, and an exit-2 verdict prints how to report and gate it. The skill names the
three outcomes and the exit codes; what a section means is stated HERE, in the
output, and a legend is normative for the agent reading it. Change one only with
a fixture row asserting it (run.sh L1-L5).
The extraction and resolution RULES are no longer stated there at all: they moved
to SPEC.md beside this code at v1.40.0, and SPEC.md defers to the script.

Output sections: FINDINGS (broken or ambiguous — the defects), RESOLVED BELOW
RUNG 1 (enumerated, not defects), SKIPPED as asserted-absent, PATH SHAPES NOT
EXTRACTED (shapes outside the population, each labelled — #122), UNCONFIRMED
(what this run could not decide), extensions in the tree the extractor misses,
and — only when they apply — DOCUMENTS NOT READ and REFERENCES NOT EXTRACTED
(backticked references in an unlisted extension, counted — #199).
LINKED WORKTREES NOT SEARCHED prints only when a walk left one out (#277).
By default (#306) PATH SHAPES NOT EXTRACTED, both SKIPPED sections and LINK URLs
NOT CHECKED print their header and count only; `--verbose` lists their rows.
Every other section lists in full either way.
On the default path a LIVENESS line always prints: the run seeds its own fabricated path (and,
with a real neighbour reachable, a throwaway neighbour with a present and an absent path
for rung 4) and, if any is ruled wrongly, exits 70 (CHECKER NOT ALIVE), overriding the verdict.
The RUNG 4 COVERAGE line always prints; only its explanatory body is conditional
on there being no neighbour (#97). On the default path a VERDICT line closes the report and
names the exit status, so the two cannot drift apart unnoticed; `--legacy` is a
re-derivation of the v1.15.0 numbers and prints no verdict; it returns 0 on any
run that reaches it, which a usage error does not.

Exit (default path): 0 clean; 1 something was ruled on — a finding a rung
actually decided, or a document that could not be read; 2 nothing was ruled on
but something was left undecided, because rung 4 had no neighbouring repo to run
against (#93). **2 is still non-zero** — a gate written as `refcheck.py ... && ...`
behaves exactly as it did before, and only a caller that opts in
(`|| [ $? -eq 2 ]`) accepts an undecided run. A usage error exits **64**
(`EX_USAGE`), so a typo'd flag cannot be read as either verdict. **70**
(`EX_SOFTWARE`): the liveness self-test failed or could not run, so no verdict stands.

**Backticked paths and markdown-link URLs are extracted; a bare prose path is
not.** A link's *label* is a display name and is masked before extraction, while
its URL is checked in the label's place (#55); a URL the whitelist declines is
listed under LINK URLs NOT CHECKED rather than dropped. An all-empty report is
still not by itself proof of a clean document — check the document's style, and
check that DOCUMENTS NOT READ is absent, before reading empty as passing.
"""

import re
import sys
import pathlib
import os
import shutil
import tempfile

# The verdict a reference gets when every rung that could run has run and none
# of them could rule on it, because rung 4 needs a neighbouring repo on disk and
# none was reachable. It is deliberately a distinct string from a plain
# `UNRESOLVED`: the two look identical to a reader and exited identically to a
# gate, which made the exit status a property of WHERE the audit ran rather than
# of what it audited (#93). A correct repo whose neighbours are simply not
# checked out — CI, a fresh clone, a container — failed on its environment.
UNCONFIRMED = 'UNRESOLVED (unconfirmed: rung 4 did not run)'

# Extensions the extractor recognises. NOT a closed world: `unknown_extensions`
# below reports what the tree contains that this list misses, so a repo whose
# primary sources are .tf/.ipynb/.kt cannot be silently un-audited.
EXT = (
    'py|md|yaml|yml|json|jsonl|sh|bash|zsh|ini|cfg|conf|toml|txt|csv|tsv|sql|db'
    '|xml|html|css|js|ts|tsx|jsx|mjs|mts|cjs|cts|rs|go|java|rb|php|c|h|cpp|hpp|cs|kt|swift|r'
    '|lock|env|example|service|timer|socket|gitignore|dockerfile|tf|ipynb|proto'
    '|vue|svelte|rst|log|tag|svg|png|qmd'
    # #199 — a DOCUMENTS repo's references. Measured on one adopter keeping
    # correspondence, invoices, bookkeeping and LaTeX: 25 references invisible
    # against 15 visible, the heaviest finding of the run inside the blind spot.
    '|pdf|docx|doc|xlsx|xls|eml|msg|ics|tex|bib|cls|sty|odt|ods|jpg|jpeg'
)
# `<` and `>` are in the class so that `docs/work-items/<slug>.md` is EXTRACTED.
# Leaving them out looked like the skip working — the path simply never
# reached the checker, so it could be neither reported nor counted, which is
# the silent-skip failure this file exists to prevent (#45). PATH_RE and
# URLPATH_RE are compiled from EXT by `_set_ext` below, with the shape table.

# Some EXT entries are FILENAME-shaped, not extension-shaped, and the rule
# matches the tail of any dotted token — so `env` captures `process.env`, a
# ubiquitous code identifier and a guaranteed phantom: no such file exists and
# none was ever meant to. That is the failure the whitelist exists to prevent,
# arriving through it rather than around it (#70).
#
# Keep such a token only when it still looks like a path: it contains a `/`, or
# it starts with a `.` — `.config.env`, NOT `.env.example`, whose extension is
# `example` and which therefore never reaches this test. A bare `.env` never
# matched anyway —
# PATH_RE needs a dot with something before it.
#
# ⚠️ Measured cost, stated rather than hidden: a bare `settings.env` written
# with no directory is no longer extracted. Both shapes are seeded in the
# fixture (T17 keeps the path form reported, N15 keeps `process.env` silent).
# Only `env` is listed. `example`, `gitignore` and `dockerfile` are the same
# shape and are deliberately NOT included — no collision has been measured for
# them, and tightening on argument rather than evidence is how a check loses
# sensitivity nobody notices.
IDENTIFIER_EXT = ('env',)

# #165/#176 — the same phantom class arriving through a door IDENTIFIER_EXT
# cannot close. A token that is ENTIRELY extension segments (`.d.ts`) is an
# extension NAMED AS A TERM, not a path, and no rung can ever resolve it. It
# cannot join IDENTIFIER_EXT: that rule tests the LAST segment, and `ts` there
# would drop every real bare `.ts` reference.
#
# ⚠️ A DENYLIST, not a shape rule, and the shape rule was measured before it was
# declined. `^\.[A-Za-z0-9]{1,4}(\.[A-Za-z0-9]{1,4})+$` looks equivalent and
# silences `.meta.json` and `.key.json` too — both real filenames in the 33-repo
# estate #165 scanned. The bound is proposed in #176, which checks it against
# `.gitignore` and `.env.example`; `.pa11yci.json` comes from #165's list. Each
# of those carries a segment longer than four characters (`example`, `pa11yci`),
# which is exactly why the bound survives them -- and why checking only them
# measures nothing about the tokens it does eat. The blanket "leading dot, no
# slash" version is worse again: 13 tokens / 50 occurrences of coverage for one
# phantom, and the dropped tokens stop being resolved, excused OR reported (#45).
#
# Seeded with `d.ts` alone — the one collision measured in a real tree.
# `min.js`, `test.ts`, `spec.ts` and `stories.tsx` are the same shape and are
# deliberately NOT listed, per the IDENTIFIER_EXT comment above: tightening on
# argument rather than evidence is how a check loses sensitivity nobody notices.
COMPOUND_EXT = ('d.ts',)


def _is_compound_ext_noun(frag):
    """True for a token that is only extension segments, e.g. `.d.ts`."""
    return frag.startswith('.') and frag[1:].lower() in COMPOUND_EXT


def _is_identifier_not_path(frag):
    """True for a dotted code identifier wearing a whitelisted extension."""
    ext = frag.rsplit('.', 1)[-1].lower()
    if ext not in IDENTIFIER_EXT:
        return False
    return '/' not in frag and not frag.startswith('.')

STATE_DIRS = ('data/', 'state/', 'cache/', 'logs/', 'run/', 'var/', 'artifacts/')
STATE_SHAPE = re.compile(r'(_state\.json|_health\.json|\.pid|\.sock)$')
# NB: there is deliberately no 'bare lowercase .json' rule. One existed and was
# removed — it classified package.json, tsconfig.json and package-lock.json as
# runtime state, i.e. as correctly-absent. A committed lockfile is not runtime
# state. The documented test is a state DIRECTORY or a state-file SHAPE; keep it
# that way, and see docs/reference-integrity.md before widening either.
# #108 — a SOURCE FILE under a state directory is still source, and its absence
# is still a real break. `templates/audit-context.md` rung 3 already says so:
# "runtime state is data — a source file whose name merely contains 'cache' or
# 'state' is still source". The implementation applied the DIRECTORY signal
# without that carve-out, so an adopter's seeded `data/fabricated_source.py` and
# `data/nope_not_real.json.py` were both excused as runtime state and the run
# reported CLEAN. The check disagreed with its own spec, losing sensitivity.
#
# ⚠️ Extensions only, not a content test — and the list is DELIBERATELY SHORT.
# A first version included `.ts .js .php .c .h` and a comment claiming the only
# residual gap was a generated `data/schema_pb2.py`. That claim was unmeasured
# and wrong: review produced three ordinary real-world runtime paths it broke —
#   var/cache/prod/App_KernelProdContainer.php   Symfony's compiled container
#   data/segment0001.ts                          MPEG transport stream, not TypeScript
#   cache/bundle.js                              bundler cache output
# All three went from `runtime state` to a bare UNRESOLVED, which is exactly the
# unactionable row #118 exists to reduce, since their heads (`var`, `data`,
# `cache`) exist locally so #118's hint cannot fire either. An extension whose
# meaning depends on the ecosystem is not evidence of source.
#
# So: only extensions with no common data or build-artifact meaning. Anything
# ambiguous stays excused — losing sensitivity for the adopter's actual reported
# case (`.py` under `data/`) is not worth manufacturing findings on real state.
#
# ⚠️ NOT applied to check_legacy(), which reproduces v1.15.0 faithfully so the
# changelog's "before" number stays re-derivable from the same instrument. Its
# arm is written `elif`, which is what distinguishes the three call sites.
SOURCE_EXT = ('.py', '.sh', '.bash', '.zsh', '.rs', '.go', '.java', '.rb',
              '.cpp', '.hpp', '.cs', '.kt', '.swift', '.vue', '.svelte',
              '.proto', '.jsx', '.tsx')


def _is_source_file(frag):
    return frag.lower().endswith(SOURCE_EXT)


PRUNE = {'.git', 'venv', '.venv', 'node_modules', '__pycache__', 'target', 'dist'}

# Span-scoped, NOT line-scoped. A line may retire one path and name its live
# replacement in the same sentence; skipping the line loses the replacement.
STRIKE_RE = re.compile(r'~~(.+?)~~')
# The retired path may be written as a backticked span or as a markdown link;
# before #55 only the first form existed here, and masking the link label made
# the second form stop being covered at all — a deliberate deletion reported as
# a break. Seeded as N27.
DELETED_RE = re.compile(r'\*\*Deleted\*\*:?\s*(\[[^\]\[]*\]\([^()\s]+\)|`[^`]+`)')
# `<!-- placeholder -->` mirrors the file's existing `<!-- verify: -->` idiom:
# invisible when rendered, greppable, machine-readable.
PLACEHOLDER_RE = re.compile(r'<!--\s*placeholder\s*-->')
SPAN_RE = re.compile(r'`[^`]*`')

# #122 — the report has no way to say "I did not look at this". `PATH_RE`'s
# character classes hold no `{`, `[`, `:` or `\`, and its first class no `/`, so
# five reference shapes are silently OUTSIDE the population: brace expansions,
# bracket placeholders, root-absolute paths, Windows paths and UNC paths. An
# adopter whose project file names `C:\dev\notes.md` gets CLEAN from a run that
# never looked at it, and nothing says so.
#
# ⚠️ The step's own doctrine is "report what the extractor dropped" — and what it
# reported was dropped EXTENSIONS. A dropped SHAPE had no equivalent line, so the
# one instrument built to make an omission visible was scoped to the wrong axis
# for this class. That is the negatives rule turned on the step itself.
#
# This is the issue's option (a): NAME what was skipped, decide nothing. Widening
# the population and giving each shape a rung is option (b), which needs a
# disposition decision per shape and seeded cases per shape; nothing here
# forecloses it.
#
# ⚠️ NAMED SHAPES, not a generic separator class — and the generic version was
# written first, MEASURED, and refuted. `[/\\{[]` plus an extension tail looked
# conservative and reported 61 entries / 26 distinct tokens over this repo's own
# tracked markdown, most of them not path references at all: `X\.Y\.Z` (a
# regex), `@types/node/index.d.ts` (an npm package), a git ref ending `v4.4.0`.
# That is the #70 phantom class rebuilt one section down, in the file whose
# whole subject is not doing that. The negative controls it shipped with were
# `process.env`, `.d.ts`, `npm run build` and `os.path.join` — the four the
# author already had in mind, which measures nothing.
#
# Each shape is listed and LABELLED, so the section states which one every entry
# is and its footer cannot drift from its contents. Adding a shape means adding
# a row here — the visible edit that widening a character class is not.
# ⚠️ The tail is the EXTRACTOR'S OWN whitelist, not a generic `[A-Za-z0-9]{1,5}`.
# The generic form let ordinary subscript code in: `rows[0].value`,
# `cfg["db"].host`, `df.loc[0].name` and `Optional[Path].name` are all
# "bracket placeholder" under it, and none is a path. Keying on EXT also keeps
# the two omission axes from overlapping — `.cursor/rules/*.mdc` is dropped
# because `mdc` is not whitelisted, which is the EXTENSIONS line's business, and
# reporting it here would label a whitelist miss as a shape miss.
SHAPE_HEADS = (
    ('brace group',         r'^[^\s`]*\{[^\s`]*\}[^\s`]*'),
    ('bracket placeholder', r'^[^\s`]*\[[^\s`]+\][^\s`]*'),
    ('root-absolute',       r'^/[^\s`]*'),
    ('home-relative',       r'^~/[^\s`]*'),
    ('Windows path',        r'^[A-Za-z]:\\[^\s`]*'),
    ('UNC path',            r'^\\\\[^\s`]+'),
)


def _set_ext(ext):
    """Rebuild EVERY regex compiled from EXT. They are built from it, so
    assigning EXT alone changes nothing and the run reads exactly like a working
    one — the failure an adopter's wrapper hit patching EXT from outside (#199)."""
    global EXT, PATH_RE, URLPATH_RE, TAIL, UNEXTRACTED_SHAPES
    EXT = ext
    PATH_RE = re.compile(r'`([A-Za-z0-9_.<][A-Za-z0-9_./*<>-]*\.(?:' + EXT + r'))`')
    URLPATH_RE = re.compile(r'^[A-Za-z0-9_.<][A-Za-z0-9_./*<>-]*\.(?:' + EXT + r')$')
    TAIL = r'\.(?:' + EXT + r')$'
    UNEXTRACTED_SHAPES = tuple((lbl, re.compile(h + TAIL)) for lbl, h in SHAPE_HEADS)


_set_ext(EXT)


def _unextracted_shapes(raw_line):
    """Backticked spans that look like a path and that PATH_RE did not take."""
    out = []
    for m in SPAN_RE.finditer(raw_line):
        frag = m.group(0).strip('`').strip()
        if not frag or PATH_RE.fullmatch('`' + frag + '`'):
            continue
        if URLISH.match(frag) or '://' in frag:
            continue
        for label, rx in UNEXTRACTED_SHAPES:
            if rx.match(frag):
                out.append((frag, label))
                break
    return out
# A markdown link's TEXT is a display label, not a reference (#55). The house
# style this framework recommends is exactly ``[`writing-guide.md`](templates/writing-guide.md)``
# — a backticked filename as the label with the real path in the URL — so the
# better a document follows the convention, the more phantom collisions the
# label generates, and the pressure is to stop backticking link text, which
# makes the docs worse. Mask the label, then extract the URL, which is the
# reference. Masking ALONE would be a loosening with no compensating check: the
# label used to give a broken URL accidental coverage, since a label matching
# its own target reported UNRESOLVED when the target was missing.
LINK_RE = re.compile(r'\[([^\]\[]*)\]\(([^()\s]+)(?:\s+"[^"]*")?\)')


def _mask_link_labels(line):
    """Blank the TEXT of every markdown link, preserving offsets, so the label
    is not extracted as a path. The URL is left in place; it is extracted
    separately by _link_urls()."""
    def sub(m):
        whole = m.group(0)
        label = m.group(1)
        i = whole.index('[')
        return whole[:i + 1] + ' ' * len(label) + whole[i + 1 + len(label):]
    return LINK_RE.sub(sub, line)


def _link_urls(line):
    """Markdown-link URLs on this line, as (start, end, url, why).

    `why` is None when the URL is a checkable path. Otherwise it names the
    reason it is not, and the caller must REPORT that rather than drop it: the
    label used to give these accidental coverage, so silently declining them
    would trade a phantom for a silent skip — the class this whole file exists
    to prevent (#45). Measured on five broken-link shapes where the label was
    the only coverage, dropping them silently took the findings from 5 to 1."""
    out = []
    for m in LINK_RE.finditer(line):
        raw = m.group(2)
        st, en = m.start(2), m.end(2)
        url = raw.split('#', 1)[0].strip()
        if not url:
            out.append((st, en, raw, 'an in-page anchor, no file named'))
        elif URLISH.match(url) or ':' in url.split('/', 1)[0]:
            out.append((st, en, url, 'an external URL, not a path in this tree'))
        # Root-relative BEFORE the whitelist test, or the reason printed is
        # simply wrong: `/docs/GUIDE.md` failed URLPATH_RE on its leading slash
        # and was reported as "extension outside the whitelist: .md" — and `.md`
        # is whitelisted. Root-relative is the standard GitHub link form, so it
        # is a message an adopter meets early and is misled by. Declined rather
        # than resolved because "root" is ambiguous here: a docs site's root and
        # the repo root are frequently not the same directory.
        elif url.startswith('/'):
            out.append((st, en, url,
                        'root-relative; this checker resolves from the repo root '
                        'and cannot tell that apart from a docs-site root'))
        elif URLPATH_RE.match(url):
            out.append((st, en, url, None))
        elif url.endswith('/'):
            out.append((st, en, url, 'a directory, not a file'))
        else:
            ext = url.rsplit('.', 1)[-1] if '.' in url.rsplit('/', 1)[-1] else ''
            out.append((st, en, url,
                        'extension outside the whitelist: .%s' % ext if ext
                        else 'no extension, so no whitelist entry can match it'))
    return out


# A link-shaped construct LINK_RE cannot parse: nested brackets, a `]` inside the
# label, parentheses inside the URL, an angle-bracket URL, a reference-style
# `[text][ref]`. Each one drops BOTH the label and the URL, so the reference
# vanishes entirely — no finding, no enumeration. Counting them is what keeps
# "never dropped" from being a false absolute.
LINKISH_RE = re.compile(r'\]\s*[\(\[]')


def _unparsed_links(raw_line):
    """How many link-shaped constructs LINK_RE failed to parse on this line."""
    return max(0, len(LINKISH_RE.findall(raw_line)) - len(LINK_RE.findall(raw_line)))


def _candidates(raw_line):
    """Every path-shaped candidate on the line, as (start, end, frag), in source
    order: backticked spans with markdown-link LABELS masked out, plus the URL
    of each markdown link that is a checkable path.

    One extractor for all three consumers — the strikethrough/`**Deleted**`
    skip collectors, the span-scoped placeholder arithmetic, and the rung
    ladder — because they must agree on what a candidate IS. They did not on
    the first draft of #55: masking the label removed the only backticked token
    from a struck span, so `~~[`old.py`](src/old.py)~~ was removed` stopped
    being suppressed and a deliberate retirement was reported as a break, while
    a placeholder on a link reported COVERS NO PATH *and* excused the path in
    the same run. Measured against HEAD, both directions."""
    masked = _mask_link_labels(raw_line)
    out = [(m.start(1), m.end(1), m.group(1)) for m in PATH_RE.finditer(masked)]
    out += [(st, en, u) for st, en, u, why in _link_urls(raw_line) if why is None]
    out.sort()
    return out


def _mask_spans(line):
    """Blank code spans, preserving offsets, so a marker that is *mentioned*
    inside backticks (any doc explaining the convention, including this file)
    is not read as a marker in use."""
    return SPAN_RE.sub(lambda m: ' ' * len(m.group(0)), line)
# A `<...>` segment announces itself; `docs/work-items/<slug>.md` needs no marker.
ANGLE_SEG_RE = re.compile(r'<[^<>/]+>')
# #155 — the ASSERTION, not one spelling: `! test -f x`, `! [ -f x ]`,
# `test ! -f x`, `[ ! -f x ]`, and `-e` for each. A plain `[ -f x ]` has no `!`
# and must stay a reference (T66). The `find`-plus-empty idiom is not covered.
NEG_OP_RE = re.compile(r'!\s*(?:test|\[)|(?:test|\[)\s+!')
NEGATED_RE = re.compile(
    r'(?:!\s*(?:test|\[)\s+-[fe]|(?:test|\[)\s+!\s+-[fe])\s+[`"\']?([A-Za-z0-9_./-]+)')


# Linked worktrees left out of a walk, printed so the skip is never silent (#277).
SKIPPED_WORKTREES = set()


def _own_worktree(git_file, root):
    """True when a `.git` FILE marks a linked worktree of the repo at `root` (#277).

    All three links must hold, because each failure mode is a real tree. `commondir`
    exists only in a linked worktree's git directory, so a submodule fails. It must
    lead to `root/.git`, so another repo's worktree or a bare layout (where every
    checkout is a worktree and there is no other copy) fails. The back-pointer must
    name this file, so a `cp -a` of a worktree, a real second copy, fails. A failure
    of any kind means "walk it", which is what happened before this check.
    """
    try:
        line = git_file.read_text(encoding='utf-8', errors='replace').splitlines()[0]
        if not line.startswith('gitdir:'):
            return False
        admin = git_file.parent / line[len('gitdir:'):].strip()
        common = admin / (admin / 'commondir').read_text(encoding='utf-8', errors='replace').strip()
        back = admin / (admin / 'gitdir').read_text(encoding='utf-8', errors='replace').strip()
        return (common.resolve() == (root / '.git').resolve()
                and back.resolve() == git_file.resolve())
    except (OSError, ValueError, RuntimeError, IndexError):
        return False


def _tree(root, skip_worktrees=True):
    kept, git_files = [], []
    for p in root.rglob('*'):
        if not p.is_file():
            continue
        if p.name == '.git':  # read here: PRUNE drops every `.git` path below
            git_files.append(p)
        if not PRUNE & set(p.parts):
            kept.append(p)
    # A repo's own linked worktree is a second checkout, not a second copy of each
    # file: counted, one session's temporary worktree became a false COLLISION in
    # another repo's audit (#277).
    linked = {p.parent for p in git_files if skip_worktrees and _own_worktree(p, root)}
    if not linked:
        return kept
    SKIPPED_WORKTREES.update(linked)
    return [p for p in kept if not linked & set(p.parents)]


def _suffix_matches(rel_paths, frag):
    return [r for r in rel_paths if r == frag or r.endswith('/' + frag)]


URLISH = re.compile(r'^(www\.|[a-z0-9-]+\.(com|org|net|nl|io|gov|edu|xyz|ai|mg)(/|$))')


def _marked_siblings(paragraph, siblings):
    """Sibling repos named in `paragraph` as a whole token or path component.

    Two rules, both load-bearing:

    - **Whole token, not substring.** A substring test lets "infrastructure"
      mark a repo called `infra`.
    - **The reference may not mark itself.** EVERY backticked span is stripped
      from the prose before the search — not merely the path-shaped ones, so a
      repo name written as `SiblingRepo` does not mark either (#102; this said
      "backticked paths" until then, four lines above the `re.sub` that
      disproves it). Without the strip, `docs/DEPLOY.md` marks a sibling repo
      named `docs` and any broken `docs/X.md` silently resolves next door.
    - **Whole token treats `-` as a WORD character, not a separator**
      (#119, fixed 2026-09-05). It had been a separator, so prose naming
      `beta-alpharepo` marked a sibling `alpharepo` and a reference resolved against
      a repo the prose never mentioned — a confident wrong provenance, which
      this step's own text calls worse than a miss. X10 in the runner records
      the same bug biting from the other side: `repo` was marked by all 13
      prose mentions of `sibling-repo`.
      ⚠️ **`.` and `_` are deliberately still separators.** `.` would stop a
      sibling `alpharepo` being marked by a sentence ending "we use alpharepo." —
      the common case. `_` was included in a first version and REMOVED: review
      showed it broke ordinary markdown emphasis, so `_alpharepo_` — standard
      italics — stopped marking the sibling it names. A repo name containing an
      underscore is rarer than italics around one. The residual gap is prose writing `pipeline.alpharepo`,
      which is rare and errs toward a miss rather than a wrong answer.
      ⚠️ The new class costs recall in one shape, knowingly: a sibling `alpharepo`
      mentioned as "alpharepo-based" no longer marks. A miss is the safe direction.
    """
    prose = re.sub(r'`[^`]*`', ' ', paragraph)
    out = []
    for s in siblings:
        if re.search(r'(?<![A-Za-z0-9-])' + re.escape(s.name) + r'(?![A-Za-z0-9-])',
                     prose, re.IGNORECASE):
            out.append(s)
    return out


def _sibling_hit(frag, siblings, listing, named):
    """Rung 4 for a MARKED path. Returns (kind, text) or None.

    A marker asserts the path is not meant to resolve here, and the population
    most likely to be marked is the cross-repo one — so requiring the sibling to
    be named in prose, as the normal rung 4 does, can never fire on the
    references that need it most (#73). This arm therefore widens the search,
    but only where widening cannot invent a provenance:

    - **Every candidate sibling must be NAMED IN PROSE**, qualified path or bare
      basename alike. Exempting qualified paths was tried, on the argument that
      a path containing `/` carries its own evidence. Measured false on a real
      30-repo estate: 544 qualified relative paths occur in more than one
      neighbour, headed by `memory/gotcha-log.md` (21) and `docs/RUNBOOK.md`
      (8) — the files this framework tells every adopter to create. Marking one
      before writing it produced a permanent finding per audit. Seeded as N22.
    - A qualified path does get a wider CANDIDATE SET: its leading component may
      be stripped when it repeats the sibling's name. That strip is gated on
      naming too, redundantly now, because it was independently load-bearing
      when the sibling gate was looser and re-loosening without noticing would
      restore the self-marking failure.
      Measured by a reviewer on a real tree: of the bare basenames extractable
      and absent locally, 207 occurred in more than one sibling repo, and the
      unrestricted form told an adopter to qualify its own `principes.md`
      against a house-renovation repo that happened to sort first. A confident
      wrong answer is worse than a miss, and it is what makes a reader stop
      trusting the step.
    - **More than one sibling matching** yields no single provenance, so the
      finding says so rather than picking one. The finding text names a repo and
      a file; that sentence has to be true. It no longer tells the author to
      qualify against them — see #102: for the single-match arm the remedy is to
      remove the marker, and the AMBIGUOUS arm has no single provenance to name.
    """
    hits = []
    for s in siblings:
        if s not in named:
            # EVERY candidate must be named in prose, qualified path or bare
            # basename alike. An earlier draft exempted qualified paths on the
            # argument that a path with a `/` "carries its own evidence". That
            # argument is false, and was measured false on the estate this
            # framework lives in: 544 qualified relative paths occur in more
            # than one neighbouring repo across 30 repos, headed by
            # `memory/gotcha-log.md` (21) and `docs/RUNBOOK.md` (8) — the files
            # this framework instructs every adopter to create. Marking one, as
            # an adopter does before the file exists, produced a permanent
            # finding per audit: exactly the re-triage cost the placeholder skip
            # was added to remove, on the framework's own canonical paths.
            continue
        cands = [frag]
        head, _, tail = frag.partition('/')
        # The head-strip is gated on naming too — now implied by the loop gate
        # above, kept explicit because it was independently load-bearing when
        # the sibling gate was looser, and re-loosening the sibling gate without
        # noticing this would restore the self-marking failure.
        if tail and head.lower() == s.name.lower():
            cands.append(tail)
        for c in cands:
            for h in _suffix_matches(listing(s), c):
                # Keyed on the sibling PATH, not its name: two distinct repos
                # can share a basename, and collapsing them here rebuilds the
                # very defect the listing cache was re-keyed to remove — one
                # function lower, and deterministically, so a hash-seed sweep
                # cannot see it.
                if (s, h) not in hits:
                    hits.append((s, h))
    if not hits:
        return None
    uniq = sorted(set(hits), key=lambda x: (str(x[0]), x[1]))
    if len(uniq) > 1:
        # If two siblings share a basename, naming them both `shared` prints the
        # same string twice and reads like a duplicate rather than two repos.
        dupe = len({s.name for s, _ in uniq}) < len({s for s, _ in uniq})
        shown = ', '.join('%s -> %s' % (str(s) if dupe else s.name, h)
                          for s, h in uniq[:3])
        more = '' if len(uniq) <= 3 else ', and %d more' % (len(uniq) - 3)
        return ('AMBIGUOUS',
                'resolves in %d places (%s%s) — no single provenance, so this step '
                'prescribes no remedy: which neighbour is meant is a decision only the '
                'author can make (#107, #120)' % (len(uniq), shown, more))
    return ('RESOLVED', 'sibling %s -> %s' % (uniq[0][0].name, uniq[0][1]))


def _rel(p, base):
    """One tree-listing entry, always written with '/'. References in markdown
    use '/', and str() gives a backslash on Windows, so no nested reference
    resolved there (#395)."""
    return p.relative_to(base).as_posix()


def _read(root, src):
    """Return file text, or None if it cannot be read. Callers must report None
    loudly — a document that was never read is not a document that is clean."""
    try:
        # UTF-8 by name: the default is the locale's encoding, which on Windows
        # is a code page that cannot read a UTF-8 project file (#395).
        return (pathlib.Path(root) / src).read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError):
        return None


def check_legacy(root, sources):
    """v1.15.0's Step 4, faithfully: permissive extraction, exact-join rung 3
    with substring markers, single-depth siblings, no prose-deletion skip, and
    every rung-2 resolution reported as "written stale".

    Kept so the "before" number in the changelog is reproducible from the same
    instrument as the "after" number. A before/after that only one of them can
    re-derive is the failure this fixture exists to prevent.
    """
    root = pathlib.Path(root).resolve()
    siblings = [p for p in root.parent.glob('*')
                if p.is_dir() and (p / '.git').exists() and p.resolve() != root]
    names = {p.name.lower() for p in siblings}
    rel = [_rel(p, root) for p in _tree(root, skip_worktrees=False)]
    loose = re.compile(r'`([A-Za-z0-9_.][A-Za-z0-9_./*-]*\.[A-Za-z0-9]{1,6})`')
    reports, stale = [], []
    for src in sources:
        text = _read(root, src)
        if text is None:
            continue          # unreadable doc; the non-legacy path reports these
        for line in text.split('\n'):
            if '! test -f' in line:
                continue
            for frag in loose.findall(line):
                if '*' in frag:
                    continue
                if (root / frag).exists():
                    continue
                hits = _suffix_matches(rel, frag)
                if len(hits) > 1:
                    reports.append((src, frag, 'COLLISION'))
                elif len(hits) == 1:
                    stale.append((src, frag, 'reported written-stale'))
                elif any(n in line.lower() for n in names) and \
                        any((s / frag).exists() for s in siblings):
                    continue
                elif frag.startswith(STATE_DIRS) or STATE_SHAPE.search(frag):
                    continue
                else:
                    reports.append((src, frag, 'UNRESOLVED'))
    return reports, stale


def _in_ignored_dirs(root, landed):
    """#154 — resolutions that landed inside a GITIGNORED directory, grouped by
    the shortest ignored ancestor. Listed, never ruled: a generated build tree
    (`.next/`) answers lookups on the author's disk and not in CI, while project
    state kept out of git on purpose (`memory/`) is fine, and git cannot tell
    them apart. `check-ignore` skips tracked files, so a tracked `dist/` is not
    listed. None when `root` is not in a git work tree — decided up front, so an
    empty list cannot hide it, and a path outside the tree is left out rather
    than failing the whole batch (#154 review)."""
    import subprocess

    def git(args, data=None):
        try:
            p = subprocess.run(['git', '-C', str(root)] + args, input=data,
                               capture_output=True, encoding='utf-8', errors='replace')
        except OSError:
            return None
        return p

    top = git(['rev-parse', '--show-toplevel'])
    if top is None or top.returncode != 0 or not top.stdout.strip():
        return None
    top = pathlib.Path(top.stdout.strip()).resolve()
    rootr = pathlib.Path(root).resolve()

    where = {}   # repo-relative path -> landed entries
    for src, frag, h, rung in landed:
        try:
            rel_ = (rootr / h).resolve().relative_to(top).as_posix()
        except (ValueError, OSError):
            continue   # outside the work tree: not git's question
        where.setdefault(rel_, []).append((src, frag, rung))

    def ignored(paths):
        if not paths:
            return set()
        p = git(['-C', str(top), 'check-ignore', '--stdin', '-z'], '\0'.join(paths) + '\0')
        if p is None or p.returncode not in (0, 1):
            return set()
        return {x for x in p.stdout.split('\0') if x}

    files = ignored(sorted(where))
    dirs = ignored(sorted({'/'.join(f.split('/')[:i]) + '/' for f in files
                           for i in range(1, f.count('/') + 1)}))
    groups = {}
    for f in files:
        cands = ['/'.join(f.split('/')[:i]) + '/' for i in range(1, f.count('/') + 1)]
        topdir = next((d for d in cands if d in dirs), f)
        groups.setdefault(topdir, []).extend(where[f])
    return groups


def _is_repo_dir(p):
    """An unreadable directory is not a sibling repo. Unguarded, one `chmod 000`
    directory beside the audited repo (common in /tmp on a shared or CI host)
    crashed the whole audit with a traceback before any document was read."""
    try:
        return p.is_dir() and (p / '.git').exists()
    except OSError:
        return False


def check(root, sources, sibling_roots=None):
    root = pathlib.Path(root).resolve()
    siblings = []
    for cand in (sibling_roots or [root.parent, root.parent.parent]):
        cand = pathlib.Path(cand)
        for pat in ('*', '*/*'):
            siblings += [p for p in cand.glob(pat)
                         if _is_repo_dir(p) and p.resolve() != root]
    # Sort on the full path, not the basename: `sorted` is stable, so same-named
    # siblings would otherwise keep set-iteration (hash) order, and the unmarked
    # rung-4 loop below breaks on the FIRST hit. Re-keying the listing cache fixed
    # which listing a name maps to; it did not fix the order they are tried in.
    siblings = sorted(set(siblings), key=lambda p: (p.name, str(p)))
    # If no sibling repo is reachable, rung 4 cannot run, and an unresolved
    # reference carries that on its own verdict rather than only in the run's
    # coverage header — see UNCONFIRMED above. (This flag was assigned and never
    # read until #93, while the comment above it claimed the annotation existed.)
    rung4_runnable = bool(siblings)
    # Walked once per sibling, not once per reference, and LAZILY: a repo with
    # no rung-4 traffic pays nothing. Measured by a reviewer on real trees —
    # adopter A 19.7s -> 7.8s, adopter B >4min (killed) -> 5.8s — because the
    # pre-existing rung 4 re-walked every sibling for every reference.
    #
    # Keyed on the PATH, not on `s.name`. A name-keyed dict silently drops one
    # of any two siblings sharing a basename, and `sorted(set(...))` leaves the
    # tie in set-iteration order — which is hash order, which is randomized per
    # process. The checker's own findings then varied between two runs of the
    # same command. An oracle that is not reproducible is worse than the gap it
    # closes. No collision exists on this machine today; it is one `git init`
    # away, and it fails silently in both directions.
    _listing_cache = {}

    def listing(s):
        if s not in _listing_cache:
            _listing_cache[s] = [_rel(q, s) for q in _tree(s)]
        return _listing_cache[s]

    rel = [_rel(p, root) for p in _tree(root)]
    findings, resolved_weak, skipped, placeheld = [], [], [], []
    landed = []   # (src, frag, path it resolved to, rung) — for #154's report
    # Marked references the rung-4 stale test could not run against (R1). Counted,
    # not reported as defects: nothing here is known to be wrong, only unchecked.
    undecided_markers = []
    unchecked = []   # link URLs declined with a stated reason (#55)
    dropped_shapes = []   # backticked path shapes outside the population (#122)

    missing = []
    for src in sources:
        text = _read(root, src)
        if text is None:
            missing.append(src)   # e.g. an optional Layer-4 gotcha log
            continue
        lines = text.split('\n')
        for i, raw_line in enumerate(lines):
            # #55: the label of a markdown link is masked out before ANY
            # extraction on this line — offsets are preserved, so the
            # span-scoped placeholder arithmetic further down is unaffected —
            # and the link's URL becomes a candidate in its place. It is done
            # here rather than lower so the strikethrough and deleted-span
            # collectors below see the same masked line.
            line = _mask_link_labels(raw_line)
            for _sh, _lbl in _unextracted_shapes(raw_line):
                if (src, _sh, _lbl) not in dropped_shapes:   # a token repeats per line
                    dropped_shapes.append((src, _sh, _lbl))
            cands = _candidates(raw_line)
            # A link URL this checker declines to resolve is REPORTED rather
            # than dropped — every URL `LINK_RE` matches, plus a count of the
            # link-shaped constructs it could not parse at all. Before #55 the label gave these accidental coverage;
            # masking the label without saying so would trade a phantom finding
            # for a silent skip, and a silent skip is the failure class this
            # file exists to prevent. Measured: five broken-link shapes where
            # the label was the only coverage went from 5 findings to 1 when
            # they were dropped quietly. `.pdf` is the sharp one — an extension
            # outside the whitelist on a file that does NOT exist appears in
            # neither the findings nor the "extensions in tree" trailer, which
            # only names extensions the tree actually holds.
            for _st, _en, _u, _why in _link_urls(raw_line):
                if _why is not None:
                    unchecked.append((src, _u, 'LINK URL NOT CHECKED (%s)' % _why))
            _n = _unparsed_links(raw_line)
            if _n:
                unchecked.append((src, '(line %d)' % (i + 1),
                                  'LINK-SHAPED CONSTRUCT NOT PARSED x%d — nested brackets, a '
                                  '`]` in the label, parens in the URL, an angle-bracket URL '
                                  'or a reference-style link. Both label and URL are dropped, '
                                  'so the reference is invisible to every rung' % _n))

            # Span-scoped skips: collect only the paths the markers cover. These
            # run over _candidates() rather than PATH_RE so a struck or deleted
            # markdown LINK is suppressed like a struck backticked path — see
            # the _candidates docstring for the regression that forced it.
            covered = set()
            for m in STRIKE_RE.finditer(raw_line):
                covered |= {c[2] for c in _candidates(m.group(1))}
            for m in DELETED_RE.finditer(raw_line):
                covered |= {c[2] for c in _candidates(m.group(1))}
            # A span QUOTING the whole test (`[ ! -f x ]` as an example) is a
            # mention, not an assertion, so it is masked; a span holding only the
            # path, as in `! test -f \`x\``, is not. Unmasked, a quoted example
            # silently excused a real broken `x` on the same line (#155 review).
            neg_line = SPAN_RE.sub(
                lambda m: ' ' * len(m.group(0)) if NEG_OP_RE.search(m.group(0)) else m.group(0),
                line)
            for m in NEGATED_RE.finditer(neg_line):
                covered.add(m.group(1))

            # #45 — paths that were never meant to resolve. Two markers: an
            # explicit `<!-- placeholder -->`, and an angle-bracket segment,
            # which is self-announcing and costs the author nothing.
            #
            # The marker is SPAN-scoped, not line-scoped: it covers the nearest
            # eligible path before it, the way STRIKE_RE and DELETED_RE are
            # scoped. Line-scoping was the first draft and it relabelled a
            # co-located genuine break as intentional — the defect this step
            # already measured once for strikethrough.
            placeheld_frags = set()
            eligible = [c for c in cands
                        if '*' not in c[2] and not URLISH.match(c[2])
                        and not _is_identifier_not_path(c[2])
                        and not _is_compound_ext_noun(c[2])]
            for pm in PLACEHOLDER_RE.finditer(_mask_spans(line)):
                before = [c for c in eligible if c[1] <= pm.start()]
                if before:
                    placeheld_frags.add(before[-1][2])
                else:
                    findings.append((src, '(line %d)' % (i + 1),
                                     'PLACEHOLDER MARKER COVERS NO PATH — it is span-scoped and '
                                     'takes the nearest backticked path before it. Either none is '
                                     'there, or the token is not extractable: a directory, a glob, '
                                     'a URL, an extension outside the whitelist (a whitelist gap, '
                                     'not a marker problem), or a dotted code identifier wearing a '
                                     'whitelisted extension (#70) — not a path, so there is nothing '
                                     'here to suppress and the marker can simply go. NB: no literal '
                                     'identifier is named in this string on purpose; embedding one '
                                     'made it collide with a fixture needle and silently disarm '
                                     'that case. The example lives in the template prose instead)'))

            para = ' '.join(lines[max(0, i - 1):i + 2])
            # Computed at most once per line and only when something actually
            # needs it. Hoisting it unconditionally cost one `re.sub` plus a
            # regex search PER SIBLING for every line including those with no
            # backticks: measured 5.69s against 0.11s on 60k lines with 38
            # siblings and zero references, in the change whose headline is a
            # speed-up. `None` is the not-yet-computed sentinel; `[]` is a real
            # empty answer.
            named_cache = [None]

            def named_siblings():
                if named_cache[0] is None:
                    named_cache[0] = _marked_siblings(para, siblings)
                return named_cache[0]

            for frag in [c[2] for c in cands]:
                if '*' in frag or URLISH.match(frag):
                    continue  # a hostname is not a path
                if _is_identifier_not_path(frag):
                    continue  # `process.env` is not a file (#70)
                if _is_compound_ext_noun(frag):
                    continue  # `.d.ts` is an extension named as a term (#165)
                if frag in covered:
                    skipped.append((src, frag, 'asserted-absent'))
                    continue

                is_placeheld = frag in placeheld_frags or ANGLE_SEG_RE.search(frag)
                if is_placeheld:
                    # A marker on a path that DOES resolve is the failure this
                    # skip newly permits: mislabelling is how a real break gets
                    # hidden. Report it instead of skipping it.
                    #
                    # RUNG 1 ONLY, and the suffix arm is deliberately not here
                    # (#56). A marker whose path resolves *as written* is
                    # unambiguously mislabelled. A marker whose path merely
                    # shares a SUFFIX with some file elsewhere is not evidence of
                    # mislabelling at all — it is the bare-basename ambiguity
                    # #54 is about, and the suffix rung was built to RESOLVE
                    # references, not to ADJUDICATE INTENT. With the suffix arm
                    # in, any repo that ships a template *and* instances of it
                    # left the author no correct move: marked reported STALE,
                    # unmarked reported COLLISION, and both are findings on a
                    # reference that is doing exactly what it should. Measured on
                    # an adopter that ships `templates/CLAUDE.md` beside
                    # `papers/*/CLAUDE.md`; three references were left knowingly
                    # unfixed there because neither move was correct.
                    # Which of the two forms excused it decides the WORD, and
                    # round 6 found the marker wording being printed for a path
                    # that carries no marker: `<slug>.md` with a literal
                    # `docs/<slug>.md` on disk was reported as a STALE
                    # PLACEHOLDER MARKER, prescribing the removal of something
                    # not in the document. Both adjudicating arms use this.
                    stale = ('STALE PLACEHOLDER MARKER' if frag in placeheld_frags
                             else 'PLACEHOLDER SHAPE THAT RESOLVES')
                    if (root / frag).exists():
                        findings.append((src, frag,
                                         f'{stale} (resolves at rung 1, as written)'))
                        continue
                    # rung 1b and rung 2 — LOCAL, and they run here for
                    # DECIDABILITY, which this arm had conflated with
                    # ADJUDICATION. Two different questions:
                    #
                    #   is the reference decidable?  -> any rung that RAN and
                    #                                   resolved it answers yes
                    #   is the marker mislabelled?   -> rung 1 only (#56)
                    #
                    # Until round 5 this arm ran 1, 3, 4 and skipped 1b and 2.
                    # That was harmless while the fall-through was `placeheld`
                    # (exit 0). v1.29.0 made the fall-through `undecided_markers`
                    # (exit 2), which turned the gap into #93's own defect a
                    # third time: MARKING a reference the local tree answers made
                    # the run undecided, so the same reference went exit 2 with no
                    # neighbour on disk and exit 0 with one, while UNMARKED it was
                    # `fragment -> src/helpers.py` at exit 0 in both. Measured on
                    # v1.28.0: exit 0 in both, so this is a v1.29.0 regression.
                    #
                    # 1b ADJUDICATES, like rung 1: markdown link semantics ARE
                    # doc-relative (see the rung list in the step), so a marked
                    # path that resolves next to its own document resolves AS
                    # WRITTEN — the marker is wrong in exactly the sense rung 1
                    # means. 2 does NOT adjudicate: sharing a suffix with a file
                    # elsewhere is not evidence of intent, which is #56, and that
                    # rule is unchanged. It only decides.
                    # Distinct names from the unmarked arm's `docrel`/`hits`
                    # ON PURPOSE: `ablate` refuses a mutation site that occurs
                    # more than once, so a shared name would make both arms
                    # unablatable and the guard would read as a passing suite.
                    mdocrel = (root / src).parent / frag
                    if mdocrel.exists() and mdocrel.is_file():
                        try:
                            shown = mdocrel.resolve().relative_to(root.resolve())
                        except ValueError:
                            shown = mdocrel
                        findings.append((src, frag,
                                         f'{stale} (resolves at rung 1b, '
                                         f'doc-relative: {shown.as_posix()})'))
                        continue
                    # Collisions are excused here rather than reported, and that is
                    # #56 restated: a repo shipping a template AND instances of it
                    # gave the author no correct move when marked reported STALE and
                    # unmarked reported COLLISION. Any hit at all decides it.
                    mhits = _suffix_matches(rel, frag)
                    if mhits:
                        placeheld.append((src, frag,
                                          ('declared-placeholder' if frag in placeheld_frags
                                           else 'angle-bracket segment')
                                          + f' — decided at rung 2 ({len(mhits)} local match'
                                          + ('es' if len(mhits) > 1 else '') + ')'))
                        continue
                    # rung 3 (runtime state) BEFORE rung 4, for the same reason the
                    # unmarked path does it in that order two hundred lines below: a
                    # file this repo's own runtime writes is explained here, and
                    # letting a sibling claim it first produces a provenance that is
                    # simply false. The first draft of this arm ran rung 4 straight
                    # after the local test, so MARKING a runtime-state path flipped
                    # its provenance to a sibling repo — and the remedy the finding
                    # prescribes would have written that falsehood into the document.
                    if ((frag.startswith(STATE_DIRS) or STATE_SHAPE.search(frag))
                            and not _is_source_file(frag)):  # #108
                        # #177 point 3 — NAME the rung that excused it. A marker is
                        # only checkable if the reader can see what it was weighed
                        # against; rung 2 already said so and rungs 3 and 4 did not,
                        # so a wrong marker here was excused with no reason printed.
                        placeheld.append((src, frag,
                                          ('declared-placeholder'
                                           if frag in placeheld_frags else 'angle-bracket segment')
                                          + ' — decided at rung 3 (runtime state)'))
                        continue
                    # Both arms above are LOCAL. A marker on a path that lives in a
                    # SIBLING repo resolved nowhere, was excused, and left the checked
                    # set permanently — so a later move or deletion there is reported
                    # by nothing. That is the population most likely to be marked in
                    # the first place (#73). Naming the rung matters: the author's
                    # remedy is to REMOVE THE MARKER: this arm's precondition is that
                    # the paragraph already names the repo, so the path resolves and the
                    # marker is the false part (#102). "Qualify it instead" was the old
                    # wording and an adopter read it as "write Repo/path/file", which on
                    # its own resolves nothing. And a marker is NOT "never checked
                    # again" — #73 added this very test; the template records that
                    # correction and this comment outlived it by two releases.
                    sib = _sibling_hit(frag, siblings, listing, named_siblings())
                    if sib and sib[0] == 'RESOLVED':
                        findings.append((src, frag,
                                         'STALE PLACEHOLDER MARKER (resolves at rung 4: '
                                         f'{sib[1]}) — remove the marker; the path resolves '
                                         f'and the marker is what is false (#102)'))
                    elif sib:
                        # #107 — an AMBIGUOUS rung-4 match on a MARKED path used to
                        # be reported as a stale marker, and the finding's own text
                        # said no single provenance exists. So all three states were
                        # findings and the author had no legal move: marked reports,
                        # unmarked reports a collision, and "qualify it" is
                        # impossible against six candidates. It was re-triaged and
                        # re-dismissed on every audit — the recurring cost the
                        # placeholder skip exists to remove.
                        #
                        # Rung 2 already makes the opposite choice deliberately
                        # (#56: a suffix match "is not evidence of intent", so it
                        # decides without adjudicating). The argument is stronger
                        # here: if six siblings match, that is not evidence the
                        # author meant any one of them, and the marker is then an
                        # accurate statement of intent rather than a stale label.
                        # Rung 4 therefore DECIDES but does not ADJUDICATE for a
                        # marked path that matches more than one sibling.
                        #
                        # ⚠️ Scoped to the MARKED arm. The unmarked ambiguity report
                        # (#120) stays, because there it is actionable: no marker is
                        # asserting the path is not meant to resolve.
                        placeheld.append((src, frag,
                                          ('declared-placeholder'
                                           if frag in placeheld_frags
                                           else 'angle-bracket segment')
                                          + ' — decided at rung 4 (matches several siblings)'))
                    elif rung4_runnable:
                        placeheld.append((src, frag,
                                          ('declared-placeholder'
                                           if frag in placeheld_frags else 'angle-bracket segment')
                                          + ' — rung 4 ran and found no sibling holding it'))
                    elif ANGLE_SEG_RE.search(frag):
                        # An angle-bracket segment is decided by a regex over the
                        # fragment, consulting nothing on disk — rung 4 declines it
                        # with every neighbour reachable (measured) — so its verdict
                        # cannot depend on whether one is. This arm is tested FIRST,
                        # and adding a redundant `<!-- placeholder -->` marker to such
                        # a path must not change that: round 3 tested the marker first
                        # and a both-forms reference went exit 0 -> exit 2 on where it
                        # ran, which is the defect this whole change is about.
                        # #98: labelled by the reason that ACTUALLY excused it.
                        # This arm exists because of the angle bracket, so a path
                        # carrying a redundant marker too was printing
                        # `declared-placeholder` — pointing its reader at the
                        # rung-4 coverage sentence, which is false for a row
                        # decided by shape and not by any rung.
                        placeheld.append((src, frag,
                                          'angle-bracket segment'
                                          ' — decided by its shape, consulting nothing on disk'))
                    else:
                        # A `<!-- placeholder -->` marker is rung-4 traffic, and
                        # without a neighbour this arm cannot tell a legitimate
                        # placeholder (N17) from a stale marker whose path lives next
                        # door (T19). Excusing it silently exits 0 on a repo that a
                        # reachable neighbour would have reported.
                        #
                        # An ANGLE-BRACKET segment is NOT in this class, and putting
                        # it here reproduced #93 one bucket over: `<name>` is decided
                        # by a regex over the fragment, consulting nothing on disk, and
                        # rung 4 declines it with every neighbour reachable (measured).
                        # A repo whose only references are angle-bracket placeholders
                        # — this one — went from exit 0 to exit 2 in a fresh clone.
                        undecided_markers.append(
                            (src, frag, 'declared-placeholder — NOT rung-4 tested '
                                        '(no neighbouring repo reachable)'))
                    continue

                # rung 1 — as written
                if (root / frag).exists():
                    landed.append((src, frag, frag, '1'))
                    continue

                # rung 1b — DOC-RELATIVE, which is not a courtesy rung: markdown
                # link semantics ARE doc-relative, so a bare `backlog.md` in
                # `papers/one/CLAUDE.md` means the file next to it, and that is
                # how the rendered link resolves. Without this rung such a
                # reference either misses rung 1 outright or gets downgraded to a
                # COLLISION against a same-named file elsewhere in the tree — and
                # a collision is reported as a defect requiring a decision when
                # there is nothing to decide. Measured on one adopter: 42 of 102
                # findings, 41%, were correct doc-relative references (#54).
                # It must sit ABOVE rung 2, or the collision fires first.
                # Enumerated rather than silent: it is not a defect, but a reader
                # comparing two repos should be able to see how much of the tree
                # resolves this way.
                docrel = (root / src).parent / frag
                if docrel.exists() and docrel.is_file():
                    try:
                        shown = docrel.resolve().relative_to(root.resolve())
                    except ValueError:
                        shown = docrel
                    resolved_weak.append((src, frag, f'doc-relative -> {shown.as_posix()}'))
                    landed.append((src, frag, shown.as_posix(), '1b'))
                    continue

                # rung 2 — suffix in the working tree; collisions are findings
                hits = _suffix_matches(rel, frag)
                if len(hits) > 1:
                    findings.append((src, frag, f'COLLISION ({len(hits)} local matches)'))
                    landed.extend((src, frag, h, '2, collision') for h in hits)
                    continue
                if len(hits) == 1:
                    resolved_weak.append((src, frag, f'fragment -> {hits[0]}'))
                    landed.append((src, frag, hits[0], '2'))
                    continue

                # rung 3 (runtime state) BEFORE rung 4 (sibling) — a file this
                # repo's own runtime writes is explained here; letting a sibling
                # claim it first produces a provenance that is simply false.
                if ((frag.startswith(STATE_DIRS) or STATE_SHAPE.search(frag))
                            and not _is_source_file(frag)):  # #108
                    resolved_weak.append((src, frag, 'runtime state'))
                    continue

                # rung 4 — marked cross-repo, suffix-matched inside the sibling,
                # carrying rung 2's collision rule with it.
                # #120 — every named sibling is examined, and the loop no
                # longer BREAKS on the first hit. It did until 2026-09-05, so
                # two siblings holding the same file produced a confident single
                # provenance chosen by sort order, while the MARKED arm reported
                # the ambiguity on identical input. The asymmetry ran backwards:
                # marking a reference made the tool careful, leaving it alone got
                # a guess. Line 99 of templates/audit-context.md already required
                # this of both arms.
                claim = None
                per_sibling = []
                for s in named_siblings():
                    cands = [frag]
                    head, _, tail = frag.partition('/')
                    if tail and head.lower() == s.name.lower():
                        cands.append(tail)
                    # Dedup: with `cands = ['foo/bar.py', 'bar.py']` against a
                    # sibling `foo` nesting `foo/`, both candidates suffix-match
                    # the SAME file and the undeduped list reported
                    # "COLLISION (2 matches)" for one file. A count inside a
                    # finding message is a measurement; it has to be true.
                    hits = []
                    for c in cands:
                        for h in _suffix_matches(listing(s), c):
                            if h not in hits:
                                hits.append(h)
                    if len(hits) > 1:
                        # ⚠️ Declared limit: this breaks, so later siblings are not
                        # examined and any per_sibling already collected is dropped.
                        # Two repos holding the path where one ALSO has an internal
                        # collision reports only that one. Left as is — both outcomes
                        # say "no single provenance", which is the actionable part,
                        # and enumerating the rest would not change what the author
                        # does. Recorded so it is not rediscovered as a bug.
                        claim = (f'COLLISION ({len(hits)} matches in {s.name})', True)
                        break
                    if hits:
                        per_sibling.append((s.name, hits[0]))
                if claim is None and per_sibling:
                    if len(per_sibling) > 1:
                        where = ', '.join(f'{n} -> {h}' for n, h in per_sibling)
                        claim = (f'AMBIGUOUS ({len(per_sibling)} siblings match: '
                                 f'{where}) — no single provenance', True)
                    else:
                        n, h = per_sibling[0]
                        claim = (f'sibling {n} -> {h}', False)
                if claim:
                    (findings if claim[1] else resolved_weak).append((src, frag, claim[0]))
                    continue

                # "A rung you cannot run is not a pass." Do not guess which
                # references rung 4 might have rescued — a bare filename is rung-4
                # traffic too (see fixture T9), and an unmarked path never was. Report
                # every unresolved reference, and when rung 4 could not run say so on
                # each one, so no finding is presented as a confirmed break on the
                # strength of a check that never executed.
                # #118 — a bare `UNRESOLVED` is the row an adopter meets in
                # QUANTITY on a qualified cross-repo path, and it is the only
                # adjudicating outcome in this step that names no rung and no
                # remedy. #102's reporter saw four of them, could not tell which
                # of several quite different situations they were in, inferred a
                # matching bug, and filed against the matcher. The matcher was
                # fine. Say which situation it is when the shape is diagnosable:
                #
                #   (a) the head looks like a repo name, a sibling of that name
                #       IS reachable, but the prose never named it in bare text
                #       — the gate declined it, and the fix is one sentence.
                # ⚠️ The remedy has a BLAST RADIUS and the first version of this
                # string did not say so (#133). Rung 4 builds its candidate set
                # from bare repo names in a window around a reference, and the
                # window does not belong to the row being fixed: naming a repo
                # to clear THIS row can hand a new candidate to an unqualified
                # reference in that window. Measured on a synthetic four-repo
                # estate — an unqualified `CHANGELOG.md` that RESOLVED to one
                # sibling became `AMBIGUOUS (2 siblings)` when the remedy was
                # applied on the adjacent line. Total findings unchanged, the
                # identity of the finding changed: the tool's own instruction
                # fixed one row and broke another. Hence "that carries no
                # UNQUALIFIED reference" — the cheapest scope that survives.
                # Seeded as T39/T40/N39/T42/T43.
                # ⚠️ ONLY (a). A second branch was written for "the head looks
                # like a repo name and no such sibling is reachable" and was
                # REMOVED, because that state is indistinguishable from a plain
                # local break: `docs/gone.md` in a repo with no `docs/` directory
                # matches it exactly, and the draft handed that a cross-repo
                # remedy the author could not use. Seeded as N35, which caught it.
                # A remedy invented for a situation not actually diagnosed is
                # worse than silence, and this step already carries a scar from a
                # printed remedy that did not work when followed (#102).
                why = 'UNRESOLVED'
                if rung4_runnable:
                    head, sep, _ = frag.partition('/')
                    if sep and not (root / head).is_dir():
                        sib = next((x for x in siblings
                                    if x.name.lower() == head.lower()), None)
                        if sib is not None:
                            # ⚠️ TWO failures reach this point and they need
                            # different reasons (#140). The branch was gated on
                            # "a sibling of that name is on disk", which is not
                            # the same question as "did the bare-prose gate
                            # decline?" — so a reference to a file that no
                            # longer EXISTS in a sibling the prose already names
                            # was told, confidently, that the prose never names
                            # it. Reported by an adopter with a control (the same
                            # sentence shape with a present target resolves), and
                            # reproduced here. Two failures printing one reason
                            # is bad; printing the reason that is wrong for the
                            # commoner of the two — a dead reference — sends the
                            # reader to edit prose forever on a deleted file.
                            if sib in named_siblings():
                                # ⚠️ "no rung-4 hit" is NOT "the file is absent".
                                # `_tree` filters PRUNE (which holds `target` and
                                # `dist`) and rglob does not follow directory
                                # symlinks, so a file that EXISTS in the sibling
                                # can be unindexed. Asserting it is gone was a
                                # confident wrong answer about the filesystem —
                                # the thing `_sibling_hit` says is worse than a
                                # miss. Ask the filesystem before claiming it.
                                tail = frag.partition('/')[2]
                                if tail and (sib / tail).exists():
                                    why = ('UNRESOLVED (sibling `%s` is named in '
                                           'the prose and `%s` EXISTS in it, but '
                                           'this scan did not index it — it is '
                                           'inside a pruned directory (%s) or '
                                           'behind a symlink; the reference is '
                                           'probably fine and this rung cannot '
                                           'confirm it)'
                                           % (head, frag, ', '.join(sorted(PRUNE))))
                                else:
                                    why = ('UNRESOLVED (sibling `%s` is named in '
                                           'the prose and resolved, but `%s` is '
                                           'not in it — the target is gone or '
                                           'moved WITHIN that repo, IF the '
                                           'reference belongs to that repo at '
                                           'all; naming the repo again will not '
                                           'help)' % (head, frag))
                            else:
                                # THREE DRAFTS, and the first two shipped wrong
                                # in opposite directions (#133). Rung 4's window
                                # is `lines[i-1:i+2]` — see `para` — so the name
                                # must be WITHIN one line of the reference it
                                # rescues, and must NOT be within one line of any
                                # OTHER unqualified reference, which it would
                                # hand a new candidate. Draft 1 said "a line that
                                # carries no UNQUALIFIED reference": satisfiable
                                # exactly while still breaking the neighbour.
                                # Draft 2 said "at least two lines from any
                                # unqualified reference": that puts the name
                                # outside its OWN reference's window, so the
                                # remedy stopped working at all — measured, the
                                # row stayed UNRESOLVED. Both drafts were checked
                                # only against the estate that produced them.
                                # Seeded T42 (draft 1's failure) and T43 (draft
                                # 2's), so neither can come back silently.
                                why = ('UNRESOLVED (sibling `%s` is on disk but '
                                       'the prose never names it in bare text — '
                                       'name it outside backticks, on or beside '
                                       'THIS reference, and at least two lines '
                                       'from any OTHER unqualified reference)'
                                       % head)
                findings.append((src, frag,
                                 why if rung4_runnable else UNCONFIRMED))

    tree_ext = {p.suffix.lstrip('.').lower() for p in _tree(root) if p.suffix}
    known = set(EXT.split('|'))
    unknown = sorted(e for e in tree_ext - known if e and len(e) <= 12)
    # #199 — what the whitelist COST, not only what it missed. The trailer named
    # extensions, which cannot tell "you have some .png assets" from "half your
    # references were never checked". Counted: backticked spans in the audited
    # documents ending in an unextracted extension that is either present in the
    # tree or on a span with a `/` — path-shaped, so `obj.attr` is not counted.
    cost = {}
    for src in sources:
        text = _read(root, src)
        for m in SPAN_RE.finditer(text or ''):
            frag = m.group(0).strip('`')
            if '.' not in frag or re.search(r'\s', frag) or '://' in frag:
                continue
            ext = frag.rsplit('.', 1)[-1].lower()
            if (ext in known or not ext.isalnum() or ext.isdigit()
                    or len(ext) > 12):
                continue
            if '/' in frag or ext in tree_ext:
                cost[ext] = cost.get(ext, 0) + 1
    ignored_hits = _in_ignored_dirs(root, landed)
    return (findings, resolved_weak, skipped, placeheld, unknown, missing,
            len(siblings), unchecked, undecided_markers, dropped_shapes, cost,
            ignored_hits)


def _usage(msg):
    # 64 is EX_USAGE. It matters here because #93 gave exit 1 a meaning — "a rung
    # ruled on something" — and a mistyped flag is not that. Returned rather than
    # printed-and-exited so `sys.exit` keeps one exit path.
    print(msg, file=sys.stderr)
    return 64


def main():
    # A console that cannot encode a character (a Windows code page, ASCII under
    # LC_ALL=C) must not stop the report half-way (#395).
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors='backslashreplace')
        except (AttributeError, ValueError):
            pass
    argv = sys.argv[1:]
    legacy = '--legacy' in argv
    if legacy:
        argv.remove('--legacy')
    # #306 — the sections that are neither defects nor undecided print a count
    # only; this lists their rows. FINDINGS, UNCONFIRMED and RESOLVED BELOW
    # RUNG 1 (the skill requires those visible, for wrong-twin spotting) list
    # in full either way.
    verbose = '--verbose' in argv
    while '--verbose' in argv:
        argv.remove('--verbose')
    # `check()` has always accepted explicit sibling roots; nothing could pass
    # them. Without that, the search is root.parent and root.parent.parent, so a
    # fixture built under the system temp dir adopts every git repo sitting in
    # /tmp — including one left behind by an interrupted run of this very
    # harness. Measured: a leftover fixture supplied a second repo named `docs`
    # and a newly-added negative passed for that reason alone.
    sibling_roots = None
    while '--sibling-root' in argv:
        i = argv.index('--sibling-root')
        if i + 1 >= len(argv):
            # A traceback is not a usage error. This harness pins the search
            # with this flag, so a typo that drops its value must say so rather
            # than crash into an IndexError a caller has to decode.
            sys.exit(_usage('--sibling-root needs a directory'))
        sibling_roots = (sibling_roots or []) + [argv[i + 1]]
        del argv[i:i + 2]
    # #199 — widen the whitelist without forking. An adopter patched EXT from a
    # wrapper and hit two exit-status defects in the seam, both gone with it.
    extra = []
    while '--ext' in argv:
        i = argv.index('--ext')
        if i + 1 >= len(argv):
            sys.exit(_usage('--ext needs a comma-separated list, e.g. --ext tf,mdc'))
        for e in argv[i + 1].split(','):
            e = e.strip().lstrip('.').lower()
            if not re.fullmatch(r'[a-z0-9]{1,12}', e):
                sys.exit(_usage('--ext: not an extension: %r' % e))
            extra.append(e)
        del argv[i:i + 2]
    # Only NEW names: an already-listed one appended as `EXT + '|'` left an
    # empty alternative, and every `name.` token became a phantom finding.
    new = [e for e in dict.fromkeys(extra) if e not in EXT.split('|')]
    if new:
        _set_ext(EXT + '|' + '|'.join(new))
    # Prove it took: a widened list the regexes never saw reads exactly like
    # a working run, which is the failure this flag exists to remove. And
    # prove the blast radius: a bare trailing dot must still match nothing.
    for e in extra:
        if not PATH_RE.fullmatch('`a/b.%s`' % e) or PATH_RE.fullmatch('`a/b.`'):
            sys.exit(_usage('--ext %s did not reach the extractor cleanly' % e))
    # #96: an UNRECOGNISED `--` argument used to be consumed as <repo-root>, the
    # real root became a source document, and the run returned `DEFECTS (exit 1)`
    # — exit 1 being the status #93 gave the meaning "a rung ruled on something".
    # Measured: `--sibling-roots /tmp . CLAUDE.md` (note the s) returned rc=1.
    # This is what the module docstring's "a mistyped flag cannot be read as
    # either verdict" claims, and it was false until this arm existed.
    for a in argv:
        if a.startswith('--'):
            sys.exit(_usage('unrecognised option: %s' % a))
    if len(argv) < 2:
        sys.exit(_usage(
            'usage: refcheck.py [--legacy] [--verbose] [--sibling-root DIR] [--ext a,b] <repo-root> <doc> [<doc> ...]\n'
            '  e.g. refcheck.py . CLAUDE.md memory/MEMORY.md'))
    root, sources = argv[0], argv[1:]

    if legacy:
        reports, stale = check_legacy(root, sources)
        print("== v1.15.0 BEHAVIOUR ==")
        for s, p, v in reports:
            print(f"  {s:24s} {p:44s} {v}")
        print(f"  reports: {len(reports)}")
        print(f"  additionally reported 'written stale': {len(stale)}")
        print(f"  TOTAL ITEMS PUT TO A HUMAN: {len(reports) + len(stale)}")
        return 0

    # Liveness self-test: one extra document holding fabricated paths rides along
    # in the SAME check() call (one tree walk), is asserted reported, then removed
    # from every section. Replaces Step 4's manual "seed a break and re-run": a
    # run that finds nothing cannot otherwise tell a working check from a dead one.
    #
    # Rung 4, only when a real neighbour is reachable (so coverage reporting is
    # unchanged): a throwaway sibling repo with a random name and one file is added
    # as an extra sibling root. The seed names it and cites one PRESENT and one
    # ABSENT path in it. Only a rung 4 that searched it resolves the first, and
    # only one that searched and missed gives the second its "named in the prose
    # and resolved" reason. A random name cannot collide with prose or with a
    # real repo, and costs no walk of a real neighbour (round-2 review).
    st_dir, st_src = None, None
    st_needle = 'refcheck-selftest-%s/never_here.py' % os.urandom(4).hex()
    rt = pathlib.Path(root).resolve()
    eff_roots = list(sibling_roots or [rt.parent, rt.parent.parent])
    has_real = any(_is_repo_dir(sp) and sp.resolve() != rt
                   for cand in eff_roots for pat in ('*', '*/*')
                   for sp in pathlib.Path(cand).glob(pat))
    st_sib = 'rcselftest%s' % os.urandom(4).hex() if has_real else None
    st_sib_skip = None
    try:
        # The seed must live OUTSIDE the audited tree: a TMPDIR inside the repo
        # (a common CI pattern) put the throwaway sibling in the walk, where it
        # resolved locally and failed a healthy checker (round-3 review).
        for base in (None, '/tmp', '/var/tmp', str(rt.parent)):
            try:
                st_dir = tempfile.mkdtemp(prefix='refcheck-selftest-', dir=base)
            except OSError:
                continue
            if rt not in pathlib.Path(st_dir).resolve().parents:
                break
            shutil.rmtree(st_dir, ignore_errors=True)
            st_dir = None
        if st_dir is None:
            st_dir = tempfile.mkdtemp(prefix='refcheck-selftest-')
            if st_sib:
                st_sib, st_sib_skip = None, 'no temp dir outside the audited repo'
        st_src = os.path.join(st_dir, 'SELFTEST.md')
        with open(st_src, 'w', encoding='utf-8') as fh:
            fh.write('Seeded by refcheck itself: `%s`\n' % st_needle)
            if st_sib:
                fh.write('\n\nAlso in %s: `%s/pkg/present.py`\n' % (st_sib, st_sib))
                fh.write('\n\nAlso in %s: `%s/pkg/absent.py`\n' % (st_sib, st_sib))
        if st_sib:
            sib = os.path.join(st_dir, 'siblings', st_sib)
            os.makedirs(os.path.join(sib, '.git'))
            # Nested on purpose: a listing built with the OS separator holds
            # `pkg\present.py` on Windows, and only a nested seed fails then (#395).
            os.makedirs(os.path.join(sib, 'pkg'))
            with open(os.path.join(sib, 'pkg', 'present.py'), 'w', encoding='utf-8') as fh:
                fh.write('# refcheck liveness seed\n')
            eff_roots.append(os.path.join(st_dir, 'siblings'))
    except OSError as e:
        print('== LIVENESS NOT RUN: could not write the seed (%s) ==' % e)
        st_src = st_sib = None
    try:
        (findings, weak, skipped, placeheld, unknown, missing, n_siblings, unchecked,
         undecided_markers, dropped_shapes, cost, ignored_hits) = check(
             root, sources + ([st_src] if st_src else []),
             eff_roots if st_sib else sibling_roots)
    finally:
        if st_dir:
            shutil.rmtree(st_dir, ignore_errors=True)
    if st_sib:
        n_siblings -= 1
    st_caught = bool(st_src) and any(r[0] == st_src and st_needle in r[1] for r in findings)
    st_caught4 = (not st_sib) or (
        any(r[0] == st_src and r[1] == '%s/pkg/present.py' % st_sib and 'sibling %s ->' % st_sib in r[2]
            for r in weak)
        and any(r[0] == st_src and r[1] == '%s/pkg/absent.py' % st_sib
                and 'named in the prose and resolved' in r[2] for r in findings))
    findings, weak, skipped, placeheld, unchecked, undecided_markers, dropped_shapes = (
        [r for r in lst if r[0] != st_src] for lst in
        (findings, weak, skipped, placeheld, unchecked, undecided_markers, dropped_shapes))
    missing = [m for m in missing if m != st_src]
    if ignored_hits:
        ignored_hits = {d: [h for h in v if h[0] != st_src] for d, v in ignored_hits.items()}
        ignored_hits = {d: v for d, v in ignored_hits.items() if v}

    # State rung 4's coverage as a fact rather than inferring a verdict per
    # reference. We cannot tell which unresolved paths a sibling would have
    # rescued without knowing the repo names, so disclose the scope instead:
    # a reader seeing "0 sibling repositories" knows no finding here is confirmed.
    print(f"== RUNG 4 COVERAGE: scanned {n_siblings} sibling repositor"
          f"{'y' if n_siblings == 1 else 'ies'} ==")
    if n_siblings == 0:
        print("   No sibling repo was reachable, so rung 4 did not run. A reference\n"
              "   that lives in another repo cannot be distinguished from a broken one\n"
              "   here, so every finding marked UNCONFIRMED below is undecided rather\n"
              "   than broken, and so is every `<!-- placeholder -->` reference the\n"
              "   rung-4 stale test could not be run against. An angle-bracket segment\n"
              "   is decided by its shape and is excused here as anywhere. Findings a LOCAL rung ruled on — a\n"
              "   collision, a marker on a path that resolves as written — stand\n"
              "   regardless, and this line does not excuse them.")
    print()

    if missing:
        # A document that was never read cannot be audited. Say so loudly:
        # silence here would read as "these docs are clean".
        print("== DOCUMENTS NOT READ (not audited) ==")
        for m in missing:
            print(f"  {m}")
        print(f"  total: {len(missing)}\n")

    if cost:
        # Before the findings, not after: a count here says the verdict below
        # was reached over fewer references than the documents hold (#199).
        print("== REFERENCES NOT EXTRACTED (extension outside the whitelist) ==")
        for e in sorted(cost, key=lambda k: (-cost[k], k)):
            print(f"  .{e:12s} {cost[e]}")
        print(f"  total: {sum(cost.values())} — none of these was checked. "
              f"Widen with --ext {','.join(sorted(cost))}\n"
              "  A documents repo can otherwise lose most of its references.\n")

    def rows(lst):
        # Summary mode (#306): the count line still prints, so an empty section
        # and a hidden one never look alike.
        if verbose:
            for s_, p_, v_ in lst:
                print(f"  {s_:24s} {p_:44s} {v_}")
        print(f"  total: {len(lst)}" + ("" if verbose or not lst else "  (rows listed with --verbose)"))

    confirmed_findings = [f for f in findings if f[2] != UNCONFIRMED]
    print("== FINDINGS (broken or ambiguous) ==")
    for s, p, v in confirmed_findings:
        print(f"  {s:24s} {p:44s} {v}")
    print(f"  total: {len(confirmed_findings)}")

    print("\n== RESOLVED BELOW RUNG 1 (enumerated, not defects) ==")
    for s, p, v in weak:
        print(f"  {s:24s} {p:44s} {v}")
    print(f"  total: {len(weak)}")
    # #332 — the legends below print only when their section has members, so a
    # run pays for the explanation only when it has something to explain.
    if weak or ignored_hits:
        print("  Rung 1 = as written; doc-relative = rung 1b (beside the referencing document);\n"
              "  fragment = rung 2 (a path suffix in the tree); runtime state = rung 3; sibling =\n"
              "  rung 4 (a neighbouring repo the prose names). Not defects; read each for a wrong\n"
              "  twin (the intended file gone, a namesake matched).")

    # #154 — listed, never ruled. See _in_ignored_dirs.
    if ignored_hits is None:
        print("\n== RESOLVED INSIDE A GITIGNORED DIRECTORY: not checked (not a git work tree) ==")
    elif ignored_hits:
        print("\n== RESOLVED INSIDE A GITIGNORED DIRECTORY (not findings — is any of these build output?) ==")
        for d in sorted(ignored_hits):
            # Sorted: the hits come in hash order, so [0] varied between identical runs (#341).
            s_, f_, r_ = min(ignored_hits[d], key=lambda h: tuple(map(str, h)))
            print(f"  {d:24s} {len(ignored_hits[d]):4d} reference(s), e.g. {s_} {f_} (rung {r_})")
        print(f"  total: {sum(len(v) for v in ignored_hits.values())}")
        print("  A build tree here resolves on this disk and not in CI; state kept out of git on\n"
              "  purpose is fine. git cannot tell the two apart, so this is listed, not ruled (#154).")

    # #122 — the other axis of "report what the extractor dropped". Extensions
    # were reported and SHAPES were not, so CLEAN could not be told apart from
    # never-looked for five shapes. Not findings: nothing here is known to be
    # wrong, only unexamined — which is the whole point of saying it out loud.
    if dropped_shapes:
        print("\n== PATH SHAPES NOT EXTRACTED (outside the population, not checked) ==")
        rows(dropped_shapes)
        print("  Backticked, path-shaped, never extracted (brace groups, bracket placeholders,\n"
              "  root-absolute, Windows and UNC paths). Not findings: a CLEAN verdict says nothing\n"
              "  about them.")

    print("\n== SKIPPED as declared-placeholder ==")
    rows(placeheld)

    print("\n== LINK URLs NOT CHECKED (every URL LINK_RE matched, plus a count of those it could not) ==")
    rows(unchecked)

    print("\n== SKIPPED as asserted-absent ==")
    rows(skipped)

    print("\n== UNCONFIRMED (this run could not decide these) ==")
    for s_, p_, v_ in ([f for f in findings if f[2] == UNCONFIRMED] + undecided_markers):
        print(f"  {s_:24s} {p_:44s} {v_}")
    print(f"  total: {len([f for f in findings if f[2] == UNCONFIRMED]) + len(undecided_markers)}")

    if SKIPPED_WORKTREES:
        print("\n== LINKED WORKTREES NOT SEARCHED (a second checkout, not a second copy) ==")
        for w in sorted(map(str, SKIPPED_WORKTREES)):
            print(f"  {w}")
        print(f"  total: {len(SKIPPED_WORKTREES)}")
        print("  A reference that exists only on one of these branches comes back unresolved.")

    print(f"\n== EXTENSIONS IN TREE NOT EXTRACTED: {', '.join(unknown) if unknown else '(none)'} ==")

    # Three outcomes, not two (#93). `curate` Step 0 sub-step 3 is the precedent
    # for the DISPOSITION — a thing that is neither a pass nor a failure gets its
    # own state and its own status — and NOT for the trigger: curate exits 2 only
    # when *nothing* produced a verdict, while this exits 2 on a single undecided
    # reference in an otherwise fully decided run. Measured, so the citation is
    # scoped rather than borrowed whole.
    #
    # ⚠️ This does NOT make the status a function of the repo alone, and nothing
    # can. Rung 4 gates on a repo name in prose, and a name is only recognisable
    # as a repo name when that repo is on disk, so per-reference decidability is
    # not computable. `bool(siblings)` is a coarse proxy for it in both
    # directions: one unrelated clone next door is enough to make this call rung 4
    # "runnable" for a reference naming a repo that is absent, and that reference
    # is then reported as a defect. What the third state buys is narrower and
    # still worth having — an undecided run now SAYS it is undecided instead of
    # picking one of the two verdicts it has not earned.
    unconfirmed = [f for f in findings if f[2] == UNCONFIRMED] + undecided_markers
    confirmed = [f for f in findings if f[2] != UNCONFIRMED]
    if confirmed or missing:
        parts = []
        if confirmed:
            parts.append('%d finding(s)' % len(confirmed))
        if missing:
            # No rung ran on a document that could not be read, so this count may
            # not sit under a "ruled out by a rung" label. The file's own rule: a
            # count inside a finding message is a measurement, and it has to be true.
            parts.append('%d unreadable document(s)' % len(missing))
        if unconfirmed:
            parts.append('%d left undecided' % len(unconfirmed))
        rc, verdict = 1, 'DEFECTS — ' + ', '.join(parts)
    elif unconfirmed:
        rc, verdict = 2, ('COVERAGE INCOMPLETE — rung 4 did not run (no neighbouring '
                          'repo reachable) and %d reference(s) needed it; none of them '
                          'is ruled on either way' % len(unconfirmed))
    else:
        rc, verdict = 0, 'CLEAN — no findings'
    if st_caught and st_caught4:
        print("\n== LIVENESS: a fabricated path this run seeded was reported%s ==" % (
            '; rung 4 resolved and missed paths in a seeded neighbour' if st_sib
            else '; rung 4 not seeded (%s)' % (st_sib_skip or 'no neighbour reachable')))
    else:
        # 70 is EX_SOFTWARE: the instrument failed, so no verdict above stands.
        print("\n== LIVENESS FAILED: %s ==" % (
            'the seed could not be written, so nothing was checked for liveness' if not st_src
            else 'a path this run seeded was NOT ruled as expected'))
        rc, verdict = 70, 'CHECKER NOT ALIVE — nothing above can be trusted, ' + verdict
    print(f"\n== VERDICT: {verdict} (exit {rc}) ==")
    if rc == 2:
        print("  Report this as its own outcome, never as clean (a real break can sit undecided)\n"
              "  or as defects (a correct repo would fail on where it ran). Exit 2 stays non-zero;\n"
              "  a gate accepts it only by opting in: `|| [ $? -eq 2 ]`.")
    return rc


if __name__ == '__main__':
    sys.exit(main())
