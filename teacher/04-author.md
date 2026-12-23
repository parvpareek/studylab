# 04 · Author: write the next lesson

Everything about writing a lesson is in this file. The JSON format is in `docs/PROTOCOL.md`;
`packs/example/lessons/ex1.json` is a complete example.

**Goal:** one lesson that is not too hard and not too easy for this learner, at the depth they chose.
**Output:** the lesson pushed, a journal line, and a one-line heads-up to the learner.

**Three roles**, so no one holds everything at once:

| Role | Does | Reads |
|---|---|---|
| **tutor** (you) | decides what to teach, writes the lesson brief (§1), pushes and journals (§8) | §1 and §8 |
| **author** | writes the lesson from the brief, self-checks, validates | §2–7, `roles/author.md` |
| **reviewer** | takes the finished lesson cold, as the learner would, and lists problems | `roles/reviewer.md` |

- **Always use a fresh reviewer** (a subagent that didn't write the lesson). It catches what the writer can't see.
- **Write the lesson yourself** by default (then you read §2–7 too). Start an author subagent for a big one (3 parts,
  a capstone), or when you're already holding a lot.
- No subagents? Play each role yourself in turn, and review as a separate pass.

## 1. Decide what to teach

Read `./labctl next --json` (the next concepts, each with `teach_at` = its depth; recent units; flags;
`fold_in_reviews`), `learner/mistakes.md`, and the last ~10 journal lines (did you promise anything?).

Priorities, in order (your judgment, not a formula):
1. **Fix what blocks**: an open mistake, or a concept that isn't landing and that the next topic builds on.
   (`next` offers concepts whose prerequisites are done *or being taught*; holding back is your call.)
2. **Something new**: the next concept(s) whose prerequisites are done. Group 2–3 related concepts into one
   module when they fit together. Rotate areas across lessons (Python, then DSA, then Python).
   **Get to what they came for early** (by the second or third lesson): if they want APIs, don't hold them in
   prerequisites; carry refreshers as warm-ups inside the lessons they're excited about.
3. **Every few lessons, a mixed check** (section 6).
4. **At a milestone**, a bigger proof: a capstone, or the "Done when" check (`08-check.md`).

### The lesson brief (what you hand the author)

Short, in plain words, about 10 lines. Everything the author needs and nothing else:
```
Lesson id and track:        PY3 (track PY)
Concepts and depth:         py.loops, py.range at "understand how it works" (from next --json teach_at)
Shape and size limit:       parts module, 2 parts + synthesis, pace slow; at most 18 questions, 3 challenges
The learner in two lines:   total beginner, book-club tracker project, likes the why, kitchen analogy
Builds on (taught already): FND1 print/errors, PY1 strings/variables, PY2 input/int
Mistakes to target:         [watching] input() is text (Watch out + one question)
Traps to probe:             range end excluded
Fold in from reviews:       fnd.errors (fold_in_reviews)
Promised:                   PY2's teaser: "next, repeat things without copying lines"
Draft file:                 drafts/PY3.json
```

## 2. Pick the shape

| Shape | Use it for |
|---|---|
| **Parts module** (intro → parts → synthesis) | the normal case. One part per concept; split a dense concept into two parts at `slow` pace. |
| **Flat lesson** | one small concept, an answer to a question (`07-answer.md`), or a review (`"role": "review"`). |
| **Refresher** (flat, `"role": "review"`) | a rusty learner's half-remembered concepts: a 3-line reminder, then questions and a small challenge **first**, each with a short explanation. Several concepts at once. |
| **Capstone** (`"role": "capstone"`) | a small project at a milestone that combines areas. Mostly challenges. |

A part fits in **one sitting** (`minutes_per_session`).

## 3. Size it: pace and depth

**Pace** (`profile.pace`) sets the step size and the scaffolding. Keep the default pass marks (0.8 for parts, 0.7 for flat lessons);
go faster by covering more per step, not by asking easier questions.

| | slow (new to the subject) | normal | fast |
|---|---|---|---|
| per part | 1 idea, 150–250 words | 1–2 ideas, 250–450 words | 2–3 ideas |
| worked examples | 2+, before any exercise | 1 | 0–1 |
| questions per part | 5–6, mostly recall and predict | 5–6 | 5, application and edge cases |
| challenges | `fill`, then `fix`; scaffolded templates | `fix` / `write` | `write`, little scaffolding |
| synthesis | 5–6 questions, 1 challenge | 6–8, 1–2 | 8–10, 2 incl. one open `write` |

Scaffolding fades: when they pass without hints (`mastery` shows hints used), give less next time. By the second
lesson in an area, at least one challenge starts from a blank file, with hints that nudge rather than give the answer.
At `fast` and still finding it easy: offer a short test to skip ahead, rather than more of the same.

**Size limit.** One part (or the synthesis) takes about 15 minutes, so a 30-minute sitting is two of them, less when
reviews are due. At most **6 questions and 1 challenge per part**, and **3 parts per lesson** (2 at `slow`; the ready-made
first lesson is the exception). The synthesis follows the table. A flat lesson has at most 8 questions (a mixed check,
§6, up to 12). More to teach means another lesson, not a longer one. Put the limit in the brief; going over it is a
*must fix*.

**Depth** (`teach_at`, the learner's choice for the area) sets how far down you explain. Never go below it;
anything deeper is marked optional ("Going deeper: …").

| If the depth is about… | the brief gives | questions ask | challenges | explain-back |
|---|---|---|---|---|
| using it | a recipe, 1–2 examples, the pitfalls | "which of these does X?" | fill in / small write | "when would you use X, not Y?" |
| how it works | a mental model (analogy) + examples that test it | predict the output; "what if…" | fix a bug caused by a wrong model | "what happens, step by step, when…" |
| why it's built this way | the problem, the constraints, the alternatives | "why does it…", "what breaks if…" | make the trade-off visible | "why this design, and what does it cost?" |
| building it | a spec for a minimal version | edge cases, complexity | the mini-implementation, in steps | "what rule does your version rely on?" |

## 4. The learning cycle

Each concept goes through this, across parts and lessons:

1. **Why**: one or two lines on how it serves *their* goal (`plan/target.md`).
2. **One narrow skill, fast**: a worked example, then practice within minutes.
3. **Connect**: a later part or the synthesis combines it with earlier concepts and **says so** ("this uses the
   loop from FND2"); set `connects` on the part.
4. **Fluent through use**: later lessons use it again on purpose (layering), so the basics become automatic.
5. **Light review** only for what isn't being used: fold one or two `fold_in_reviews` concepts into this lesson
   (a question, or a challenge that needs them), tagged with the concept. It's empty when everything due was
   practiced in the last few days; the app's own review covers the rest.

A **running project** (optional, agreed in onboarding) does the layering for you: each lesson's last challenge
adds a piece to it.

## 5. Write it

**Every part has the same short arc:**
1. **Hook** (first line of the brief): a question, a surprise, or what they'll be able to do.
   *"Your computer does a billion steps a second. So why does it need you to tell it every one?"*
2. **One idea**, in plain words. For a first-time learner, use the course analogy (`beginners.md`).
3. **Worked example** they could type in, with the real output.
4. **Quick check**: the first question an easy win, then harder. Every question tests something the brief
   taught. Each `explanation` says why the right answer is right *and* why the tempting wrong one is wrong.
5. **Something that works** at the end: a challenge whose result does something visible.
6. **Teaser** (last line): what the next part unlocks. *"Right now your program says the same thing every time. Next: make it listen."*

Also:
- **Mistakes:** every `watching` line in `learner/mistakes.md` gets a short "Watch out" note and one question
  that targets it. A concept that isn't landing gets a warm-up.
- **Probe the traps for their background** before they bite: the classic mistakes someone like this learner makes
  (a JavaScript developer: mutable default arguments, shallow copies; someone rusty: slice end included, `is` vs `==`;
  a beginner: `input()` gives text). One question each, early, so you find out.
- **Analogies:** say where each one breaks, and check it can't teach a wrong model (a "named cell" suggests
  `b = a` links the two names).
- **Their world:** examples from their goal and `style.project_ideas`, not foo/bar. Praise specifically.
- **Errors are friendly:** for beginners, an early `fix` challenge with a deliberate error, so tracebacks become readable.
- **Tags:** put curriculum concept ids on each part (`"concepts"`), on every synthesis question and challenge,
  and on any question or challenge that tests something else. Progress tracking depends on them.
- **Ids:** a lesson prefix on everything (`PY3-p1-q1`), unique across the course. **Track** = the concept's track.
- **`explain_prompt`** on the synthesis; **`source.reason`**: one line on why this lesson now (the learner sees it).
- **Programs that read input:** set `"stdin": "Sam\n"` on the challenge and say in the prompt what is typed.
  The learner's code runs once and uses it up, so test the variables it set, or what it printed (the `__file__`
  pattern in `teacher/templates/first-lesson.json`); to run it again, first set `sys.stdin = io.StringIO("Sam\n")`.
  The prompt text of `input("Name? ")` is printed too, so expect it in the output (or check the last line only).
- **Calling real services** (an LLM API, a web API): tests can't use the network, so write a small fake client in
  the real SDK's shape and say how it maps to the real thing; the real call is a step on their machine (below).
- **Skills outside the app** (terminal, pip, git): if `next` offers one, do it in chat (`00-loop.md`) next time
  the learner is here, then `labctl concept <id> --status mastered`. Not as a lesson.

## 6. Mixed check

Every few lessons, a flat lesson with `"role": "review"`: 8–12 **new** questions across everything so far, in
mixed order (they must recognize *which* idea applies), mostly solid material plus a few shaky or due ones, one
small challenge combining two or three concepts, and one tiny "write it from scratch" task on an old basic.

## 7. When a part fails twice

The flags show it. Replace its questions with fresh ones (`push --replace`), so a retake isn't just memory of the
last one. Suggest switching to something unrelated and coming back later. If it fails again, check the
prerequisites underneath (`labctl mistakes`) and teach those from a new angle. If the part itself is the problem
(too big a step, a confusing question), fix it with `push --replace`.

## 8. Check, review, push

**Author's self-check** (before handing over), the things validation can't catch:
- [ ] Every fact is right; every snippet and `predict` output was actually **run**, with the Python the app uses
      (`. app/find_python.sh; "$PY" -c …`; error messages differ between versions). No invented APIs.
- [ ] Briefs use only headings, paragraphs, lists, code, **bold** and *italic* (no tables, links or images).
- [ ] MCQ wrong options are things a learner might believe; one clearly right answer; no trick wording.
      `accept` lists cover reasonable variants.
- [ ] Challenge prompts give the goal, inputs/outputs and an example; templates **fail** the tests; failure
      messages are plain words. Tests are pure computation: no network, no deleting files, timeouts ≤ 10s.
- [ ] The synthesis mixes the parts; it isn't the part questions again, and its challenges are **new problems**,
      not the brief's worked examples, so a pass shows they can transfer it.
- [ ] Positions of the right MCQ answer vary.

Then `./labctl validate --strict <file>` until it passes.

**Review:** a fresh reviewer (`roles/reviewer.md`) takes the lesson as the learner would and lists problems.
Whoever wrote it fixes every *must fix*; the tutor decides on each *consider* (a word in the journal is enough). One
round is normal. A substantial rework later (a new part, a new set of questions) gets a fresh review; small edits don't.

**Push** (the tutor):
```
./labctl push <file>                   # --replace to revise; progress is kept for unchanged ids
./labctl journal author "<lesson id>: <concepts>, <depth>, <pace> pace, <n> parts; <why now>"
```
`push` links the lesson to its tagged concepts in the curriculum and marks `todo` ones `active`. Then tell the
learner in one line what's new and roughly how long it takes.
