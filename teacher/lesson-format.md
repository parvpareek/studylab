# Lesson format: what you need to write one

The short version. `docs/PROTOCOL.md` has every field; you rarely need it. A finished part to copy from: `teacher/templates/example-part.json`.

**A lesson:** `{"schema_version": 1, "id": "PY3", "track": "PY", "title": …, "subtitle": …, "source": {"generated_by": …, "created_at": "<ISO UTC>",
"reason": "<why now; they see it>"}, "intro": {"title": …, "brief": …, "goals": […]}, "parts": […], "synthesis": {…}}`

**A part:**

| Field | |
|---|---|
| `id`, `title`, `subtitle` | `PY3-p4`. The title is short and plain |
| `brief` | the text. A line `?? A question` stops the page until they've guessed; the answer comes after it. Also: headings, paragraphs, lists, **bold**, *italic*, code. Tables as `| a | b |`. Maths as `\\( x^2 \\)` or `\\[ … \\]`, in LaTeX. No links or images |
| `quiz` | questions (below). `"passMark"`: 0.6 with 3 or 5 questions, 0.75 with 4, so one miss still passes |
| `challenges` | exercises (below) |
| `words` | `[{"word": "operator", "means": "a sign that does a job, like +", "later": "…", "later_in": "<concept>"}]` |
| `trap` | `{"wrong": "print(Hello)", "why": "Text needs quotes.", "right": "print(\"Hello\")"}` |
| `map` | what this part adds to their map: `[{"kind": "Comparisons", "name": "`>=`", "takes": "two numbers or two texts", "gives": "True or False"}]`. Same `kind` as older rows it belongs with |
| `examples` | worked examples, shown one line at a time: `[{"ask": "5 : 3, 40 in all. One part?", "steps": ["5 + 3 = 8 parts", "40 ÷ 8 = **5**"]}]`. Without code: 3 or more |
| `drill` | the id of a drill in the bank. Offered right after the questions, until it's quick |
| `concepts` | the skills it teaches, from the curriculum |
| `connects` | a list of short lines: what it uses from earlier parts, like `["the loop from part 3"]` |
| `order` | only for a part added in between: `3.5` |
| `planned` | `true` with only an `id` and `title`: listed now, written later |

**A topic with skills:** add `"skills": [{"id": "ar.ratio-parts", "title": "What a ratio is", "can": "…", "uses": ["…"]}]` to the lesson, in order. Every part's first concept is one of them.
**A skill check** is a part with `"check": true`, `"ask": 6` (questions in one round), a short `brief`, and at least twice as many questions as it asks, three or more per step. Each question also has `"step": "<part that taught it>"` and
`"seconds"` (a good pace). Finished example: `teacher/templates/example-lesson-maths.json`.

**A question:** `id`, `type`, `prompt`, `explanation`, and
- `mcq`: `options` (3–4) and `answer` (the position, from 0);
- `multi`: `options` and `answer`, a list of every right position;
- `number` (typed): `answer`, like `12.5`, `"3/8"` or `"40%"`, and `tolerance` if near is good enough. Say the form in the prompt;
- `short` or `predict` (typed): `accept`, a list of every fair way to write it. Big and small letters don't matter.

**Asking about code?** Put it in `code`, on any type of question: *"What does this print?"* with no `code` can't be answered, and is refused.

**An exercise:** `id`, `title`, `kind` (`fill`, `fix`, `write`), `prompt` (what to make, not how), `template` (must fail), `solution` (must pass), `hints`, `repeat`,
`concepts` (if it practises an older skill: list the old one and this part's), and how to check it:
- `"output": "Hello"`: the exact text it prints. The page shows it, so don't repeat it in the prompt.
- `"cases": [{"stdin": "7", "output": "8"}, {"stdin": "20", "output": "21"}]`: what the person types, and what comes out. Two or more.
- `"cases": [{"output": "Hi Ada"}, {"set": {"name": "Leo"}, "output": "Hi Leo"}]`: runs again with `name = "Leo"` in place of their
  `name = …` line. The program must use that name, so say it in the prompt when the box starts empty.
- `"must_use": ["int("]`: only when the output can't tell.
- `"tests"`: Python that prints `TESTS PASSED`, for functions they define.

**A workshop** (`06-workshop.md`): `"role": "workshop"`, `brief`, and its steps in `challenges`, without parts. A step is an exercise as above, and:
- `concepts` on every step; `"alone": true` on the last ones (no hints);
- no `template` after the first code step: the box opens with their own program so far. `solution` is the whole program up to that step;
- `"kind": "text"`, written work: `prompt`, `look_for` (things to check, two or more), `model` (one good answer, shown after theirs), `minutes` if the real thing has a clock;
- `"kind": "own"`: change it any way they like; anything that runs is right. `stdin` if the program asks for something.

**The synthesis:** `title`, `brief` (short), `quiz` (5–8), `challenges` (2–3). Tag every question and exercise with `concepts`.
