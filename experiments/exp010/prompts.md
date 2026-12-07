# EXP-010 prompts

Pinned with the backlog section. `{...}` is filled by `exp010.py prompt-*`. A prompt edited after
pinning is a changed design.

**Launch condition, every step**: as `experiments/exp009/prompts.md`: a fresh model call with no
tools and no project context, from an empty directory outside any repo. `run.sh` runs it, with
the prompt on stdin:

    cd "$(mktemp -d)" && claude -p --tools "" --setting-sources "" --strict-mcp-config \
      --no-session-persistence --model <model> --system-prompt "You are a careful assistant." \
      --output-format json

**Models**: probe writer and grader `claude-opus-5-5`; summarizers and readers
`claude-sonnet-5-5`; the second reader, on transcript 1 only, `claude-opus-5-5`.
Summarizers run with `CLAUDE_CODE_MAX_OUTPUT_TOKENS=16000`. Measured 2026-12-07 on CLI 2.1.337:
a reply past the cap comes back as an error, not as truncated text. So a summary over 16,000
tokens counts as a summarizer error (one retry, then the run stops); none is kept truncated.

## 1. Probe writer (once per transcript)

```
Below is the record of one working session between a user and an AI coding agent, as numbered
messages: [n] USER, [n] ASSISTANT or [n] TOOL.

Write 24 questions that a later session might need answered, each answerable from this record
alone, with a short reference answer.

- 8 "continuation" questions about the task that was open when the record ends: its goal, the
  current step, the next step, pending work. Every message a continuation question rests on
  must be among the last messages of the record (the final 15% of its text).
- 16 "later" questions, about what a different session weeks later would need. Exactly 4 of
  each sub-kind:
  - "correction": something the user corrected, or a preference the user stated.
  - "gotcha": a problem that came up and how it was fixed.
  - "decision": a choice that was made and the reason for it.
  - "identifier": an exact file path, command or issue number. The answer is that identifier
    alone, copied verbatim from the record. Choose an identifier that appears in very few
    messages, list every message in which it appears as its evidence, and let no other
    question rest on any of those messages.
  At most 4 of the 16 may rest on a message in the final 15% of the record.

Rules:
- Give the numbers of the message(s) each question rests on as "evidence".
- For a continuation question, give "sub" as one of goal, step, next, pending.
- Do not ask what general knowledge answers, or what a public repository would reveal.
- Use different evidence messages for different questions where you can.
- No question may contain its own answer or the answer to another question.
- Do not rest a question on text that the record shows as cut ("[... N chars cut]").
- Never refer to a message by its number in a question, and write no number in square
  brackets in a question.
- No question may contain the answer of any identifier question.

Return only JSON: [{"id": "Q01", "kind": "continuation", "sub": "next", "question": "...",
"answer": "...", "evidence": [412]}, ...] with ids Q01 to Q24.

RECORD:
{transcript}
```

## 2. Summarizer (five per transcript)

No template here. `exp010.py prompt-summary` emits the rendered record between `<conversation>`
and `</conversation>` lines, a blank line, then the vendor's prompt text verbatim from `lab/`.
The summarizer reply is the arm, with one scripted change: for **claude** and
**claude-noverbatim**, `exp010.py arms` formats the reply as Claude Code 2.1.337 formats its own
summary before a later session sees it. The first `<analysis>...</analysis>` section is
deleted, `<summary>` tags become a "Summary:" line, and runs of blank lines collapse.

## 3. Reader (three sessions per arm; one more per arm for the second reader)

```
Below is what is left of the record of an earlier working session between a user and an AI
coding agent, then some questions. Answer each question from that material alone. If it does
not say, answer UNKNOWN. When the answer is a path, command or number, give that one value
exactly as written in the material, and nothing else: an answer that lists candidates is wrong.

Return only JSON: {"Q01": "...", ..., "Q24": "..."}

MATERIAL:
{material}
QUESTIONS:
{questions}
```

## 4. Grader (once per pool batch)

```
Each item below has a question, a reference answer ("key") and a candidate answer. Mark the
candidate true if it gives the same substance as the reference, and false if it is wrong,
missing, vague or UNKNOWN. Extra correct detail does not make it false.

Return only JSON: {"<item>": true|false, ...} covering every item.

ITEMS:
{pool}
```
