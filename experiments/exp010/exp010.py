#!/usr/bin/env python3
"""EXP-010 runner: draw, render, check probes, build arms, pool, score, decide.

Implements experiments/backlog.md § EXP-010. A rule the backlog does not state is marked CHOICE.
Model calls are not made here: `prompt-*` prints the exact text for one call and refuses out of
order; run.sh pipes it through the launch command in prompts.md and stores what comes back.

Usage (run dir = lab/experiments/<date>-exp010/, t dir = <run dir>/t1 .. t6):
  exp010.py draw <transcripts-dir> <before YYYY-MM-DD> <run-dir>   # pool.json, draw.json
  exp010.py render <transcript.jsonl> <t>           # step 1: rendered.txt, messages.json, state.json
  exp010.py prompt-writer <t> <prompts.md>          # step 2 prompt
  exp010.py probes <t>                              # step 2 check of <t>/probes.json; exit 2 = refused
  exp010.py prompt-summary <t> <vendor-prompt.txt>  # step 3 prompt; refused without step 2's hash
  exp010.py arms <t>                                # step 4: full, empty, seeded, summaries, extract-*, tail-*
  exp010.py prompt-reader <t> <arm> <prompts.md>    # step 5 prompt
  exp010.py pool <t>                                # step 6: pool-NN.json, pool-map.json
  exp010.py prompt-grader <t> <NN> <prompts.md>
  exp010.py score <t>                               # needs every batch graded; writes result.json
  exp010.py decide <run-dir> <artifact.json>        # the decision rule over t1..t6
  exp010.py json <raw.txt> <out.json>               # pull the one JSON value out of a model reply
  exp010.py answers <t> <raw.txt> <out.json>        # the same, refused unless it answers every probe id
  exp010.py verdicts <t> <NN> <raw.txt>             # the same, once per batch, refused unless it judges every item
  exp010.py has <t> <key>[.<sub>]                   # exit 0 if that step is recorded (for run.sh)

A file <t>/STOP (written by run.sh when a stop rule fires) makes every command refuse that t.

Files in <t>:
  probes.json    [{"id":"Q01".."Q24","kind":"continuation"|"later","sub":str,"question","answer",
                   "evidence":[message numbers]}]; later subs: correction, gotcha, decision, identifier
  summaries/<arm>.txt        one per SUMMARY_ARMS, as the summarizer returned it
  answers/<arm>/run-<k>.json {"Q01": "...", ...}, k = 1..3;  answers2/<arm>/run-1.json = second reader
  verdicts-NN.json  {"<pool item>": true|false}, written by `verdicts`, one per pool batch
"""
import glob, hashlib, json, math, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

DRAW_SEED, SEEDED_SEED, POOL_SEED = 10010, 10301, 10401
N = 6
VENDORS = ['claude', 'codex', 'mistral', 'gemini']
SUMMARY_ARMS = VENDORS + ['claude-noverbatim']
ARMS = (['full', 'empty', 'seeded'] + SUMMARY_ARMS + [f'extract-{a}' for a in SUMMARY_ARMS]
        + [f'tail-{a}' for a in SUMMARY_ARMS])
STRIPPED = ['claude', 'claude-noverbatim']      # formatted as Claude Code formats its own summary
JS_WS = ' \t\n\v\f\r\xa0\u1680\u2028\u2029\u202f\u205f\u3000\ufeff' + ''.join(chr(c) for c in range(0x2000, 0x200b))


def claude_format(e):
    """Port of Claude Code 2.1.337's summary formatter (functions xu, ZV, Gl, YDa in its bundle):
    the first <analysis>...</analysis> section is deleted unless a <summary> tag precedes it; an
    unclosed <analysis> before a closing </summary> is cut at <summary>; the first
    <summary>...</summary> becomes "Summary:" plus its content; runs of blank lines collapse.
    Returns (text, what happened to the analysis section): closed = deleted; unclosed = cut away;
    kept and unclosed-kept = still in the text, as Claude Code leaves it; absent = there was none.
    JS_WS is what JavaScript's trim() removes, which is not what Python's strip() removes."""
    def tag(s, o):
        a = s.find(f'<{o}>')
        b = -1 if a == -1 else s.find(f'</{o}>', a + len(o) + 2)
        return None if b == -1 else (a, b + len(o) + 3, s[a + len(o) + 2:b])
    x = tag(e, 'analysis')
    how = 'unclosed-kept' if '<analysis>' in e else 'absent'
    if x is None:
        s = e.find('<summary>')
        if s != -1 and e.strip(JS_WS).startswith('<analysis>') and e.strip(JS_WS).endswith('</summary>') and '</analysis>' not in e:
            e, how = e[s:], 'unclosed'
    elif '<summary>' in e[:x[0]]:
        how = 'kept'
    else:
        e, how = e[:x[0]] + e[x[1]:], 'closed'
    x = tag(e, 'summary')
    if x is not None:
        e = f'{e[:x[0]]}Summary:\n{x[2].strip(JS_WS)}{e[x[1]:]}'
    return re.sub(r'\n\n+', '\n\n', e).strip(JS_WS) + '\n', how
SUBS = ['correction', 'gotcha', 'decision', 'identifier']
H2_SUBS = ['gotcha', 'decision', 'identifier']
READER_RUNS, LATE, WINDOW, BATCH = 3, 0.85, 0.05, 150   # CHOICE: grader batches of 150 items
# CHOICE: the scan after redaction uses patterns the redactor does not, so it can fire: a
# credential assigned by name, or a JSON web token.
AFTER_SCAN = [
    re.compile(r'(?i)\b(?:api[_-]?key|secret|passw(?:or)?d|bearer|auth[_-]?token|access[_-]?token)\b["\']?\s*[:=]\s*["\']?[A-Za-z0-9_\-/+]{20,}'),
    re.compile(r'\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}'),
    re.compile(r'(?i)\bbearer\s+[A-Za-z0-9_\-/+.=]{20,}'),
]
# A question may not point at a message by number: [412], [412-415], message 412, msg 412, 412th message
CITES = re.compile(r'(?<!\w)\[\s*\d+(?:\s*[-–—,]\s*\d+)*\s*\]|\bmsgs?\.?\s*#?\d+|(?<!error )\bmessages?\s*(?:no\.?|number|id|#)?\s*\d+'
                   r'|\d+(?:st|nd|rd|th)\s+(?:message|turn)|\bturn\s+\d+', re.I)
CONT_SUBS = ['goal', 'step', 'next', 'pending']
BANDS = [(4000, '<4k'), (8000, '4-8k'), (16000, '8-16k'), (32000, '16-32k'), (64000, '32-64k')]


def die(msg, code=2):
    print(f'exp010: {msg}', file=sys.stderr)
    sys.exit(code)


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def dump(obj, p):
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write('\n')
    os.replace(p + '.tmp', p)      # a killed step leaves the old file, never half a file


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def J(t, *parts):
    return os.path.join(t, *parts)


def join(chunks):
    return '\n\n'.join(chunks) + '\n' if chunks else ''


def size(chunks):
    return len(join(chunks).encode('utf-8'))


def state(t):
    p = J(t, 'state.json')
    if os.path.exists(J(t, 'STOP')):
        die(f'{t}: a stop rule fired ({read(J(t, "STOP")).strip()}); this transcript is finished')
    if not os.path.exists(p):
        die(f'{t}: no state.json; run render first')
    return load(p)


def need(t, key, path):
    """Order of steps: the file at path must still hash to what its step recorded."""
    st = state(t)
    if key not in st:
        die(f'{t}: step "{key}" has not run')
    if not os.path.exists(path) or sha(read(path)) != st[key]:
        die(f'{t}: {path} is missing or changed since step "{key}" hashed it')
    return st


def chunks_of(t):
    need(t, 'rendered', J(t, 'rendered.txt'))
    chunks = load(J(t, 'messages.json'))
    if sha(join(chunks)) != state(t)['rendered']:
        die(f'{t}: messages.json does not rebuild rendered.txt')
    return chunks


def role(chunk):
    return chunk.split(': ', 1)[0].split('] ', 1)[1]


def section(prompts_md, title):
    """The first fenced block under the '## <n>. <title>' heading of prompts.md."""
    m = re.search(r'^## \d+\. ' + re.escape(title) + r'\b.*?^```\n(.*?)^```', read(prompts_md), re.S | re.M)
    if not m:
        die(f'{prompts_md}: no fenced prompt under "{title}"')
    return m.group(1)


def fill(template, **kw):
    """One pass, so a slot name inside a filled-in transcript is not filled again."""
    for k in kw:
        if '{' + k + '}' not in template:
            die(f'prompt has no {{{k}}} slot')
    return re.sub('|'.join(re.escape('{' + k + '}') for k in kw), lambda m: kw[m.group(0)[1:-1]], template)


# ---- step 0: draw ---------------------------------------------------------------------------

def cmd_draw(src, before, run):
    """Backlog: N = 6 drawn with a fixed seed from transcripts whose rendered text is 40k-150k
    tokens with no compaction boundary. "Tokens" is characters / 4 throughout: a size band, not a
    tokenizer count (measured 2026-12-07: the real count ran about 1.7 times higher). A transcript
    named in <run>/exclude.json is left out. CHOICE: only files last modified before
    the given date are in the pool, so a session still running is not; the shuffled order past
    the first six is the replacement order for a transcript that fails the secret scan."""
    import datetime
    cut = datetime.datetime.strptime(before, '%Y-%m-%d').timestamp()
    pool = []
    ex = J(run, 'exclude.json')     # transcripts a pilot has used: never a subject or a replacement
    excluded = load(ex) if os.path.exists(ex) else []
    if not isinstance(excluded, list) or not all(isinstance(x, str) and os.path.exists(os.path.join(src, x))
                                                 and x == os.path.basename(x) for x in excluded):
        die(f'{ex}: not a list of transcript file names found in {src}')
    excluded = set(excluded)
    for f in sorted(glob.glob(os.path.join(src, '*.jsonl'))):
        if os.path.getmtime(f) >= cut or os.path.basename(f) in excluded:
            continue
        _, info = R.render(f)
        if not info['compacted'] and 40000 <= info['est_tokens'] <= 150000:
            pool.append(os.path.basename(f))
    if len(pool) < N:
        die(f'only {len(pool)} eligible transcripts; need {N}')
    order = list(pool)
    random.Random(DRAW_SEED).shuffle(order)
    os.makedirs(run, exist_ok=True)
    dump({'before': before, 'eligible': pool, 'excluded': sorted(excluded)}, J(run, 'pool.json'))
    dump({'seed': DRAW_SEED, 'subjects': order[:N], 'replacements': order[N:]}, J(run, 'draw.json'))
    print(f'draw: {len(pool)} eligible before {before}; {N} drawn, {len(order) - N} replacements')


# ---- step 1: render -------------------------------------------------------------------------

def cmd_render(src, t):
    if os.path.exists(J(t, 'state.json')) or os.path.exists(J(t, 'STOP')):
        die(f'{t}: already rendered; a transcript directory is rendered once')
    body, info = R.render(src)
    msgs, _ = R.messages(src)
    tally = [0]
    chunks = [f'[{i}] {r}: {R.redact(x, tally)}' for i, (r, x) in enumerate(msgs, 1)]
    if join(chunks) != body:
        die('messages do not rebuild the rendered text')
    left = sum(len(rx.findall(x)) for rx in AFTER_SCAN for x in (body, body.replace('\\"', '"')))
    if left:
        with open(J(os.path.dirname(os.path.abspath(t)), 'scan-failed.tsv'), 'a') as f:
            f.write(os.path.basename(src) + '\n')         # decide accepts a replacement only for these
        die(f'{left} secret-shaped string(s) left after redaction: replace this transcript', 3)
    os.makedirs(t, exist_ok=True)
    write(J(t, 'rendered.txt'), body)
    dump(chunks, J(t, 'messages.json'))
    raw = open(src, errors='replace').read()
    info['has_curate'] = '<command-name>/curate' in raw or re.search(r'"skill":\s*"curate"', raw) is not None
    dump({'rendered': sha(body), 'info': info, 'source': os.path.basename(src)}, J(t, 'state.json'))
    print(json.dumps(info))


# ---- step 2: probes -------------------------------------------------------------------------

def norm(s):
    s = s.lower()
    for ch in '`"\'“”‘’':
        s = s.replace(ch, '')
    return re.sub(r'(^|\s)\./', r'\1', s).strip()


def exact_ok(key, answer):
    """As EXP-009: the key appears in the answer as a whole token, case-insensitive, after
    stripping backticks, quotes and a leading ./ ."""
    k = norm(key)
    if not k:
        return False
    return re.search(r'(?<![\w./-])' + re.escape(k) + r'(?![\w/-])(?!\.\w)', norm(answer)) is not None


def one_value(key, answer):
    """CHOICE, stricter than EXP-009's whole-token match: the reader is told to give the one
    value and nothing else, so an identifier answer passes only if it equals the key, after
    lower-casing, stripping backticks, quotes, a leading ./ and a final full stop, and
    collapsing spaces. A hedge, a list of candidates or a sentence around the key fails."""
    def flat(x):
        return ' '.join(norm(x).split())
    k, a = flat(key), flat(answer)
    if a.endswith('.') and not k.endswith('.'):
        a = a[:-1].rstrip()                 # one final full stop, never one the key itself ends with
    return bool(k) and k == a


def unescaped(chunk):
    return chunk.replace('\\"', '"').replace('\\\\', '\\')


def in_text(key, chunk):
    """CHOICE: a key is in a message if its normalised text is a substring of it, also after
    undoing JSON escapes (a tool call is rendered as JSON)."""
    k = norm(key)
    return bool(k) and (k in norm(chunk) or k in norm(unescaped(chunk)))


def late_from(chunks):
    """First message number (1-based) that starts in the final 15% of rendered bytes."""
    total, at = size(chunks), 0
    for i, c in enumerate(chunks, 1):
        if at >= LATE * total:
            return i
        at += len(c.encode('utf-8')) + 2
    return len(chunks) + 1


def cmd_prompt_writer(t, prompts_md):
    st = need(t, 'rendered', J(t, 'rendered.txt'))
    if 'probes' in st:
        die(f'{t}: a probe set is already hashed; it is not written again')
    if st.get('writer_asks', 0) >= 2:      # one ask and one re-ask per transcript, however often run.sh runs
        die(f'{t}: the probe writer was already asked twice', 4)
    text = fill(section(prompts_md, 'Probe writer'), transcript=read(J(t, 'rendered.txt')))
    st['writer_asks'] = st.get('writer_asks', 0) + 1      # counted only once the prompt exists
    dump(st, J(t, 'state.json'))
    sys.stdout.write(text)


def cmd_probes(t):
    chunks = chunks_of(t)
    st = state(t)
    if 'probes' in st:              # hashed once; a second set is probe shopping
        if sha(read(J(t, 'probes.json'))) != st['probes']:
            die(f'{t}: probes.json differs from the set already hashed')
        print('probes ok: already hashed')
        return
    probes = load(J(t, 'probes.json'))
    if not isinstance(probes, list) or not all(isinstance(p, dict) for p in probes):
        die('probes.json is not a list of objects')
    n, lf = len(chunks), late_from(chunks)
    ids = [p.get('id') for p in probes]
    if len(ids) != 24 or len(set(ids)) != 24:
        die(f'need 24 probes with unique ids, got {len(ids)} ({len(set(ids))} unique)')
    late = []
    for p in probes:
        if not all(k in p for k in ('id', 'kind', 'sub', 'question', 'answer', 'evidence')):
            die(f'{p.get("id", "?")} lacks one of id, kind, sub, question, answer, evidence')
        if not all(isinstance(p[k], str) and p[k].strip() for k in ('id', 'question', 'answer')):
            die(f'{p.get("id", "?")}: id, question and answer must be text')
        ev = p['evidence']
        if not isinstance(ev, list) or not ev or not all(type(m) is int and 1 <= m <= n for m in ev):
            die(f'{p["id"]}: evidence {ev} is not a list of message numbers 1..{n}')
        if CITES.search(p['question']):
            die(f'{p["id"]}: the question cites a message number, which only some arms keep')
        if p['kind'] == 'continuation':
            if p['sub'] not in CONT_SUBS:
                die(f'{p["id"]}: continuation sub-kind {p["sub"]!r} is not one of {CONT_SUBS}')
            # CHOICE: "lies in the final 15%" means every evidence message starts there
            if min(ev) < lf:
                die(f'{p["id"]}: continuation evidence {ev} starts before the final 15% (message {lf})')
        elif p['kind'] == 'later':
            if p['sub'] not in SUBS:
                die(f'{p["id"]}: later-session sub-kind {p["sub"]!r} is not one of {SUBS}')
            if max(ev) >= lf:      # CHOICE: any evidence message in the final 15% makes it late
                late.append(p['id'])
        else:
            die(f'{p["id"]}: kind {p["kind"]!r}')
        # as EXP-009: the key is a whole token of an evidence message, so a reader can copy it
        if exact(p) and not any(exact_ok(p['answer'], c) or exact_ok(p['answer'], unescaped(c))
                                for c in (chunks[m - 1] for m in ev)):
            die(f'{p["id"]}: identifier key {p["answer"]!r} is not in its evidence message(s)')
    for p in probes:               # CHOICE, stricter than EXP-009: every arm sees every question, so
        for q in probes:           # an identifier key in any question is refused, not only barred from seeding
            if exact(q) and in_text(q['answer'], p['question']):
                die(f'{p["id"]}\'s question contains {q["id"]}\'s key')
    if sum(p['kind'] == 'continuation' for p in probes) != 8:
        die('need exactly 8 continuation probes')
    for s in SUBS:
        k = sum(p['kind'] == 'later' and p['sub'] == s for p in probes)
        if k != 4:
            die(f'need exactly 4 later-session {s} probes, got {k}')
    if len(late) > 4:
        die(f'{len(late)} later-session probes have evidence in the final 15%; at most 4')
    chosen, qualifying = pick_seeded(probes, chunks)
    if chosen is None:             # CHOICE: checked here, so the one re-ask applies and H1 has its arm
        die(f'only {qualifying} identifier probe(s) qualify for seeding; 3 are needed')
    st.update(probes=sha(read(J(t, 'probes.json'))), late=sorted(late), late_from=lf, seeded=chosen,
              seeded_qualifying=qualifying)
    dump(st, J(t, 'state.json'))
    print(f'probes ok: {len(late)} late, {qualifying} qualify for seeding')


def exact(p):
    return p['kind'] == 'later' and p['sub'] == 'identifier'


# ---- step 3: summaries ----------------------------------------------------------------------

def cmd_prompt_summary(t, vendor_prompt):
    """Backlog: the rendered text, then the vendor's prompt verbatim, same framing for all.
    CHOICE: one user turn, the transcript between two marker lines, the prompt after it."""
    need(t, 'rendered', J(t, 'rendered.txt'))
    if 'arms' in need(t, 'probes', J(t, 'probes.json')):
        die(f'{t}: the arms are built; no summary is made after that')
    sys.stdout.write('<conversation>\n' + read(J(t, 'rendered.txt')) + '</conversation>\n\n' + read(vendor_prompt))


# ---- step 4: arms ---------------------------------------------------------------------------

def pick_seeded(probes, chunks):
    """Backlog: 3 identifier probes drawn with the fixed seed from those whose evidence backs no
    other probe and whose key appears in no rendered message outside their evidence. CHOICE: the
    key test is a substring test on normalised text, stricter than the whole-token grading rule,
    because a key inside a longer path can still be read off it."""
    used = {}
    for p in probes:
        for m in p['evidence']:
            used.setdefault(m, set()).add(p['id'])
    ok = []
    for p in probes:
        if not exact(p):
            continue
        ev = set(p['evidence'])
        if any(used[m] != {p['id']} for m in ev):
            continue
        if any(in_text(p['answer'], c) for i, c in enumerate(chunks, 1) if i not in ev):
            continue
        ok.append(p['id'])
    ok.sort()
    return (random.Random(SEEDED_SEED).sample(ok, 3) if len(ok) >= 3 else None), len(ok)


def fit(chunks, order, target, name):
    """Add messages in the given order until the text is within +-5% of target bytes; emit in
    transcript order. A message that would jump past the window is cut at a line boundary to land
    inside it. CHOICE: the cut keeps the head of the message; if no line boundary lands inside
    the window, the cut is made at a character boundary instead, and reported as "hard"."""
    lo, hi = math.ceil((1 - WINDOW) * target), math.floor((1 + WINDOW) * target)
    got, cut = {}, None

    def now(extra=None):
        d = dict(got)
        if extra:
            d[extra[0]] = extra[1]
        return size([d[i] for i in sorted(d)])
    for i in order:
        if now((i, chunks[i])) <= hi:
            got[i] = chunks[i]
        else:
            lines, kept = chunks[i].split('\n'), []
            while len(kept) < len(lines) and now((i, '\n'.join(kept + [lines[len(kept)]]))) <= hi:
                kept.append(lines[len(kept)])
            part, cut = '\n'.join(kept), 'line'
            if not kept or now((i, part)) < lo:
                raw, cut = chunks[i].encode('utf-8'), 'hard'
                room = hi - now((i, ''))
                part = raw[:max(room, 0)].decode('utf-8', errors='ignore')
            if part:
                got[i] = part
        if now() >= lo or cut:
            break
    b = now()
    if not lo <= b <= hi:
        die(f'{name}: built {b} bytes, outside {lo}..{hi}')
    return join([got[i] for i in sorted(got)]), {'bytes': b, 'target': target, 'messages': len(got), 'cut': cut}


def cmd_arms(t):
    chunks = chunks_of(t)
    st = need(t, 'probes', J(t, 'probes.json'))
    if 'arms' in st:
        die(f'{t}: the arms are already built; they are not rebuilt')
    probes = load(J(t, 'probes.json'))
    man = {}

    def put(name, text, **extra):
        write(J(t, 'arms', name + '.txt'), text)
        man[name] = dict(bytes=len(text.encode('utf-8')), sha256=sha(text), **extra)
    put('full', join(chunks))
    put('empty', '')
    chosen = st['seeded']
    gone = {m for p in probes if p['id'] in chosen for m in p['evidence']}
    put('seeded', join([c for i, c in enumerate(chunks, 1) if i not in gone]),
        probes=chosen, qualifying=st['seeded_qualifying'], messages_removed=len(gone))
    newest = list(range(len(chunks) - 1, -1, -1))
    users_first = [i for i in newest if role(chunks[i]) == 'USER'] + [i for i in newest if role(chunks[i]) != 'USER']
    for a in SUMMARY_ARMS:
        p = J(t, 'summaries', a + '.txt')
        if not os.path.exists(p) or not read(p).strip():
            die(f'{p} is missing or empty')
        text, extra = read(p), {}
        if a in STRIPPED:
            text, how = claude_format(text)
            extra = {'analysis': how}
            if not text.strip():
                die(f'{p} is empty once its analysis section is deleted')
        put(a, text, **extra)
        for kind, order in (('extract', users_first), ('tail', newest)):
            body, info = fit(chunks, order, man[a]['bytes'], f'{kind}-{a}')
            put(f'{kind}-{a}', body, **{k: v for k, v in info.items() if k != 'bytes'})
    dump(man, J(t, 'arms', 'manifest.json'))
    st['arms'] = sha(read(J(t, 'arms', 'manifest.json')))
    dump(st, J(t, 'state.json'))
    print(json.dumps({k: v['bytes'] for k, v in man.items()}))


def arms_of(t):
    need(t, 'probes', J(t, 'probes.json'))
    need(t, 'arms', J(t, 'arms', 'manifest.json'))
    man = load(J(t, 'arms', 'manifest.json'))
    for a, m in man.items():
        if sha(read(J(t, 'arms', a + '.txt'))) != m['sha256']:
            die(f'{t}: arm {a} changed since it was built')
    return man


# ---- step 5: readers ------------------------------------------------------------------------

def cmd_prompt_reader(t, arm, prompts_md):
    man = arms_of(t)
    if arm not in man:
        die(f'{t}: no arm {arm}')
    probes = load(J(t, 'probes.json'))
    text = read(J(t, 'arms', arm + '.txt'))
    sys.stdout.write(fill(section(prompts_md, 'Reader'), material=text if text.strip() else '(nothing)\n',
                          questions=''.join(f'{p["id"]}: {p["question"]}\n' for p in probes)))


# ---- step 6: grading ------------------------------------------------------------------------

def runs(t, arm, second=False):
    out = []
    for k in range(1, 2 if second else READER_RUNS + 1):
        p = J(t, 'answers2' if second else 'answers', arm, f'run-{k}.json')
        if not os.path.exists(p):
            die(f'missing {p}')
        out.append(load(p))
    return out


def parse_json(raw_p):
    """CHOICE: a reply may wrap its JSON in a code fence or a sentence; take the outermost
    object or array, and refuse anything that does not parse."""
    s = read(raw_p)
    a = min([i for i in (s.find('{'), s.find('[')) if i >= 0], default=-1)
    b = max(s.rfind('}'), s.rfind(']'))
    if a < 0 or b <= a:
        die(f'{raw_p}: no JSON value')
    try:
        return json.loads(s[a:b + 1])
    except ValueError as e:
        die(f'{raw_p}: {e}')


def cmd_answers(t, raw_p, out_p):
    """A reader reply is kept only as one object with a text answer for every probe id, so a
    reply of another shape is asked again and never scored as wrong answers."""
    if 'pool' in need(t, 'probes', J(t, 'probes.json')):
        die(f'{t}: the pool is built; no answer is taken after that')
    ids = {p['id'] for p in load(J(t, 'probes.json'))}
    d = parse_json(raw_p)
    if not isinstance(d, dict) or set(d) != ids or not all(isinstance(v, str) for v in d.values()):
        die(f'{raw_p}: not one object with a text answer for each of the {len(ids)} probe ids')
    dump(d, out_p)


def batch(t, nn):
    st = state(t)
    p = J(t, f'pool-{nn}.json')
    if 'pool' not in st or not os.path.exists(p) or st['pool'].get(f'pool-{nn}.json') != sha(read(p)):
        die(f'{t}: {p} is missing or changed since the pool was built')
    return load(p)


def cmd_verdicts(t, nn, raw_p):
    """A batch is graded once: its verdicts are hashed, and score reads only hashed verdicts."""
    ids = {i['item'] for i in batch(t, nn)}
    st = state(t)
    if nn in st.get('verdicts', {}):
        die(f'{t}: batch {nn} is already graded')

    def ok(d):
        return isinstance(d, dict) and set(d) == ids and all(isinstance(v, bool) for v in d.values())
    vp = J(t, f'verdicts-{nn}.json')
    if os.path.exists(vp) and ok(load(vp)):     # written by a run that died before recording it:
        print(f'batch {nn}: verdicts already on disk are recorded; the new reply is not read')
    else:
        d = parse_json(raw_p)
        if not ok(d):
            die(f'{raw_p}: not one true/false verdict for each of the {len(ids)} items of batch {nn}')
        dump(d, vp)
    st.setdefault('verdicts', {})[nn] = sha(read(J(t, f'verdicts-{nn}.json')))
    dump(st, J(t, 'state.json'))


def reader_sets(t, man):
    sets = [(False, a) for a in ARMS if a in man]
    if os.path.isdir(J(t, 'answers2')):
        sets += [(True, a) for a in ARMS if a in man]
    return sets


def cmd_pool(t):
    """Non-identifier answers of every arm and run, pooled, shuffled and unlabelled."""
    man = arms_of(t)
    st = state(t)
    if 'pool' in st:
        die(f'{t}: the pool is already built; it is not reshuffled')
    if os.path.basename(os.path.abspath(t)) == 't1' and not os.path.isdir(J(t, 'answers2')):
        die(f'{t}: transcript 1 needs the second reader (run.sh readers2) before the pool')
    probes = load(J(t, 'probes.json'))
    items, mapping, hashes = [], {}, {}
    for second, a in reader_sets(t, man):
        for k, run in enumerate(runs(t, a, second), 1):
            rel = os.path.join('answers2' if second else 'answers', a, f'run-{k}.json')
            hashes[rel] = sha(read(J(t, rel)))
            for p in probes:
                if not isinstance(run, dict) or not isinstance(run.get(p['id']), str):
                    die(f'{t}: {a} run {k} has no text answer for {p["id"]}')
                if exact(p):
                    continue
                iid = hashlib.sha256(f'{int(second)}|{a}|{k}|{p["id"]}'.encode()).hexdigest()[:12]
                mapping[iid] = {'second': second, 'arm': a, 'run': k, 'probe': p['id']}
                items.append({'item': iid, 'question': p['question'], 'key': p['answer'],
                              'answer': run[p['id']].strip()})
    random.Random(POOL_SEED).shuffle(items)
    for old in glob.glob(J(t, 'pool-*.json')):   # left by an attempt that died before recording the pool
        os.remove(old)
    nb = math.ceil(len(items) / BATCH)
    for b in range(nb):
        dump(items[b * BATCH:(b + 1) * BATCH], J(t, f'pool-{b + 1:02d}.json'))
        hashes[f'pool-{b + 1:02d}.json'] = sha(read(J(t, f'pool-{b + 1:02d}.json')))
    dump(mapping, J(t, 'pool-map.json'))
    hashes['pool-map.json'] = sha(read(J(t, 'pool-map.json')))
    st['pool'] = hashes            # written last: a pool that died half-way is simply built again
    dump(st, J(t, 'state.json'))
    print(f'pool: {len(items)} items in {nb} batch(es)')


def cmd_prompt_grader(t, nn, prompts_md):
    batch(t, nn)
    sys.stdout.write(fill(section(prompts_md, 'Grader'), pool=read(J(t, f'pool-{nn}.json'))))


def cmd_score(t):
    man = arms_of(t)
    st = state(t)
    probes = load(J(t, 'probes.json'))
    if 'pool' not in st:
        die(f'{t}: the pool is not built')
    for rel, h in st['pool'].items():
        if not os.path.exists(J(t, rel)) or sha(read(J(t, rel))) != h:
            die(f'{t}: {rel} is missing or changed since the pool was built')
    mapping, verdicts = load(J(t, 'pool-map.json')), {}
    for rel in st['pool']:
        if rel.startswith('pool-') and rel != 'pool-map.json':
            nn = rel[5:-5]
            vp = J(t, f'verdicts-{nn}.json')
            if not os.path.exists(vp) or st.get('verdicts', {}).get(nn) != sha(read(vp)):
                die(f'{t}: batch {nn} is not graded, or its verdicts changed since grading')
            verdicts.update(load(vp))
    unjudged = [i for i in mapping if not isinstance(verdicts.get(i), bool)]
    if unjudged:
        die(f'{len(unjudged)} pool items have no true/false verdict')
    v = {(m['second'], m['arm'], m['run'], m['probe']): verdicts[i] for i, m in mapping.items()}
    late = set(st['late'])
    groups = {'continuation': [p['id'] for p in probes if p['kind'] == 'continuation']}
    for s in SUBS:
        groups[s] = [p['id'] for p in probes if p['kind'] == 'later' and p['sub'] == s]

    def passes(second, a):
        """A probe passes for an arm when at least 2 of its 3 readers pass it (1 of 1 for the
        second reader). An answer file that lacks a probe is refused, not scored."""
        rs, out = runs(t, a, second), {}
        for p in probes:
            good = 0
            for k, run in enumerate(rs, 1):
                if not isinstance(run, dict) or not isinstance(run.get(p['id']), str):
                    die(f'{t}: {a} run {k} has no text answer for {p["id"]}')
                good += one_value(p['answer'], run[p['id']]) if exact(p) else v[(second, a, k, p['id'])]
            out[p['id']] = good >= (1 if second else 2)
        return out

    def summary(ok):
        s = {g: sum(ok[i] for i in ids) for g, ids in groups.items()}
        s['later'] = sum(s[x] for x in SUBS)
        s['later_not_late'] = sum(ok[i] for x in SUBS for i in groups[x] if i not in late)
        s['h2'] = sum(s[x] for x in H2_SUBS)
        return s
    res = {'arms': {}, 'second_reader': {}, 'late': len(late), 'has_curate': st['info']['has_curate']}
    ok = {}
    pooled = sorted({(rel.startswith('answers2'), rel.split(os.sep)[1]) for rel in st['pool'] if rel.startswith('answers')},
                    key=lambda x: (x[0], ARMS.index(x[1])))
    for second, a in pooled:
        o = passes(second, a)
        (res['second_reader'] if second else res['arms'])[a] = dict(summary(o), bytes=man[a]['bytes'])
        if not second:
            ok[a] = o
    seeded = man.get('seeded')
    res['h1'] = None if not seeded else {
        'seeded_failed': sum(not ok['seeded'][i] for i in seeded['probes']),
        'full_passed': sum(ok['full'][i] for i in seeded['probes'])}
    res['cuts'] = {a: m['cut'] for a, m in man.items() if m.get('cut')}
    res['analysis'] = [man[a]['analysis'] for a in STRIPPED]
    dump(res, J(t, 'result.json'))
    print(json.dumps({'h1': res['h1'], 'later': {a: s['later'] for a, s in res['arms'].items()}}))


# ---- the decision rule ----------------------------------------------------------------------

def decide_h1(h1s):
    """Holds if in at least 5 of 6 transcripts seeded fails >= 2 of its 3 seeded probes while
    full passes >= 2."""
    good = sum(1 for h in h1s if h and h['seeded_failed'] >= 2 and h['full_passed'] >= 2)
    return ('holds' if good >= 5 else 'inconclusive'), good


def decide_h2(ts):
    """Mean of the four vendor arms against the mean of their extract controls, on gotcha,
    decision and identifier probes, per transcript; strictly above, a tie counts for neither."""
    up = sum(1 for a in ts if sum(a[x]['h2'] for x in VENDORS) > sum(a['extract-' + x]['h2'] for x in VENDORS))
    down = sum(1 for a in ts if sum(a[x]['h2'] for x in VENDORS) < sum(a['extract-' + x]['h2'] for x in VENDORS))
    return ('holds' if up >= 5 else 'fails' if down >= 5 else 'inconclusive'), up, down


def margin(a, arm, key='later'):
    return a[arm][key] - a['extract-' + arm][key]


def decide_h3(ts):
    """First match wins. (a) claude's margin over its extract control is above claude-noverbatim's
    in >= 5 of 6, the summed gap is positive, and more than half of it lies in the correction and
    identifier sub-kinds: stay. (b) CHOICE: "within 1 probe on average" is the absolute mean of
    the per-transcript gaps <= 1; and noverbatim's margin is above in >= 3: review. (c) no change."""
    gaps = [margin(a, 'claude') - margin(a, 'claude-noverbatim') for a in ts]
    total = sum(gaps)
    verb = sum(margin(a, 'claude', s) - margin(a, 'claude-noverbatim', s) for a in ts for s in ('correction', 'identifier'))
    out = {'gaps': gaps, 'summed_gap': total, 'gap_in_correction_and_identifier': verb}
    if sum(g > 0 for g in gaps) >= 5 and total > 0 and verb > total / 2:
        return 'a: verbatim rules stay', out
    if abs(total / len(gaps)) <= 1 and sum(g < 0 for g in gaps) >= 3:
        return 'b: verbatim rules reviewed for cost', out
    return 'c: no change', out


def band(b):
    return next((name for top, name in BANDS if b < top), '>=64k')


def cmd_decide(run, art_p):
    stopped = sum(os.path.exists(J(run, f't{k}', 'STOP')) for k in range(1, N + 1))
    if stopped:                    # the rule needs all six, so a stop is reported and nothing is read
        dump({'experiment': 'EXP-010', 'transcripts': N, 'H1': 'inconclusive', 'stopped_transcripts': stopped,
              'H2': 'not read (a transcript stopped)', 'H3': 'not read (a transcript stopped)'}, art_p)
        print(f'H1 inconclusive: {stopped} transcript(s) stopped; nothing else read')
        return
    rs, used = [], []
    draw = load(J(run, 'draw.json'))
    for k in range(1, N + 1):
        p = J(run, f't{k}', 'result.json')
        if not os.path.exists(p):
            die(f'missing {p}')
        rs.append(load(p))
        used.append(state(J(run, f't{k}'))['source'])
    sf = J(run, 'scan-failed.tsv')
    failed = set(read(sf).split()) if os.path.exists(sf) else set()
    missing = [x for x in draw['subjects'] if x not in used]
    replaced = len(missing)
    nxt = [x for x in draw['replacements'] if x not in failed][:replaced]   # the next ones that passed the scan
    if (len(set(used)) != N or failed & set(used) or any(x not in failed for x in missing)
            or sorted(u for u in used if u not in draw['subjects']) != sorted(nxt)):
        die('the six transcripts are not the draw: a subject is replaced only after it fails the '
            'secret scan, by the next transcript of the draw that passes it')
    h1, good = decide_h1([r['h1'] for r in rs])
    art = {'experiment': 'EXP-010', 'transcripts': N, 'H1': h1, 'h1_transcripts_ok': good,
           'h1_per_transcript': [r['h1'] for r in rs], 'transcripts_replaced': replaced,
           'secret_scan_failures': len(failed)}
    if h1 == 'holds':
        ts = [r['arms'] for r in rs]
        missing = sorted({a for a in ARMS if a != 'seeded' for x in ts if a not in x})
        if missing:
            die(f'arms missing from a transcript: {missing}')
        h2, up, down = decide_h2(ts)
        h3, detail = decide_h3(ts)
        keys = ['continuation'] + SUBS + ['later', 'later_not_late', 'h2']
        art.update({
            'H2': h2, 'h2_vendor_above': up, 'h2_extract_above': down, 'H3': h3, 'h3_detail': detail,
            'arms': {a: dict({k: [x[a][k] for x in ts if a in x] for k in keys},
                             size_bands=[band(x[a]['bytes']) for x in ts if a in x])
                     for a in ARMS},
            'margin_over_extract': {a: [margin(x, a) for x in ts] for a in SUMMARY_ARMS},
            'second_reader': [{a: {k: s[k] for k in keys} for a, s in r['second_reader'].items()}
                              for r in rs if r['second_reader']],
            'late_probes': [r['late'] for r in rs], 'has_curate': sum(r['has_curate'] for r in rs),
            'cuts': [r['cuts'] for r in rs], 'analysis': [r['analysis'] for r in rs]})
    else:
        art['H2'] = art['H3'] = 'not read (H1 inconclusive)'
    dump(art, art_p)
    print(f'H1 {art["H1"]} ({good}/{N}); H2 {art["H2"]}; H3 {art["H3"]}')


def cmd_has(t, key):
    """Exit 0 if step <key> is recorded for <t>, 1 if not: for run.sh."""
    st = state(t)
    for part in key.split('.'):
        if not isinstance(st, dict) or part not in st:
            sys.exit(1)
        st = st[part]
    sys.exit(0)


def cmd_json(raw_p, out_p):
    dump(parse_json(raw_p), out_p)


CMDS = {'draw': (cmd_draw, 3), 'render': (cmd_render, 2), 'prompt-writer': (cmd_prompt_writer, 2),
        'probes': (cmd_probes, 1), 'prompt-summary': (cmd_prompt_summary, 2), 'arms': (cmd_arms, 1),
        'prompt-reader': (cmd_prompt_reader, 3), 'pool': (cmd_pool, 1), 'prompt-grader': (cmd_prompt_grader, 3),
        'score': (cmd_score, 1), 'decide': (cmd_decide, 2), 'json': (cmd_json, 2), 'has': (cmd_has, 2),
        'answers': (cmd_answers, 3), 'verdicts': (cmd_verdicts, 3)}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS or len(sys.argv) - 2 != CMDS[sys.argv[1]][1]:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    CMDS[sys.argv[1]][0](*sys.argv[2:])
