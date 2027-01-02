# StudyLab protocol

The reference for everything a tutor exchanges with the app: lesson JSON, the CLI, events, state, and
the HTTP API. **The tutor writes lessons; the app displays them, grades them, and logs everything.** The
contract is files plus `./labctl`. The app never calls an LLM and doesn't need the tutor to be running.
How to *teach* with this is in `teacher/` (start at `AGENTS.md`).

```
tutor ──./labctl push──▶ lessons/<id>.json ──(app polls every 2s)──▶ banner "New lesson from your tutor"
tutor ◀─./labctl report / mastery / next── events.ndjson + state.json ◀── answers, code runs
tutor ◀─./labctl outbox── outbox/*.json ◀── "Ask tutor", "Ask for something", "Harder/Easier"
```

Run every command from the repo root. `./labctl` and `./start` find a Python 3.10+ (override with
`STUDYLAB_PYTHON`).

## Course folder

Each course is a folder under `~/.studylab/courses/<name>/` (`STUDYLAB_HOME` moves `~/.studylab`).
The active course is in `~/.studylab/current`, or `STUDYLAB_COURSE`, or `./labctl --course <name>`.
`STUDYLAB_DATA=<dir>` points straight at one course folder (tests use this).

| Path | Owner | What |
|---|---|---|
| `course.json` | `labctl init` | `name`, `title`, `subject`. The app shows the title. |
| `lessons/<id>.json` | tutor via `labctl push`; packs via `labctl pack install` | Every lesson. Pack lessons carry `source.pack`. Lessons stay after they're finished. |
| `tracks.json` | `labctl pack install` | Tracks that came with packs. |
| `learner/profile.json` | tutor (`teacher/01-onboard.md`) | Who the learner is. Template: `teacher/templates/profile.json`. |
| `learner/mistakes.md` | tutor (`teacher/05-adapt.md`) | The learner's recurring mistakes to avoid: `watching` / `fixed`. Template: `teacher/templates/mistakes.md`. |
| `plan/target.md` | tutor (`teacher/01-onboard.md`), created by `init` | Goal, areas with the depth the learner chose, not now, done when, re-check. `next` stays on `onboard` while its first line is the `<!-- draft:` marker. |
| `learner/notes.md` | tutor, created by `init` | What the tutor has noticed about the learner, dated, ~10 lines max. |
| `plan/curriculum.json` | tutor (`teacher/03-plan.md`) | Tracks (= areas, each with the learner's chosen `depth` in plain words), concepts with prerequisites, optional `depth_note`, and status. Template: `teacher/templates/curriculum.json`. Its `tracks` are app tracks too. |
| `plan/exam.json`, `plan/exam.md` | tutor (`teacher/09-exam.md`) | For an exam: sections, marks, time and sources; and what it really takes, in words. |
| `bank/*.json` | `labctl bank add` | Past and practice questions, and speed drills. Format: `teacher/templates/bank.json`, `drills-arithmetic.json`. `missing`: steps a question needs that no skill covers yet; it stays closed until `labctl tree --apply` settles them. |
| `papers/`, `books/` | `labctl bank fetch`, with `--book` for books | Downloaded papers and books, and `index.json` with their links. Never shared. |
| `pictures/` | `labctl picture` | Pictures the lessons show, and `index.json` with where each came from. The page only shows pictures from here. |
| `plan/outlines.md` | tutor (`teacher/03-plan.md`, `04-author.md` §1) | The list of parts for the current lesson and the next two. Plain notes; the app doesn't read it. |
| `plan/journal.md` | `labctl journal` | One line per tutor decision. |
| `events.ndjson` | app, server, labctl | Append-only activity log. Never edit. |
| `state.json` | app | Learner progress, SRS, fumbles. **Read-only for the tutor.** |
| `outbox/*.json` | app | Messages from the learner. `labctl outbox --done` moves them to `outbox/done/`. |

A track exists if it is in `tracks.json`, in `plan/curriculum.json`, or created by a lesson's `track_meta`.

## Lesson schema

Tutors write lessons in Markdown (`teacher/lesson-format.md`); `validate` and `push` turn the file into this JSON (`app/labmd.py`). JSON files work too.

A lesson is one JSON object. **Bold** fields are required.

| Field | Type | Notes |
|---|---|---|
| **`id`** | string | `^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$`. Becomes `lessons/<id>.json`. Suggest `<track><n>`, e.g. `PY3`. |
| **`track`** | string | A track id from `plan/curriculum.json` (or any new id together with `track_meta`). |
| **`title`** | string | Short. |
| **`brief`** | string | Markdown. The renderer supports `##`/`###` headings, paragraphs, `-` and `1.` lists, fenced code blocks, `` `code` ``, `**bold**` and `*italic*`. No tables, links, or images. **Label every code block** (see below). |
| `subtitle` | string | One line under the title. Inline markdown. |
| `order` | number | Position within the track (floats allowed: `2.5` sits between lessons 2 and 3). |
| `minutes` | number | Optional and not shown to the learner. Leave it out. |
| `quiz` | array | Question objects (below). A lesson needs ≥1 question or ≥1 challenge. Aim for 5–8 questions. |
| `challenges` | array | Challenge objects (below). Aim for 1–2. |
| `track_meta` | object | `{"name": "Articulation", "color": "#38bdf8", "blurb": "optional"}`. Creates the track if `track` is unknown. `color` must be `#rgb` or `#rrggbb`. |
| `explain_prompt` | string | No longer used; ignored. |
| `concepts` | string[] | Curriculum concept ids this lesson teaches. Also allowed on parts, questions and challenges; the most specific tag wins. Drives `labctl mastery`. Unknown ids are warnings. |
| `role` | string | `lesson` (default), `diagnostic` (placement check: no review, no pass/fail), `review` (reinforcement or an answer to a question), `workshop` (flat: its `challenges` are the steps of one thing that grows; see "Workshop" below). |
| `schema_version` | number | `1`. |
| `source` | object | `{"generated_by": "<your harness>", "created_at": "<ISO-8601 UTC>", "reason": "<why this lesson, why now, in one line>"}`. Bump `created_at` on `--replace` to re-show the banner. |

**Code block labels.** The page draws code and output differently, so say which one a block is:

| Label | For | How it looks |
|---|---|---|
| ` ```python ` | code the learner reads or types | light box |
| ` ```output ` | exactly what a program prints | dark screen, "On screen". In a challenge prompt: "Your program must print exactly this" |
| ` ```error ` | an error message | dark screen, red text |
| ` ```text ` | anything else (a request, a file) | light box |

In a challenge prompt, use `output` only when the tests want exactly that text. An unlabelled block still works: after a line like
"It prints:" it's shown as output, otherwise as code. `validate` warns about it.

### Quiz question

All question types: **`id`** (unique across **all** lessons, e.g. `A2D-q1`), **`type`**, **`prompt`**
(markdown), `explanation` (shown after answering; strongly recommended).

| `type` | Extra fields | Grading |
|---|---|---|
| `number` | **`answer`**: `12.5`, `"3/8"`, `"40%"`; `tolerance` | equal as a number (`0.375` = `3/8`; for `"40%"`, `40` or `40%`, not `0.4`) |
| `multi` | **`options`**; **`answer`**: list of every right index | all of them and no others |
| `mcq` | **`options`**: 2–6 strings; **`answer`**: 0-based int index | exact index |
| `short` | **`accept`**: non-empty list of strings | normalised exact match against any `accept` entry |
| `predict` | **`accept`**; `code`: snippet shown in a code block | same as `short` |

Normalisation for `short`/`predict`: lower-case, trim, collapse whitespace, strip surrounding quotes
or backticks, strip trailing `.?!`. So `accept: ["await"]` matches `Await.` but not `the await keyword`.
List every reasonable spelling. For `predict`, say how to format the output (e.g. "words separated by
spaces"), and run the snippet yourself to confirm the answer.

### Code challenge

| Field | Type | Notes |
|---|---|---|
| **`id`** | string | Unique across all lessons, e.g. `A2D-c1`. |
| **`title`** | string | |
| **`prompt`** | string | Markdown. State the exact function signature and the behaviour being tested. |
| **`template`** | string | Starter code shown in the editor. **Must fail the tests.** |
| `output` / `cases` / `must_use` | | The easy way to check a program that prints: see "Simple checks" below. One of `output`, `cases` or `tests` is required. |
| `tests` | string | For anything else, e.g. a function they define. Hidden. Appended after the learner's code and run as one file. Must `print("TESTS PASSED")` at the end when everything passes. Never sent to the browser. |
| `solution` | string | Complete code that passes. **Required by `push`.** Never sent to the browser. |
| `kind` | `"fill"` \| `"fix"` \| `"write"` | Badge only. Default `write`. |
| `repeat` | bool | Optional. This one only does the same thing once more: optional for the learner after two exercises of the part passed on the first run without a hint. |
| `hints` | string[] | Revealed on demand; opening them logs `hint_opened`. |
| `stdin` | string | Optional. What the program's `input()` reads during the tests (lines separated by `\n`). Without it, `input()` gets nothing and raises `EOFError`. |
| `timeout` | number | Seconds, max 10. Default 5. |

**Workshop** (`"role": "workshop"`, guide: `teacher/06-workshop.md`). Flat, one lesson. Differences for its `challenges`:

| Field | Notes |
|---|---|
| `template` | Required on the first code step. Left out on later ones: the page opens with the learner's own program from the step before, and `validate` checks that the step before's `solution` doesn't pass yet. |
| `alone` | `true`: no help. The last step (before an `own` one) must have it, and one of them needs two or more `concepts`. |
| `"kind": "own"` | Needs no check. Right if it was changed and runs. |
| `"kind": "text"` | Written work, no code. **`look_for`**: 2+ strings the learner ticks. `model`: markdown, shown after they send theirs. `minutes`: number. Sent as a `work` event: `text`, `ticked` (positions), `seconds`. |

Steps open in order. After 5 runs without passing, `/api/run` also returns `way` (the step's solution). Using it logs `hint_opened` with `way: true`. The last step logs `lesson_finished`.

**Simple checks.** For a program that prints, say what it must print; the app makes the hidden tests, the friendly messages and the
"must print exactly this" screen in the prompt. Don't repeat the output in the prompt.

```json
{"id": "PY4-p4-c1", "kind": "write", "title": "One year older", "prompt": "Read an age and print the age next year.",
 "template": "# write your code here\n", "solution": "age = int(input())\nprint(age + 1)\n",
 "cases": [{"stdin": "7", "output": "8"}, {"stdin": "20", "output": "21"}],
 "hints": ["What does input() give you: text or a number?", "Put int( ) around input()."]}
```

- `output`: the exact text, lines separated by `\n`. Use it when there's only one right answer to show (`print("Hello")`).
- `cases`: the program must pass all of them; the learner sees the first. **Use two or more, so typing the answer in doesn't pass.**
  `stdin` is what the person types (one line per `input()`). For a program with a given value, change it in the later cases:
  `[{"output": "Hi Ada!"}, {"set": {"name": "Leo"}, "output": "Hi Leo!"}]` runs it again with `name = "Leo"`.
- `must_use`: pieces that must be in the code, like `["int("]` or `["+"]`. Only when the output alone can't tell. Spaces, comments and the
  kind of quote don't matter. Leave room for other good solutions.
- The message in `input("Age? ")` isn't part of the checked output.

How the runner works: `learner_code + "\n\n" + tests` is written to a temp file and run with
the runner Python (3.10+, `-I -u`) in a fresh process group. It's killed at `timeout`. **Passed** means exit code 0
and `TESTS PASSED` in stdout. Use stdlib only. Prefix test-only names with `_` to avoid clashing with
learner code, and use assertion messages that teach (`f"expected ~1s, got {_dt:.2f}s"`). The last
stderr line becomes the `error` in events, so make it informative.

### Validation rules (what `labctl validate` checks)

- JSON object; required fields present with the right types; no unknown quiz `type` or challenge `kind`.
- `mcq.answer` is an int within `options`; `short`/`predict` have a non-empty `accept` list.
- Question and challenge ids are unique within the lesson **and** across every other loaded lesson
  (content + inbox; a lesson with the same `id` is treated as the one being replaced).
- `track` exists in the course's `tracks.json`, `plan/curriculum.json`, or another lesson's `track_meta`, or this lesson has `track_meta`.
- `tests` contains `TESTS PASSED`; `timeout` is in (0, 10].
- **Runs code:** template + tests must **fail**; solution + tests must **pass**.
- A missing `solution` is a warning for `validate` and an error for `validate --strict` and `push`.
- Unknown top-level keys are warnings (ignored by the app).
- Pass mark: 0.7 for a flat lesson, 0.8 for each part and the synthesis, unless `passMark` is set. Pass = `ceil(total × passMark)`.

## Parts modules (Module → Intro → Parts → Synthesis)

A long module can be split into an optional **intro**, an ordered list of **parts** (each a short
brief + quiz + optional challenges), and a required **synthesis** that tests everything together.
A lesson with a `parts` array is a parts module; without one it is a flat lesson and works exactly as
above. The number of parts is free: 2 or 12 both work.

In a parts module the top level keeps `id`, `track`, `title`, `subtitle`, `order`,
`explain_prompt`, `track_meta`, `source`, and an optional `passMark`. It must **not** have top-level
`brief`, `quiz`, or `challenges`; that content goes in the parts.

| Object | Field | Type | Notes |
|---|---|---|---|
| `intro` (optional) | **`title`**, **`brief`** | string | The "why this module" page. Markdown brief. |
| | `subtitle` | string | |
| | `goals` | string[] | Shown as "What you'll learn". Warning if missing. No quiz or challenges. |
| `parts[]` | **`id`** | string | Same id rules as a lesson. Unique within the lesson and across lessons. |
| | **`title`**, **`brief`** | string | |
| | **`quiz`** | array | ≥1 question. 3–8 accepted (warning outside that range). With 4 questions, set `passMark` to 0.75 so one miss still passes (a warning says so if you don't). |
| | `challenges` | array | Optional, same shape as flat challenges. Once a part has code, 6–10 small ones, easy to harder. |
| | (in `brief`) `?? question` | line | A stop: the question shows with a button, and everything after it appears once the learner has guessed. New parts need at least one. |
| | `map` | list | Optional. What this part adds to the learner's map: `[{"kind": "Comparisons", "name": "`>=`", "takes": "two numbers or two texts", "gives": "True or False"}]`. New rows are shown under the brief with the older rows of the same `kind`, whose answers are covered until they've remembered them. The whole map is on **My words**. |
| | `trap` | object | Optional. The one mistake people really make here: `{"wrong": "code", "why": "one plain sentence", "right": "code"}`. Shown side by side under the brief, and collected on the **My words** page. |
| | `examples` | array | Optional. `[{"ask", "steps": [two or more lines]}]`: worked examples, revealed one line at a time; the next one on request. |
| | `drill` | string | Optional. A drill id from the bank, offered when the part is passed until one round is quick that day. |
| | `check`, `ask` | bool, number | Optional. A skill check: `ask` questions per round, least-asked first, spread over the steps. Its questions need `step` (a part id) and `seconds`. Passed with a median right answer within 1.5× `seconds` = solid. |
| | (lesson) `skills` | array | Optional. `[{"id", "title", "can", "uses"}]`: groups the parts by their first concept, in order. |
| | `words` | array | Optional. `[{"word": "operator", "means": "a sign that does a job, like `+`"}]`. Shown in a box under the brief; listed by `labctl words`. Optional `also`: other answers to accept when they type it (`["text"]`). Optional `later` (what the simple version leaves out) and `later_in` (the concept that goes deeper) are notes for the tutor: `next --json` returns them as `already_met` when that concept is up. |
| | `order` | number | Sort key; defaults to array position. Decimals are fine: `3.5` adds a part between 3 and 4. |
| | `subtitle` | string | |
| | `passMark` | number | Fraction in (0, 1]. Default 0.8. Pass = `ceil(total × passMark)`. |
| | `planned` | boolean | `true` = listed but not written yet: give only `id` and `title` (and `subtitle`, `order`, `concepts`). It shows as "Your tutor is preparing this part", stays locked, and keeps the synthesis locked. `synthesis` may be left out while any part is planned. |
| | `connects` | string[] | Free-text labels shown as "Connects to" chips, e.g. `"C1 — lost ack after a successful write"`. |
| `synthesis` (required) | `quiz`, `challenges` | arrays | Needs ≥1 question or challenge. 5–20 questions and 1–4 challenges accepted (warnings outside); the teaching limit is smaller, see `teacher/04-author.md` §3. |
| | `title` | string | Default `<module title> — Synthesis`. |
| | `brief`, `subtitle` | string | |
| | `passMark` | number | Default 0.8. |
| | `explain_prompt` | string | No longer used; ignored. |

Every question and challenge id must be unique across the **whole** lesson (all parts and the
synthesis) and across every other lesson. Part ids follow the same rule. A full working example that
passes `validate --strict` is `teacher/templates/example-lesson.md` (also the standard for how a part should read).

### Unlock rules (what the learner sees)

- With an `intro`, the module opens on it the first time. "Start Part 1 →" marks it read (`intro_read`)
  and unlocks Part 1. Without an intro, Part 1 starts open.
- Part N unlocks when Part N−1 is **complete**: its brief is read, its quiz best is ≥ its pass mark, and
  all its challenges pass.
- The synthesis unlocks when every part is complete. Passing it (quiz ≥ pass mark + all challenges)
  finishes the module and logs `synthesis_finished` then `lesson_finished`, the first time only.
- Completed parts can be reopened and retaken; `quizBest` never goes down, and a part stays complete
  once `completedAt` is recorded.

### Validation for parts modules (in addition to the rules above)

- `parts` must be a non-empty array of objects, and `synthesis` is required. A flat lesson must not
  have `synthesis` or `intro`.
- No top-level `brief` / `quiz` / `challenges` alongside `parts`.
- Duplicate part, question, or challenge ids are errors and name both places:
  `duplicate question id 'EX1-p1-q2' at parts[0].quiz[1], parts[1].quiz[1]`.
- Every error has a nested path, e.g. `parts[0].challenges[0] (EX1-p1-c1): template already passes the tests`
  or `synthesis.challenges[0] (EX1-S-c1): 'solution' is required`.
- Code checks run for every challenge in every part and in the synthesis.

### Changing a parts module later (re-scaffolding)

`labctl push --replace` may add, remove, rename, or reorder parts. The app keeps progress for part ids
that no longer exist in `state.json` but ignores it when counting (the report lists those ids as
"State kept for parts no longer in the module"). Spaced review and fumble retry silently skip question
ids that no longer exist. **Keep a part's `id` stable** when you only edit its content, so progress
carries over. A part that was complete stays complete. If you add new parts after the synthesis was
passed, the synthesis shows as "passed earlier, locked" until the new parts are done.

### Converting a flat lesson into a parts module

Pushing a parts version with the same lesson `id` is safe. On first load the app copies the old flat
fields (`briefRead`, `quizBest`, `quizLast`, `quizTotal`, `quizAt`, `challenges`, `explain`,
`explainedAt`, `finishedAt`, `feedback`) into `modules[id].legacy`. It **does not delete** the
originals, and it starts `parts: {}` and `synthesis: {}` at zero. The overview shows
"Previous flat version finished <date>", and the report has a "Previous flat version" line.

## CLI

```
./labctl init <name> [--title T] [--subject S] [--pack DIR]...   # create a course, make it active
./labctl courses | use <name>                                     # list / switch
./labctl open [name] [--browser] [--restart]                      # switch (if named), make sure its app is running, print the URL
./labctl next [--json]                                            # the tutor's next step + playbook
./labctl brief [--json]                                           # start of every session: target, learner, notes, mistakes, decisions, what happened, flags
./labctl status [--json]                                          # snapshot: profile, plan, lessons, outbox, reviews due
./labctl check                                                    # validate profile.json + curriculum.json
./labctl validate <file>... [--strict] [--no-run] | --all         # exit 1 if any file is invalid
./labctl push <file> [--replace]                                  # validate (solution required) + atomic copy to lessons/<id>.json
./labctl picture <link|file> --shows "…" --credit "…"             # keep a picture for a lesson, and print the line that shows it
./labctl edit <lesson_id>                                         # open a lesson as Markdown, to fix it or write its next parts
./labctl parts <lesson_id> <file>                                 # fill in planned parts, add or remove parts, add the synthesis
./labctl inbox                                                    # every lesson: status, progress, origin
./labctl pack list | pack install <dir> [--force] [--trust]       # lesson packs
./labctl report [--since all|<ISO>|24h|7d]                        # markdown activity report
./labctl mastery [--json]                                         # facts per concept, recent units, flags (no verdicts)
./labctl mistakes [--all] [--json]                                # wrong answers + failing runs by concept, since the last adapt
./labctl assess <concept>... --note T [--by tutor|examiner]      # record what a chat check showed
./labctl concept <concept>... --status todo|active|mastered|tested_out|skipped   # set status in the curriculum
./labctl outbox [--done FILE]... [--done-all]                     # learner messages; mark handled
./labctl journal <action> "<why>"                                 # onboard|diagnose|plan|author|workshop|adapt|grade|answer|note
```

`push` refuses to overwrite an existing lesson unless you pass `--replace` (the learner's progress is
kept for ids that still exist). It writes a temp file and renames it, so the app never sees half a file.
Exit codes: 0 ok, 1 invalid or refused, 2 usage error.

**Packs** are folders with `pack.json` (`name`, `title`, `description`), an optional `tracks.json`, and
`lessons/*.json`. `pack install` validates every lesson (running its code) and installs all or nothing.
Packs from outside this repo's `packs/` need `--trust`, because their code runs on this machine.

Sample rejection:

```
  ERROR: quiz[0] (A2D-q1): answer must be an int index 0..3, got 7
  ERROR: ids already used by another lesson: ['A1-q1 (in A1)']
  ERROR: track 'Z' does not exist; known: ['A', 'B', 'C', 'D', 'F']. Add track_meta to create it.
  ERROR: A2D-c1: template already passes the tests; the challenge teaches nothing
✗ push refused: fix the errors above (push requires a passing solution for every challenge)
```

## Report

For parts modules, `labctl inbox` shows progress as `2/5 parts, synthesis locked|open|done`. The report gives
each module a progress line, the intro status, one line per part (status, brief, quiz best/pass/last,
challenges) with that part's misses and code errors, a synthesis block, and an "Older activity" block for
events from the previous flat version or from removed parts. Fumbles show `module / part`.

`labctl report` prints markdown with these sections:

- **Summary**: lessons touched, answers correct/total, code runs/passing, reviews due today, open
  fumbles (each with its question).
- **Lessons**: one block per lesson touched: level/percent, brief read, best quiz vs pass mark,
  challenges passed, quiz runs, every wrong answer with what was given and what was expected,
  each challenge's "passed on run N of M" plus its distinct errors, and feedback signals.
- **Explain-backs**: full text, quoted.
- **Requests for next lesson**: what the learner asked for.
- **Explain-back grades**, **Questions the learner asked** (Ask tutor).
- **Concepts (facts)**: per concept: first try, latest answers, all answers, review misses, code runs.
- **Recent units** (first try, most runs, how it felt) and **Worth a look** (flags). Facts only; the tutor judges (`teacher/05-adapt.md`).
- **Lessons in this course**: every lesson, its status, and whether it came from a pack or the tutor.

Levels are earned, never inflated: 4 steps per lesson = brief read, quiz passed (≥70%, rounded up),
each challenge passed. pct = done/steps; L1 >0%, L2 ≥34%, L3 ≥67%, L4 100%.

## HTTP API (127.0.0.1:8765)

The tutor normally needs only the CLI. The browser uses these endpoints. `labctl open` runs one
server per course and keeps its port in the course's `server.json`; `./start` uses `STUDYLAB_PORT` (default 8765).

Because `/api/run` executes code, the server only answers requests addressed to `127.0.0.1` or `localhost`, refuses any
with another site's `Origin` (`403`), and accepts only `application/json` posts (`415`).

| Method & path | Body / query | Response |
|---|---|---|
| `GET /api/content` | — | `{"course": {...}, "tracks": [...], "modules": [...]}`. Each module has `inbox: true` when the tutor pushed it (false for pack lessons). `tests` and `solution` are stripped at every level. |
| `GET /api/bank` | — | `{"questions": [...], "drills": [...]}`, with answers. `/api/content` has `bank.rev`, which changes when it does. |
| `GET /api/state` | — | `state.json` contents; its revision is in the `ETag` header |
| `POST /api/state` | full state object (must contain `modules`); optional `If-Match: <revision>` | `{"ok": true, "rev": "..."}`. Atomic write. `409` if the state changed since that revision (another tab). |
| `POST /api/run` | `{"challenge_id": "...", "code": "..."}` | `{stdout, stderr, exit_code, elapsed_ms, timed_out, passed, attempt}`. **Logs a `code_run` event server-side.** |
| `POST /api/event` | one event object (not `code_run`) | `{"ok": true, "event": {...}}`. The server stamps `ts`. |
| `POST /api/outbox` | `{"kind": "request_next", "note": "...", "lesson_id"?}`, or `{"kind": "question", "note": "...", "lesson_id"?, "part_id"?, "question_id"?, "challenge_id"?}` | `{"ok": true, "file": "outbox/<stamp>-<kind>.json"}`. Also appends the matching `request_next` / `question` event. |
| `GET /api/whoami` | — | `{"data": "<course folder>"}`; how `labctl open` recognizes a running app |
| `GET /api/report?since=24h` | `since` = `all` \| ISO \| `<n>h` \| `<n>d` | `text/markdown`. Same as `labctl report` (e.g. `24h`). |

## Events (`events.ndjson`)

One JSON object per line; `ts` is ISO-8601 UTC set by the server. `lesson_id` is always the
lesson that owns the question or challenge, even during spaced review.

```json
{"ts":"2026-12-15T14:56:06Z","type":"lesson_started","lesson_id":"A2-drill-timeouts"}
{"ts":"2026-12-15T14:56:07Z","type":"brief_read","lesson_id":"A2-drill-timeouts"}
{"ts":"2026-12-15T14:56:07Z","type":"answer","lesson_id":"A2-drill-timeouts","question_id":"A2D-q1","correct":true,"given":"B. It is cancelled, and wait_for raises TimeoutError","mode":"module"}
{"ts":"2026-12-15T14:56:07Z","type":"answer","lesson_id":"A2-drill-timeouts","question_id":"A2D-q2","correct":false,"given":"asyncio.CancelledError","mode":"module"}
{"ts":"2026-12-15T14:56:07Z","type":"quiz_finished","lesson_id":"A2-drill-timeouts","score":1,"total":2,"mode":"module"}
{"ts":"2026-12-15T14:56:10Z","type":"code_run","lesson_id":"A2-drill-timeouts","challenge_id":"A2D-c1","passed":false,"attempt":1,"elapsed_ms":3122.6,"error":"AssertionError: slow fetch should give None, got 1"}
{"ts":"2026-12-15T14:56:11Z","type":"code_run","lesson_id":"A2-drill-timeouts","challenge_id":"A2D-c1","passed":true,"attempt":2,"elapsed_ms":226.7,"error":null}
{"ts":"2026-12-15T14:56:13Z","type":"lesson_finished","lesson_id":"A2-drill-timeouts"}
{"ts":"2026-12-15T14:56:13Z","type":"explain","lesson_id":"A2-drill-timeouts","text":"An await with no deadline can hang forever when a dependency stalls; wait_for cancels it and raises TimeoutError."}
{"ts":"2026-12-15T14:56:13Z","type":"feel","lesson_id":"A2-drill-timeouts","rating":"too_easy"}
{"ts":"2026-12-15T14:56:13Z","type":"request_next","lesson_id":"A2-drill-timeouts","note":"More on TaskGroup error handling"}
```

| type | fields | when |
|---|---|---|
| `lesson_started` | `lesson_id` | first open of a lesson in a browser session |
| `brief_read` | `lesson_id` | first "I read this" click |
| `answer` | `lesson_id, question_id, correct, given, mode` | every submitted answer. `mode`: `module` \| `review` (SRS) \| `fumble` (retry) \| `past` (a question from the bank) \| `test`; the last two have no lesson. `seconds` is the time on that question (paused while the tab is hidden, except in tests). For MCQ, `given` is `"<letter>. <option text>"`. |
| `quiz_finished` | `lesson_id` (null outside module mode), `score, total, mode` | end of any quiz run |
| `code_run` | `lesson_id, challenge_id, passed, attempt, elapsed_ms, error` | every run (server-side). `attempt` counts all runs of that challenge in the log. `mode: "review"` = written again from the Reviews page. |
| `lesson_finished` | `lesson_id` | first Finish lesson click |
| `explain` | `lesson_id, text` | no longer written; older courses may have some |
| `feel` | `lesson_id, rating` (`too_easy`\|`just_right`\|`too_fast`\|`too_hard`), optional `part_id` | "How did that feel?" after a quiz and on the wrap-up. A fact for the tutor's pace judgment. |
| `drill_finished` | `drill_id, concept, right, total, median_ms, target_ms, good, automatic, stuck, hard` | One round of a speed drill. `stuck`: three weak rounds over two days or more, hardly quicker. `hard`: the prompts that were wrong or slow. `good`: 90% right and fast enough. |
| `why` | `question_id, mode, reason, note` | What the learner says happened: `reason` is `didnt_know` \| `slip` \| `guessed` \| `no_time` \| `skipped` or null, `note` is their own words. The latest one counts. A right answer marked `guessed` is read as not known. |
| `test_finished` | `name, score, max, right, wrong, skipped, partly, lost_to_wrong, sections, skipped_ids, slow_ids` | A timed test. Its answers are also logged as `answer` with `mode: "test"` and `seconds`. |
| `word_answer` | `word, correct, given, hint, picked` | The learner found a word from its meaning (picked from choices, or typed) on the **My words** page. `labctl words` counts them. |
| `set_aside` | `lesson_id, challenge_id, runs`, optional `part_id` | The learner left an exercise for later (offered after 5 runs, one per part). The part can finish; the exercise comes back in Reviews. |
| `hint_opened` | `lesson_id, challenge_id`, optional `part_id`, `way` | The learner opened a challenge's hints, or (`way: true`) a workshop step's solution. |
| `work` | `lesson_id, challenge_id, text, ticked, seconds` | A written workshop step. `next` hands it to the tutor to read (`workshops` in `adapt`). |
| `feedback` | `lesson_id, signal` (`harder`\|`easier`) | only in old logs (no longer written); read as `too_easy`/`too_hard` |
| `request_next` | `note`, optional `lesson_id` | "Ask for something" / "Ask for the next one" |
| `intro_read` | `lesson_id` | "Start Part 1 →" on the intro (first time) |
| `part_started` | `lesson_id, part_id` | first open of a part in a browser session |
| `part_finished` | `lesson_id, part_id` | a part becomes complete (once) |
| `synthesis_finished` | `lesson_id` | the synthesis is passed (once); followed by `lesson_finished` |
| `question` | `note`, optional `lesson_id, part_id, question_id, challenge_id` | Ask tutor (also written to `outbox/`) |
| `tutor_note` | `action, text` | `labctl journal` (also a line in `plan/journal.md`) |
| `understanding_checked` | `concepts, by, note` | `labctl assess` (older events may also carry `level`, `score`) |
| `outbox_handled` | `file, kind` | `labctl outbox --done` |
| `lesson_pushed` | `lesson_id, replace` | `labctl push` |
| `pack_installed` | `pack, lessons` | `labctl pack install` |

The last six are written by `labctl` for the tutor; the browser can't post them.

**`part_id` in parts modules.** `brief_read`, `answer`, `quiz_finished`, and `code_run` carry a
`part_id`: the part's id, or `null` for the synthesis. In flat lessons `code_run` has `part_id: null`
and the other events do not include the key. During review and fumble retry, `answer.part_id` is the
part that owns the question.

```json
{"ts":"…","type":"intro_read","lesson_id":"EX1"}
{"ts":"…","type":"part_started","lesson_id":"EX1","part_id":"EX1-p1"}
{"ts":"…","type":"answer","lesson_id":"EX1","question_id":"EX1-p1-q1","correct":true,"given":"B. …","mode":"module","part_id":"EX1-p1"}
{"ts":"…","type":"code_run","lesson_id":"EX1","part_id":"EX1-p1","challenge_id":"EX1-p1-c1","passed":true,"attempt":2,"elapsed_ms":18.8,"error":null}
{"ts":"…","type":"part_finished","lesson_id":"EX1","part_id":"EX1-p1"}
{"ts":"…","type":"quiz_finished","lesson_id":"EX1","score":3,"total":3,"mode":"module","part_id":null}
{"ts":"…","type":"synthesis_finished","lesson_id":"EX1"}
{"ts":"…","type":"lesson_finished","lesson_id":"EX1"}
```

## Outbox message

`outbox/20261215T145613448306Z-request_next.json`:

```json
{"lesson_id": "A2-drill-timeouts", "note": "More on TaskGroup error handling", "kind": "request_next", "ts": "2026-12-15T14:56:13Z"}
```

## state.json (read-only reference)

```json
{
  "modules": {"A2-drill-timeouts": {"briefRead": true, "quizBest": 1, "quizLast": 1, "quizTotal": 2,
    "startedAt": "…", "finishedAt": "…", "explain": "…", "feedback": "harder",
    "challenges": {"A2D-c1": {"passed": true, "attempts": 2, "code": "…"}}}},
  "srs": {"A2D-q2": {"reps": 0, "interval": 1, "ease": 2.3, "lapses": 1, "due": "2026-12-16", "last": "2026-12-15"}},
  "fumbles": {"A2D-q2": {"qid": "A2D-q2", "moduleId": "A2-drill-timeouts", "count": 1, "last": "2026-12-15"}},
  "streak": {"count": 1, "lastDay": "2026-12-15"},
  "seenInbox": {"A2-drill-timeouts": "2026-12-15T15:00:00Z"},
  "codeSrs": {"DICT-p4-c8": {"reps": 1, "last": "2026-12-15", "due": "2026-12-18"}},
  "words": {"operator": {"days": 2, "last": "2026-12-15"}}
}
```

A parts module's state nests per part. `explain` for a parts module is stored on the synthesis:

```json
"EX1": {
  "introRead": true, "startedAt": "…", "finishedAt": "…", "feedback": "harder",
  "parts": {
    "EX1-p1": {"briefRead": true, "quizBest": 2, "quizLast": 2, "quizTotal": 2, "quizAt": "2026-12-17",
               "challenges": {"EX1-p1-c1": {"passed": true, "attempts": 2, "code": "…"}},
               "completedAt": "2026-12-17T07:04:10.123Z"}
  },
  "synthesis": {"quizBest": 3, "quizTotal": 3, "challenges": {"EX1-S-c1": {"passed": true, "attempts": 1}},
                "completedAt": "…", "explain": "…", "explainedAt": "…"},
  "legacy": {"briefRead": true, "quizBest": 6, "quizTotal": 7, "finishedAt": "…", "copiedAt": "…"}
}
```

`legacy` is present only for a module that used to be flat.

SRS: each correct answer moves a question along 1 → 3 → 7 → 14 → 30 days (then stays at 30); a miss
resets it to 1 day and adds a fumble. A fumble clears the next time that question is answered correctly.

## Authoring checklist

- Base the lesson on the report: target the wrong answers, failing code errors, and requests.
- Technical claims must be accurate. Prefer primary sources (Python docs, RFCs, AWS/SRE writing).
  Run every `predict` snippet and every solution yourself; `validate` runs the solutions for you.
- Ids: keep a lesson-specific prefix for question/challenge ids (`A2D-q1`, `A2D-c1`) so they never
  collide across lessons.
- Make briefs as long as the idea needs, one idea each, quizzes closed-book (5–8 questions), challenges small with
  deterministic tests (inject clocks/RNG; keep timing tolerances wide).
- Put the "why this lesson" in `source.reason`; it tells you later why it was made.
- Tag parts and questions with curriculum `concepts`.
- The pre-push checklist and what to write when are in `teacher/04-author.md`.
- For a big topic, prefer a parts module: an intro stating the problem, 2–3 short parts (one idea
  each), and a synthesis that mixes them. Sizes are in `teacher/04-author.md` §3. Use
  `connects` to point at related lessons. Keep part ids stable across edits.

## Complete example lesson

Also saved as `docs/example-lesson.json` (validates and pushes as-is):

```json
{
  "id": "A2-drill-timeouts",
  "track": "A",
  "track_meta": {
    "name": "Async runtime",
    "color": "#ffb454",
    "blurb": "Event loop, cancellation, backpressure"
  },
  "order": 2.5,
  "title": "Drill: deadlines with asyncio.wait_for",
  "subtitle": "Bound every await that talks to the outside world",
  "minutes": 15,
  "brief": "## Why\n\nYou missed the A2 cancellation questions, so this drill isolates one tool: `asyncio.wait_for(aw, timeout)`.\n\n## The rule\n\n`await asyncio.wait_for(coro, timeout=0.5)` returns the result if it finishes in time. Otherwise it **cancels** the inner task, waits for the cancellation to finish, and raises `TimeoutError`.\n\n```python\nimport asyncio\n\nasync def slow():\n    await asyncio.sleep(2)\n    return \"late\"\n\nasync def main():\n    try:\n        return await asyncio.wait_for(slow(), timeout=0.1)\n    except TimeoutError:\n        return \"timed out\"\n\nprint(asyncio.run(main()))  # timed out\n```\n\n- Since Python 3.11, `asyncio.TimeoutError` is the built-in `TimeoutError`.\n- Python 3.11 also added `async with asyncio.timeout(0.1):` for a block-scoped deadline.\n",
  "quiz": [
    {
      "id": "A2D-q1",
      "type": "mcq",
      "prompt": "`asyncio.wait_for(coro, timeout=1)` hits the deadline. What happens to the inner work?",
      "options": [
        "It keeps running in the background",
        "It is cancelled, and wait_for raises TimeoutError",
        "It is paused until awaited again",
        "wait_for returns None"
      ],
      "answer": 1,
      "explanation": "wait_for cancels the awaitable on timeout and then raises `TimeoutError`, so no orphaned work is left running."
    },
    {
      "id": "A2D-q2",
      "type": "short",
      "prompt": "Since Python 3.11, which built-in exception is `asyncio.TimeoutError` an alias of?",
      "accept": [
        "TimeoutError"
      ],
      "explanation": "In 3.11 `asyncio.TimeoutError` became an alias of the built-in `TimeoutError`, so `except TimeoutError` catches both."
    }
  ],
  "challenges": [
    {
      "id": "A2D-c1",
      "kind": "write",
      "title": "Fetch with a deadline",
      "prompt": "Implement `fetch_with_deadline(fetch, timeout)`: await the coroutine `fetch()`. Return its result if it finishes within `timeout` seconds, otherwise return `None`. Don't leave the slow fetch running.",
      "template": "import asyncio\n\nasync def fetch_with_deadline(fetch, timeout: float):\n    # TODO: bound the await with a deadline\n    return await fetch()\n",
      "solution": "import asyncio\n\nasync def fetch_with_deadline(fetch, timeout: float):\n    try:\n        return await asyncio.wait_for(fetch(), timeout)\n    except TimeoutError:\n        return None\n",
      "tests": "import time as _time\n\n_state = {\"cancelled\": False}\n\nasync def _fast():\n    await asyncio.sleep(0.01)\n    return 42\n\nasync def _slow():\n    try:\n        await asyncio.sleep(3)\n        return 1\n    except asyncio.CancelledError:\n        _state[\"cancelled\"] = True\n        raise\n\nassert asyncio.run(fetch_with_deadline(_fast, 1)) == 42, \"fast fetch should return its value\"\n_t0 = _time.perf_counter()\n_r = asyncio.run(fetch_with_deadline(_slow, 0.1))\n_dt = _time.perf_counter() - _t0\nassert _r is None, f\"slow fetch should give None, got {_r!r}\"\nassert _dt < 1.0, f\"deadline not enforced: took {_dt:.2f}s\"\nassert _state[\"cancelled\"], \"the slow fetch must be cancelled\"\nprint(\"TESTS PASSED\")\n",
      "hints": [
        "`asyncio.wait_for(aw, timeout)` raises `TimeoutError` on expiry.",
        "Catch `TimeoutError` and return None."
      ],
      "timeout": 5
    }
  ],
  "explain_prompt": "Why is an await with no deadline a production risk? Give one concrete failure and how wait_for (or asyncio.timeout) contains it.",
  "source": {
    "generated_by": "hermes",
    "created_at": "2026-12-15T15:00:00Z",
    "reason": "Missed A2-q2 and A2-q5 (cancellation); short drill on deadlines before A3."
  }
}
```
