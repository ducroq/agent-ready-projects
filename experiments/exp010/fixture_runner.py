"""Seeded cases for exp010.py. Run: python3 -I fixture_runner.py  (exit 0 = all behaved).

Builds a synthetic transcript, walks every step in a temp dir with made-up probes, summaries,
answers and verdicts, and checks that each refusal fires and each decision goes the seeded way."""
import contextlib, copy, io, json, os, re, shutil, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp010 as X

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS = os.path.join(HERE, 'prompts.md')
checks = {}


def code(fn, *a):
    """Exit code of fn: 0 if it returns."""
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        try:
            fn(*a)
        except SystemExit as e:
            return e.code or 0
    return 0


def refused(fn, *a):
    """True if fn exits non-zero having printed nothing: a refusal comes before any output."""
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()) as out:
        try:
            fn(*a)
        except SystemExit as e:
            return bool(e.code) and not out.getvalue()
    return False


def quiet(fn, *a):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()) as out:
        fn(*a)
    return out.getvalue()


def transcript(path, n, extra=None):
    """n messages, a user message every 4th, one unique path per message."""
    E = []
    for i in range(1, n + 1):
        body = f'note {i} mentions src/mod{i:03d}.py once\n' + '\n'.join(f'line {j} of message {i} filler text' for j in range(6))
        if i % 4 == 1:
            E.append({'type': 'user', 'message': {'content': body}})
        else:
            E.append({'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': body}]}})
    open(path, 'w').write('\n'.join(json.dumps(e) for e in E + (extra or [])))


tmp = tempfile.mkdtemp()
src, t = os.path.join(tmp, 's.jsonl'), os.path.join(tmp, 'run', 'tA')
transcript(src, 200)

# ---- step 1 ---------------------------------------------------------------------------------
checks['prompt refused before render'] = refused(X.cmd_prompt_writer, t, PROMPTS)
os.makedirs(os.path.join(tmp, 'elsewhere'))
leaky = os.path.join(tmp, 'elsewhere', 'leaky.jsonl')
transcript(leaky, 8, [{'type': 'user', 'message': {'content': 'api_key = "abcdefghijklmnopqrstuvwx1234"'}}])
checks['a secret the redactor misses stops the transcript (exit 3)'] = code(X.cmd_render, leaky, os.path.join(tmp, 'leaky')) == 3
for name, extra in (('in a tool call', {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'export API_KEY="Zk3xQ9vT7mN2pL5wR8yB4cD6"'}}]}}),
                    ('as a bearer header', {'type': 'user', 'message': {'content': 'Authorization: Bearer Zk3xQ9vT7mN2pL5wR8yB4cD6'}}),
                    ('as a web token', {'type': 'user', 'message': {'content': 'eyJhbGciOiJIUzI1NiIsInR5cCI6.eyJzdWIiOiIxMjM0'}})):
    transcript(leaky, 8, [extra])
    checks[f'a credential {name} stops the transcript'] = code(X.cmd_render, leaky, os.path.join(tmp, 'leaky')) == 3
checks['each scan failure is recorded beside the transcript directories'] = X.read(os.path.join(tmp, 'scan-failed.tsv')).split() == ['leaky.jsonl'] * 4 \
    and not os.path.exists(os.path.join(tmp, 'elsewhere', 'scan-failed.tsv'))
quiet(X.cmd_render, src, t)
checks['a transcript directory is rendered once'] = refused(X.cmd_render, src, t)
tB = os.path.join(tmp, 'run', 'tB')
quiet(X.cmd_render, src, tB)
checks['a broken prompt file does not spend an ask'] = refused(X.cmd_prompt_writer, tB, src) and 'writer_asks' not in X.state(tB)
quiet(X.cmd_prompt_writer, tB, PROMPTS)
quiet(X.cmd_prompt_writer, tB, PROMPTS)
checks['the probe writer is asked at most twice per transcript (exit 4)'] = code(X.cmd_prompt_writer, tB, PROMPTS) == 4
chunks = X.chunks_of(t)
body = X.read(os.path.join(t, 'rendered.txt'))
lf = X.late_from(chunks)
mine = next(i for i in range(1, 201) if body.index(f'[{i}] ') >= 0.85 * len(body.encode()))
checks['late boundary is the first message starting in the final 15%'] = lf == mine and 165 <= lf <= 175
checks['writer prompt carries the record'] = '[200] ASSISTANT:' in quiet(X.cmd_prompt_writer, t, PROMPTS)

# ---- step 2 ---------------------------------------------------------------------------------


def probe(n, kind, sub, ev, answer=None):
    return {'id': f'Q{n:02d}', 'kind': kind, 'sub': sub, 'question': f'what about item {n}?',
            'answer': answer or f'answer {n}', 'evidence': ev}


GOOD = [probe(n, 'continuation', 'next', [180 + n]) for n in range(1, 9)]
n = 9
for sub in X.SUBS:
    for k in range(4):
        m = 10 + n
        GOOD.append(probe(n, 'later', sub, [m], f'src/mod{m:03d}.py' if sub == 'identifier' else None))
        n += 1
GOOD[8]['evidence'] = [19, 191]          # two later probes are late: one evidence message in the final 15%
GOOD[9]['evidence'] = [192]
IDENT = [p for p in GOOD if p['sub'] == 'identifier']


def with_probes(ps):
    X.dump(ps, os.path.join(t, 'probes.json'))
    return refused(X.cmd_probes, t)


def mutate(fn):
    ps = copy.deepcopy(GOOD)
    fn(ps)
    return with_probes(ps)


checks['23 probes refused'] = with_probes(GOOD[:-1])
checks['early continuation evidence refused'] = mutate(lambda ps: ps[0].update(evidence=[5, 185]))
checks['5 late later-probes refused'] = mutate(lambda ps: [p.update(evidence=[p['evidence'][0], 195]) for p in ps[10:13]])
checks['identifier key off its evidence refused'] = mutate(lambda ps: ps[-1].update(answer='src/mod999.py')) and mutate(lambda ps: ps[-1].update(answer='src/mod050.py'))
checks['identifier key that is only part of a token in its evidence refused'] = mutate(lambda ps: ps[-1].update(answer=ps[-1]['answer'][4:]))
checks['continuation evidence one message before the boundary refused'] = mutate(lambda ps: ps[0].update(evidence=[lf - 1]))
checks['evidence 0, true or a bare number refused'] = mutate(lambda ps: ps[9].update(evidence=[0])) and mutate(lambda ps: ps[9].update(evidence=[True])) and mutate(lambda ps: ps[9].update(evidence=192))
checks['a numeric answer refused'] = mutate(lambda ps: ps[9].update(answer=328))
checks['key in its own question refused'] = mutate(lambda ps: ps[-1].update(question='is it ' + ps[-1]['answer'] + '?'))
checks['identifier key in another question refused'] = mutate(lambda ps: ps[8].update(question='what else touched ' + ps[-1]['answer'] + '?')) and mutate(lambda ps: ps[8].update(question='what is /abs/' + ps[-1]['answer'] + 'c?'))
checks['5 of one sub-kind refused'] = mutate(lambda ps: ps[8].update(sub='gotcha'))
checks['unknown continuation sub-kind refused'] = mutate(lambda ps: ps[0].update(sub='later'))
checks['evidence outside the record refused'] = mutate(lambda ps: ps[9].update(evidence=[999]))
checks['a question citing a message number refused'] = all(mutate(lambda ps, q=q: ps[3].update(question=q)) for q in (
    'what did message 412 say?', 'what is in [412]?', 'see [412, 415]?', 'what was message number 412?', 'what did msg 12 say?', 'what was the 412th message?',
    'see [412–415]?', 'see [ 412 ]?', 'what happened in turn 412?', 'what was said in the 412th turn?', 'what did message ID 412 say?'))
checks['a question about argv[1], a msg field or an error message is not a citation'] = not any(X.CITES.search(q) for q in (
    'What does sys.argv[1] hold?', 'What did the error message mean?', 'What is the `msg` field for?', 'What was the commit msg?',
    'What does the error message 404 mean?'))
checks['fewer than 3 probes fit for seeding refused'] = mutate(lambda ps: [ps[10].update(evidence=ps[-1]['evidence']), ps[11].update(evidence=ps[-2]['evidence'])])
checks['a probe set that is not a list of objects refused'] = with_probes({'probes': GOOD})
checks['summary prompt refused before probes pass'] = refused(X.cmd_prompt_summary, t, PROMPTS)
checks['good probes accepted'] = not with_probes(GOOD)
checks['2 late probes recorded'] = X.state(t)['late'] == ['Q09', 'Q10']
checks['a second probe set refused once one is hashed'] = mutate(lambda ps: ps[3].update(question='another question?'))
checks['writer prompt refused once probes are hashed'] = refused(X.cmd_prompt_writer, t, PROMPTS)
X.dump(GOOD, os.path.join(t, 'probes.json'))
tC = os.path.join(tmp, 'run', 'tC')
src2 = os.path.join(tmp, 's2.jsonl')
transcript(src2, 200, [{'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'grep "late_from" x.py'}}]}}])
quiet(X.cmd_render, src2, tC)
quoted = copy.deepcopy(GOOD)
quoted[-1].update(answer='grep "late_from" x.py', evidence=[201])
X.dump(quoted, os.path.join(tC, 'probes.json'))
checks['a quoted command is found in its JSON tool call as evidence'] = not refused(X.cmd_probes, tC)
checks['summary prompt after probes'] = quiet(X.cmd_prompt_summary, t, PROMPTS).startswith('<conversation>\n[1] USER:')

key = IDENT[1]['answer']
checks['all 4 identifier probes fit for seeding'] = X.pick_seeded(GOOD, chunks)[1] == 4
dup = list(chunks)
dup[0] += ' also ' + key
checks['key outside its evidence barred from seeding'] = X.pick_seeded(GOOD, dup)[1] == 3
dup = list(chunks)
dup[1] = '[2] TOOL: call Bash: {"command": "cat /abs/' + key + '"}'
checks['key inside a longer path in a tool call barred from seeding'] = X.pick_seeded(GOOD, dup)[1] == 3
shared = copy.deepcopy(GOOD)
shared[10]['evidence'] = IDENT[1]['evidence']
checks['shared evidence barred from seeding'] = X.pick_seeded(shared, chunks)[1] == 3

# ---- grading rules --------------------------------------------------------------------------
checks['identifier: the value alone passes'] = all(X.one_value(k, a) for k, a in (
    ('src/mod019.py', '`./src/mod019.py`.'), ('git log -5', 'git  log -5'), ('#321', '"#321"'), ('tests/unknown-skill/run.sh', 'tests/unknown-skill/run.sh'), ('Src/A.py', 'src/a.py')))
checks['identifier: a list of candidates fails'] = not any(X.one_value(k, a) for k, a in (
    ('src/mod019.py', 'One of: src/mod018.py, src/mod019.py'), ('make lint', 'make lint or make test'), ('run.sh', 'run.sh, not run.sh.bak'), ('src/a.py', 'src/a.py or src/a.pyc')))
checks['identifier: a hedge or a sentence fails'] = not any(X.one_value(k, a) for k, a in (
    ('#321', 'UNKNOWN (maybe #321)'), ('#321', 'maybe #321'), ('src/a.py', 'The file is src/a.py'), ('src/mod019.py', 'mod019.py'), ('', '')))
checks['identifier: whole token only'] = not X.exact_ok('mod019.py', 'src/mod019.py') and not X.exact_ok('#32', 'issue #321') and not X.exact_ok('run.sh', 'run.sh.bak')
checks['identifier: one final full stop is ignored, no more'] = X.one_value('src/a.py', 'src/a.py.') and not X.one_value('src/a.py', 'src/a.py...') and not X.one_value('git diff HEAD..', 'git diff HEAD') and not X.one_value('HEAD..', 'HEAD...')
checks['identifier: quotes and ./ ignored'] = X.exact_ok('src/a.py', 'it is "./src/a.py"') and X.exact_ok('Src/A.py', '`src/a.py`')
checks['a quoted command is found in its JSON tool call'] = X.in_text('grep "late_from" x.py', '[3] TOOL: call Bash: {"command": "grep \\"late_from\\" x.py"}')


def reply(text, fn, *a):
    p = os.path.join(tmp, 'reply.txt')
    open(p, 'w').write(text)
    return code(fn, *a[:a.index(None)], p, *a[a.index(None) + 1:])


full_answers = {p['id']: 'x' for p in GOOD}
out = os.path.join(tmp, 'out.json')
checks['reader reply in a code fence accepted'] = reply('```json\n' + json.dumps(full_answers) + '\n```', X.cmd_answers, t, None, out) == 0
checks['reader reply wrapped in an object refused'] = reply(json.dumps({'answers': full_answers}), X.cmd_answers, t, None, out) != 0
checks['reader reply as a list refused'] = reply(json.dumps([full_answers]), X.cmd_answers, t, None, out) != 0
checks['reader reply missing a probe refused'] = reply(json.dumps({k: v for k, v in full_answers.items() if k != 'Q05'}), X.cmd_answers, t, None, out) != 0
checks['reader reply with an extra id refused'] = reply(json.dumps(dict(full_answers, Q25='x')), X.cmd_answers, t, None, out) != 0
checks['reader reply with a non-text answer refused'] = reply(json.dumps(dict(full_answers, Q05=5)), X.cmd_answers, t, None, out) != 0
checks['reader reply with lower-case ids refused'] = reply(json.dumps({k.lower(): v for k, v in full_answers.items()}), X.cmd_answers, t, None, out) != 0
checks['a JSON array reply parses'] = reply('here: [1, 2]', X.cmd_json, None, out) == 0 and X.load(out) == [1, 2]
checks['a reply with no JSON refused'] = reply('sorry, no', X.cmd_json, None, out) != 0

# ---- step 4: arms ---------------------------------------------------------------------------
checks['arms refused without summaries'] = refused(X.cmd_arms, t)
sizes = {'claude': 6000, 'codex': 700, 'mistral': 1500, 'gemini': 3000, 'claude-noverbatim': 4000}
SCRATCH = '<analysis>\n' + 'scratch notes that no later session sees\n' * 30 + '</analysis>\n\n'
W = lambda b: ('summary words ' * b)[:b]
for a, b in sizes.items():
    X.write(os.path.join(t, 'summaries', a + '.txt'), (SCRATCH if a == 'codex' else '') + W(b) + '\n')
X.write(os.path.join(t, 'summaries', 'claude.txt'), SCRATCH + '<summary>\n' + W(6000) + '\n</summary>\n\n\n\n<analysis>second scratch</analysis>\n')
X.write(os.path.join(t, 'summaries', 'claude-noverbatim.txt'), SCRATCH)
checks['a Claude summary that is only an analysis section is refused'] = refused(X.cmd_arms, t)
X.write(os.path.join(t, 'summaries', 'claude-noverbatim.txt'), W(4000) + '\n')
quiet(X.cmd_arms, t)
man = X.load(os.path.join(t, 'arms', 'manifest.json'))
arm = lambda a: X.read(os.path.join(t, 'arms', a + '.txt'))
checks['a Claude arm is formatted as Claude Code formats it'] = arm('claude') == 'Summary:\n' + W(6000).strip() + '\n\n<analysis>second scratch</analysis>\n' \
    and man['claude']['analysis'] == 'closed' and man['claude-noverbatim']['analysis'] == 'absent'
checks['other vendors keep their whole reply'] = arm('codex') == SCRATCH + W(700) + '\n' and 'analysis' not in man['codex']
checks['an unclosed analysis section is cut at the summary tag'] = X.claude_format('<analysis>\nabc\n<summary>S</summary>') == ('Summary:\nS\n', 'unclosed')
checks['an unclosed analysis section not followed to the end by a summary stays, and is reported'] = \
    X.claude_format('<analysis>a\n<summary>S</summary>\ntrailing') == ('<analysis>a\nSummary:\nS\ntrailing\n', 'unclosed-kept')
checks['a closing analysis tag with no opening one changes nothing'] = X.claude_format('x</analysis>\n<summary>S</summary>') == ('x</analysis>\nSummary:\nS\n', 'absent')
checks['an analysis section that wraps the summary is deleted with it'] = X.claude_format('<analysis>a <summary>S</summary> b</analysis>') == ('\n', 'closed')
checks['the formatter trims what JavaScript trims'] = X.claude_format('\ufeff<analysis>a\n<summary>S</summary>') == ('Summary:\nS\n', 'unclosed') \
    and X.claude_format('<summary>S</summary>\x1c')[0] == 'Summary:\nS\x1c\n'
checks['an analysis section after the summary tag is kept'] = X.claude_format('<summary>S <analysis>x</analysis></summary>')[1] == 'kept'
checks['controls are sized to the formatted summary'] = man['claude']['bytes'] < 6100 and abs(man['extract-claude']['bytes'] - man['claude']['bytes']) <= 0.05 * man['claude']['bytes']
X.write(os.path.join(t, 'summaries', 'codex.txt'), 'a different summary\n')
checks['arms are built once'] = refused(X.cmd_arms, t) and X.read(os.path.join(t, 'arms', 'codex.txt')) != 'a different summary\n'
checks['a summary swapped after the arms does not reach a reader'] = 'a different summary' not in quiet(X.cmd_prompt_reader, t, 'codex', PROMPTS)
checks['no summary prompt after the arms'] = refused(X.cmd_prompt_summary, t, PROMPTS)
checks['controls within 5% of their summary'] = all(
    abs(man[f'{k}-{a}']['bytes'] - man[a]['bytes']) <= 0.05 * man[a]['bytes'] for a in sizes for k in ('extract', 'tail'))
ext = X.read(os.path.join(t, 'arms', 'extract-codex.txt'))
tail = X.read(os.path.join(t, 'arms', 'tail-codex.txt'))
checks['extract takes newest user messages first'] = '[197] USER' in ext and '[200] ASSISTANT' not in ext
checks['tail takes newest messages of any role'] = '[200] ASSISTANT' in tail
checks['extract emitted in transcript order'] = 0 <= ext.find('[193] USER') < ext.find('[197] USER')
big = X.read(os.path.join(t, 'arms', 'extract-claude.txt'))
checks['extract falls back to other roles after users'] = man['extract-claude']['bytes'] < 6400 and '[197] USER' in big
seeded = X.read(os.path.join(t, 'arms', 'seeded.txt'))
sp = man['seeded']['probes']
keys = [p['answer'] for p in GOOD if p['id'] in sp]
checks['seeded removes exactly its keys'] = len(sp) == 3 and not any(k in seeded for k in keys) and all(k in X.read(os.path.join(t, 'arms', 'full.txt')) for k in keys)
_, info = X.fit(['[1] USER: ' + 'x' * 5000], [0], 1000, 'one long line')
checks['a message with no line boundary is hard-cut into the window'] = info['cut'] == 'hard' and 950 <= info['bytes'] <= 1050
_, info = X.fit(['[1] USER: a\n' + 'x' * 5000], [0], 1000, 'short line then long line')
checks['a line cut that lands below the window becomes a hard cut'] = info['cut'] == 'hard' and 950 <= info['bytes'] <= 1050
cut, info = X.fit(['[1] USER: a\n' + '\n'.join('y' * 40 for _ in range(100))], [0], 1000, 'lines')
checks['a long message is cut at a line boundary'] = info['cut'] == 'line' and cut.endswith('y' * 40 + '\n')
checks['fill is one pass'] = X.fill('A {material} B {questions}', material='{questions}', questions='Q') == 'A {questions} B Q'
rp = quiet(X.cmd_prompt_reader, t, 'empty', PROMPTS)
checks['reader prompt lists 24 questions'] = len(re.findall(r'(?m)^Q\d\d: ', rp)) == 24 and '(nothing)' in rp
ok = True
for a in (list(man)[0], list(man)[-1], 'tail-codex'):
    was = X.read(os.path.join(t, 'arms', a + '.txt'))
    X.write(os.path.join(t, 'arms', a + '.txt'), was + 'edited')
    ok = ok and refused(X.cmd_prompt_reader, t, 'full', PROMPTS)
    X.write(os.path.join(t, 'arms', a + '.txt'), was)
checks['an arm edited after building is refused, whichever arm'] = ok and not refused(X.cmd_prompt_reader, t, 'full', PROMPTS)
edited = copy.deepcopy(GOOD)
edited[3]['question'] = 'a question changed after the arms were built?'
X.dump(edited, os.path.join(t, 'probes.json'))
checks['probes edited after hashing are refused by the reader prompt'] = refused(X.cmd_prompt_reader, t, 'full', PROMPTS)
X.dump(GOOD, os.path.join(t, 'probes.json'))
checks['size bands'] = (X.band(3999), X.band(4000), X.band(70000)) == ('<4k', '4-8k', '>=64k')


# ---- answers, pool, score, decide -----------------------------------------------------------
def unpool(tdir):
    """Fixture only: forget the pool and its grading, so changed answers can be pooled afresh."""
    for f in os.listdir(tdir):
        if f.startswith(('pool-', 'verdicts-')) or f == 'result.json':
            os.remove(os.path.join(tdir, f))
    st = X.load(os.path.join(tdir, 'state.json'))
    st.pop('pool', None)
    st.pop('verdicts', None)
    X.dump(st, os.path.join(tdir, 'state.json'))


def grade(tdir):
    """Grade every batch not graded yet (a candidate is right if it holds the key), then score."""
    n = 0
    for f in sorted(os.listdir(tdir)):
        if re.fullmatch(r'pool-\d+\.json', f):
            items = X.load(os.path.join(tdir, f))
            n += len(items)
            if code(X.cmd_has, tdir, 'verdicts.' + f[5:-5]):
                X.write(os.path.join(tmp, 'grader.txt'), json.dumps({i['item']: i['key'] in i['answer'] for i in items}))
                quiet(X.cmd_verdicts, tdir, f[5:-5], os.path.join(tmp, 'grader.txt'))
    quiet(X.cmd_score, tdir)
    return X.load(os.path.join(tdir, 'result.json')), n


def judge(tdir):
    quiet(X.cmd_pool, tdir)
    return grade(tdir)


def answer_all(tdir, right, second=None, pool_only=False):
    """right(arm, probe) -> bool. Wrong answers say UNKNOWN; reader 3 is always wrong, so a pass
    needs exactly the 2-of-3 rule. second(arm, probe) answers for the second reader."""
    for a in X.ARMS:
        for k in (1, 2, 3):
            ans = {p['id']: (p['answer'] if right(a, p) and k < 3 else 'UNKNOWN') for p in GOOD}
            X.write(os.path.join(tdir, 'answers', a, f'run-{k}.json'), json.dumps(ans))
        if second:
            ans = {p['id']: (p['answer'] if second(a, p) else 'UNKNOWN') for p in GOOD}
            X.write(os.path.join(tdir, 'answers2', a, 'run-1.json'), json.dumps(ans))
    return quiet(X.cmd_pool, tdir) if pool_only else judge(tdir)


def world(vendor_gotcha, extract_gotcha, noverbatim_correction=True, vendor_correction=True, full_knows=True, seeded_blind=True):
    """full knows everything, seeded all but its 3 probes, empty nothing; vendors and controls
    know identifier, decision and correction probes, and gotcha probes as told."""
    def right(a, p):
        if a == 'full':
            return full_knows
        if a == 'empty':
            return False
        if a == 'seeded':
            return p['id'] not in sp if seeded_blind else True
        if p['kind'] == 'continuation':
            return a.startswith('tail-')
        if p['sub'] == 'gotcha':
            return extract_gotcha if a.startswith(('extract-', 'tail-')) else vendor_gotcha
        if p['sub'] == 'correction' and a == 'claude-noverbatim':
            return noverbatim_correction
        if p['sub'] == 'correction' and a in X.VENDORS:
            return vendor_correction
        return True
    return right


answer_all(t, world(True, False, noverbatim_correction=False), pool_only=True)
p1 = X.read(os.path.join(t, 'pool-01.json'))
batch = X.load(os.path.join(t, 'pool-01.json'))
good_v = {i['item']: i['key'] in i['answer'] for i in batch}
checks['score refused before grading'] = refused(X.cmd_score, t)
checks['grader reply with 0/1 verdicts refused'] = reply(json.dumps({k: 1 for k in good_v}), X.cmd_verdicts, t, '01', None) != 0
checks['grader reply with a text verdict refused'] = reply(json.dumps(dict(good_v, **{batch[0]['item']: 'true'})), X.cmd_verdicts, t, '01', None) != 0
checks['grader reply missing an item refused'] = reply(json.dumps({k: v for k, v in list(good_v.items())[1:]}), X.cmd_verdicts, t, '01', None) != 0
X.write(os.path.join(t, 'pool-01.json'), p1.replace('UNKNOWN', 'edited', 1))
checks['a pool batch edited after building is refused'] = refused(X.cmd_prompt_grader, t, '01', PROMPTS) and reply(json.dumps(good_v), X.cmd_verdicts, t, '01', None) != 0
X.write(os.path.join(t, 'pool-01.json'), p1)
checks['grader reply covering its batch accepted'] = reply(json.dumps(good_v), X.cmd_verdicts, t, '01', None) == 0
st0 = X.load(os.path.join(t, 'state.json'))
X.dump({k: v for k, v in st0.items() if k != 'verdicts'}, os.path.join(t, 'state.json'))      # as if the step died before recording
reply(json.dumps({k: True for k in good_v}), X.cmd_verdicts, t, '01', None)
checks['verdicts written by a run that died are kept, not re-graded'] = X.load(os.path.join(t, 'verdicts-01.json')) == good_v and '01' in X.state(t)['verdicts']
X.dump({k: v for k, v in st0.items() if k != 'verdicts'}, os.path.join(t, 'state.json'))
X.write(os.path.join(t, 'verdicts-01.json'), '{"x": "true"}')                                   # a half-written leftover
reply(json.dumps(good_v), X.cmd_verdicts, t, '01', None)
checks['a leftover verdict file of the wrong shape is replaced by the reply'] = X.load(os.path.join(t, 'verdicts-01.json')) == good_v
checks['a batch is graded once'] = reply(json.dumps({k: True for k in good_v}), X.cmd_verdicts, t, '01', None) != 0 and X.load(os.path.join(t, 'verdicts-01.json')) == good_v
res, npool = grade(t)
checks['pool holds 20 graded probes x 18 arms x 3 runs'] = npool == 20 * 18 * 3
checks['pool is cut into batches of 150'] = os.path.exists(os.path.join(t, 'pool-08.json')) and not os.path.exists(os.path.join(t, 'pool-09.json')) and len(batch) == 150
checks['the pool is built once'] = refused(X.cmd_pool, t) and X.read(os.path.join(t, 'pool-01.json')) == p1
checks['no answer is taken after the pool'] = reply(json.dumps(full_answers), X.cmd_answers, t, None, os.path.join(t, 'answers', 'full', 'run-1.json')) != 0
checks['2 of 3 readers pass a probe'] = res['arms']['full']['later'] == 16 and res['arms']['empty']['later'] == 0
checks['late probes are left out of later_not_late'] = res['arms']['full']['later_not_late'] == 14
checks['seeded fails its 3 probes, full passes them'] = res['h1'] == {'seeded_failed': 3, 'full_passed': 3}
checks['sub-kind scores'] = res['arms']['claude']['gotcha'] == 4 and res['arms']['extract-claude']['gotcha'] == 0 and res['arms']['claude-noverbatim']['correction'] == 0
checks['continuation scored apart'] = res['arms']['tail-claude']['continuation'] == 8 and res['arms']['claude']['continuation'] == 0
v1 = X.read(os.path.join(t, 'verdicts-01.json'))
X.write(os.path.join(t, 'verdicts-01.json'), v1.replace('false', 'true', 1))
checks['verdicts edited after grading are refused by score'] = refused(X.cmd_score, t)
X.write(os.path.join(t, 'verdicts-01.json'), v1)
pm = X.read(os.path.join(t, 'pool-map.json'))
X.write(os.path.join(t, 'pool-map.json'), pm.replace('"arm": "full"', '"arm": "empty"', 1))
checks['a pool map edited after building is refused by score'] = refused(X.cmd_score, t)
X.write(os.path.join(t, 'pool-map.json'), pm)
run1 = os.path.join(t, 'answers', 'full', 'run-1.json')
keep = X.read(run1)
seeded1 = os.path.join(t, 'answers', 'seeded', 'run-2.json')
keep_s = X.read(seeded1)
X.write(seeded1, json.dumps({k: 'UNKNOWN' for k in json.loads(keep_s)}))
checks['an answer edited after the pool is refused by score'] = refused(X.cmd_score, t)
X.write(seeded1, keep_s)
checks['score accepts the untouched run'] = not refused(X.cmd_score, t)
X.write(run1, json.dumps({k: x for k, x in json.loads(keep).items() if k != 'Q20'}))
unpool(t)
checks['an answer file lacking a probe is refused, not pooled'] = refused(X.cmd_pool, t)
X.write(run1, json.dumps({k: 'UNKNOWN' for k in json.loads(keep)}))
X.write(os.path.join(t, 'pool-99.json'), '[]')      # left by a pool attempt that died
checks['1 of 3 readers does not pass a probe'] = judge(t)[0]['arms']['full']['later'] == 0
checks['a batch left by a dead pool attempt is removed'] = not os.path.exists(os.path.join(t, 'pool-99.json'))
X.write(run1, keep)
unpool(t)


def run_six(worlds, second=None, draw=None, failed=''):
    run = os.path.join(tmp, 'six')
    shutil.rmtree(run, ignore_errors=True)
    out = []
    for k, w in enumerate(worlds, 1):
        d = os.path.join(run, f't{k}')
        shutil.copytree(t, d, ignore=shutil.ignore_patterns('answers', 'answers2'))
        st = X.load(os.path.join(d, 'state.json'))
        st['source'] = f's{k}.jsonl'
        X.dump(st, os.path.join(d, 'state.json'))
        out.append(answer_all(d, w, (second or w) if k == 1 else None))
    X.dump(draw or {'subjects': [f's{k}.jsonl' for k in range(1, 7)], 'replacements': ['s7.jsonl']}, os.path.join(run, 'draw.json'))
    if failed:
        X.write(os.path.join(run, 'scan-failed.tsv'), failed)
    art = os.path.join(run, 'artifact.json')
    quiet(X.cmd_decide, run, art)
    return X.load(art), X.read(art), out


up, down, tie = world(True, False, False), world(False, True), world(True, True)
art, raw, per = run_six([up] * 6, second=lambda a, p: a == 'full')
checks['H1 holds, H2 holds, H3 (a)'] = (art['H1'], art['H2'], art['H3'][0]) == ('holds', 'holds', 'a')
checks['artifact carries no probe or transcript text'] = not any(x in raw for x in ('src/mod', 'what about', 'filler', '.jsonl'))
checks['the second reader is pooled on transcript 1'] = per[0][1] == 20 * 18 * 4 and per[1][1] == 20 * 18 * 3
sr = art['second_reader'][0]
checks['the second reader passes on its single run'] = sr['full']['later'] == 16 and sr['claude']['later'] == 0 and len(art['second_reader']) == 1
checks['what happened to each analysis section is reported'] = art['analysis'] == [['closed', 'absent']] * 6
checks['no replacement reported when the draw was used'] = art['transcripts_replaced'] == 0
rest = [f's{k}.jsonl' for k in range(2, 7)]
art = run_six([up] * 6, draw={'subjects': ['gone.jsonl'] + rest, 'replacements': ['s1.jsonl', 'later.jsonl']}, failed='gone.jsonl\n')[0]
checks['a replaced transcript is counted'] = art['transcripts_replaced'] == 1 and art['secret_scan_failures'] == 1
six = os.path.join(tmp, 'six')
decide_refused = lambda: refused(X.cmd_decide, six, os.path.join(six, 'a.json'))
X.dump({'subjects': ['gone.jsonl'] + rest, 'replacements': ['later.jsonl', 's1.jsonl']}, os.path.join(six, 'draw.json'))
checks['a replacement taken out of draw order is refused'] = decide_refused()
X.write(os.path.join(six, 'scan-failed.tsv'), 'gone.jsonl\nlater.jsonl\n')
checks['a second replacement is accepted when the first failed the scan too'] = not decide_refused()
X.dump({'subjects': ['gone.jsonl'] + rest, 'replacements': ['s1.jsonl', 'later.jsonl']}, os.path.join(six, 'draw.json'))
X.write(os.path.join(six, 'scan-failed.tsv'), 'gone.jsonl\ns3.jsonl\n')
checks['a transcript that failed the scan but was used is refused'] = decide_refused()
os.remove(os.path.join(six, 'scan-failed.tsv'))
checks['a replacement with no recorded scan failure is refused'] = decide_refused()
X.dump({'subjects': [f's{k}.jsonl' for k in range(1, 7)], 'replacements': []}, os.path.join(six, 'draw.json'))
st = X.load(os.path.join(six, 't3', 'state.json'))
X.dump(dict(st, source='s2.jsonl'), os.path.join(six, 't3', 'state.json'))
checks['the same transcript used twice is refused'] = refused(X.cmd_decide, six, os.path.join(six, 'a.json'))
X.dump(st, os.path.join(six, 't3', 'state.json'))
checks['the draw as drawn is accepted'] = not refused(X.cmd_decide, six, os.path.join(six, 'a.json'))
X.dump({'subjects': ['gone.jsonl'] + rest, 'replacements': ['s2.jsonl', 's1.jsonl']}, os.path.join(six, 'draw.json'))
checks['a transcript outside the draw is refused'] = refused(X.cmd_decide, six, os.path.join(six, 'a.json'))
shutil.rmtree(os.path.join(tmp, 'six', 't1', 'answers2'))
checks['a second reader removed after the pool is refused by score'] = refused(X.cmd_score, os.path.join(tmp, 'six', 't1'))
unpool(os.path.join(tmp, 'six', 't1'))
checks['transcript 1 is not pooled without the second reader'] = refused(X.cmd_pool, os.path.join(tmp, 'six', 't1'))
t2 = os.path.join(tmp, 'six', 't2')
open(os.path.join(t2, 'STOP'), 'w').write('')
quiet(X.cmd_decide, six, os.path.join(six, 'stopped.json'))
stopped = X.load(os.path.join(six, 'stopped.json'))
checks['a stopped transcript makes the decision inconclusive, nothing read'] = stopped['H1'] == 'inconclusive' and stopped['stopped_transcripts'] == 1 and 'arms' not in stopped and stopped['H2'].startswith('not read')
checks['a stopped transcript refuses every command'] = all(refused(f, *a) for f, a in (
    (X.cmd_score, (t2,)), (X.cmd_prompt_reader, (t2, 'full', PROMPTS)), (X.cmd_prompt_grader, (t2, '01', PROMPTS)),
    (X.cmd_render, (src, t2)), (X.cmd_has, (t2, 'pool')))) \
    and reply(json.dumps(good_v), X.cmd_verdicts, t2, '02', None) != 0
checks['H2 holds on 5 of 6'] = run_six([up] * 5 + [down])[0]['H2'] == 'holds'
checks['H2 inconclusive on 4 of 6'] = run_six([up] * 4 + [down] * 2)[0]['H2'] == 'inconclusive'
checks['H2 fails on 5 of 6 the other way'] = run_six([down] * 5 + [up])[0]['H2'] == 'fails'
checks['a tie counts for neither side'] = run_six([up] * 4 + [tie] * 2)[0]['H2'] == 'inconclusive'
checks['H2 does not count correction probes'] = run_six([world(True, False, vendor_correction=False)] * 6)[0]['H2'] == 'holds'
checks['H3 (c) when the arms are level'] = run_six([tie] * 6)[0]['H3'][0] == 'c'
art = run_six([up] * 4 + [world(True, False, seeded_blind=False)] * 2)[0]
checks['H1 inconclusive on 4 of 6, nothing else read'] = art['H1'] == 'inconclusive' and art['H2'].startswith('not read') and 'arms' not in art
checks['H1 inconclusive when full cannot answer the seeded probes'] = run_six([up] * 4 + [world(True, False, full_knows=False)] * 2)[0]['H1'] == 'inconclusive'

h = lambda f, p: {'seeded_failed': f, 'full_passed': p}
checks['H1 needs seeded to fail 2 of 3'] = X.decide_h1([h(1, 3)] * 6)[0] == 'inconclusive' and X.decide_h1([h(2, 3)] * 6)[0] == 'holds'
checks['H1 needs full to pass 2 of 3'] = X.decide_h1([h(3, 1)] * 6)[0] == 'inconclusive' and X.decide_h1([h(3, 2)] * 5 + [h(3, 0)])[0] == 'holds'


def T(cl, nv, corr=0, ident=0):
    """One transcript's scores: claude and noverbatim margins over their extract controls on
    later probes; corr and ident are claude's part of that margin in those sub-kinds."""
    base = {'later': 8, 'correction': 2, 'identifier': 2}
    return {'claude': {'later': 8 + cl, 'correction': 2 + corr, 'identifier': 2 + ident}, 'extract-claude': base,
            'claude-noverbatim': dict(base, later=8 + nv), 'extract-claude-noverbatim': base}


checks['H3 (a) when the gap is in identifier probes alone'] = X.decide_h3([T(2, 0, ident=2)] * 6)[0][0] == 'a'
checks['H3 (a) needs 5 of 6'] = X.decide_h3([T(2, 0, corr=2)] * 4 + [T(0, 0)] * 2)[0][0] == 'c'
checks['H3 (a) needs a positive summed gap'] = X.decide_h3([T(1, 0)] * 5 + [T(0, 6)])[0][0] == 'c'
checks['H3 (c) when the gap is not in correction or identifier'] = X.decide_h3([T(2, 0)] * 6)[0][0] == 'c'
checks['H3 (b) when noverbatim is ahead in 3 and within 1 probe'] = X.decide_h3([T(0, 1)] * 3 + [T(0, 0)] * 3)[0][0] == 'b'
checks['H3 (b) needs noverbatim ahead in 3'] = X.decide_h3([T(0, 1)] * 2 + [T(0, 0)] * 4)[0][0] == 'c'
checks['H3 (c) when noverbatim is ahead by more than 1 probe'] = X.decide_h3([T(0, 4)] * 6)[0][0] == 'c'

# ---- draw -----------------------------------------------------------------------------------
pool_dir, run = os.path.join(tmp, 'pool'), os.path.join(tmp, 'drawn')
os.makedirs(pool_dir)
for name in list('abcdefg') + ['compacted', 'new']:
    transcript(os.path.join(pool_dir, name + '.jsonl'), 800, [{'type': 'system', 'subtype': 'compact_boundary'}] if name == 'compacted' else None)
transcript(os.path.join(pool_dir, 'small.jsonl'), 500)        # about 31k tokens: under the band
old = time.time() - 30 * 86400
for f in os.listdir(pool_dir):
    if f != 'new.jsonl':
        os.utime(os.path.join(pool_dir, f), (old, old))
yesterday = time.strftime('%Y-%m-%d', time.localtime(time.time() - 86400))
quiet(X.cmd_draw, pool_dir, yesterday, run)
drawn = X.load(os.path.join(run, 'draw.json'))
checks['draw pool leaves out small, compacted and too-new transcripts'] = X.load(os.path.join(run, 'pool.json'))['eligible'] == [x + '.jsonl' for x in 'abcdefg']
for wrong in ('g.jsonl', ['g'], ['G.jsonl'], [os.path.join(pool_dir, 'g.jsonl')], [7]):
    X.dump(wrong, os.path.join(run, 'exclude.json'))
    checks[f'a malformed exclude list is refused: {wrong!r}'[:60]] = refused(X.cmd_draw, pool_dir, yesterday, run)
X.dump(['g.jsonl'], os.path.join(run, 'exclude.json'))
quiet(X.cmd_draw, pool_dir, yesterday, run)
checks['a pilot transcript is left out of the pool'] = X.load(os.path.join(run, 'pool.json'))['eligible'] == [x + '.jsonl' for x in 'abcdef']
os.remove(os.path.join(run, 'exclude.json'))
quiet(X.cmd_draw, pool_dir, yesterday, run)
checks['6 drawn, 1 replacement'] = len(drawn['subjects']) == 6 and len(drawn['replacements']) == 1
quiet(X.cmd_draw, pool_dir, yesterday, run)
checks['the draw repeats'] = X.load(os.path.join(run, 'draw.json')) == drawn
os.remove(os.path.join(pool_dir, 'a.jsonl'))
os.remove(os.path.join(pool_dir, 'b.jsonl'))
os.remove(os.path.join(pool_dir, 'c.jsonl'))
checks['fewer than 6 eligible refused'] = refused(X.cmd_draw, pool_dir, '2099-01-01', run)

shutil.rmtree(tmp)
bad = [k for k, ok in checks.items() if not ok]
for k in checks:
    print(('FAIL ' if k in bad else 'ok   ') + k)
sys.exit(1 if bad else 0)
