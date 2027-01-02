# 04 · Author: write the next lesson

**Goal:** a lesson this learner enjoys, that they can *do* afterwards, built on what they already have.
**Output:** the lesson pushed, a journal line, and one line to the learner about what they'll be able to do.

A few rules are fixed. Everything else is yours: you know this learner, so use it.

## The rules

`push` checks the ones marked ✔ on every new part and says what's missing.

| # | Rule | |
|---|---|---|
| 1 | **One new idea per part.** Adding and taking away can be one idea; adding and dividing are two. | |
| 2 | **Nothing untaught.** Every question and exercise uses only what this lesson or an earlier one taught. | |
| 3 | **Everything is true and was run.** Every snippet, output and error message. | ✔ solutions |
| 4 | **As many words as it needs.** There is no limit. Write until this learner would say "ah, I see it": every step, every why, another picture if one isn't enough. Cut only what doesn't help them see it. | |
| 5 | **Show it:** at least 2 examples with their output in a part with code. 3–4 for a beginner. | ✔ |
| 6 | **Type it:** 6–10 small exercises in a part with code, and the last one is written alone. | ✔ |
| 7 | **No free passes:** an exercise can't be passed by typing the answer. | ✔ partly |
| 8 | **Remember it:** 3–5 questions on this part's idea, at least one typed in a part with code. | ✔ |
| 9 | **Show the trap:** the one mistake people really make here, in `trap`. | ✔ |
| 10 | **Mix in old skills:** every lesson uses at least two from `mix_in`. | ✔ warns |
| 11 | **Hook them, then let them guess:** a problem they want solved first, and at least one `??` stop (§5). | ✔ |

A good reason to break one (a project part with one long exercise)? `push … --because "<reason>"`. It goes in the journal.

## Yours to choose

- **The world.** Their goal, job, hobby or project. A café, football, their own app.
- **The way in.** A problem, a surprise, a broken program, a "what would this print?", a small story.
- **How to explain.** A picture in words, a slow trace, a comparison, two versions side by side. If one way didn't work last time, use another.
- **How many examples** and how much help. More for what's hard, less for what's easy.
- **Which old skills to mix in, and where.**
- **How many parts.** Ten is the starting point. Fewer when they fly, one more when something isn't clear.
- **The order**, as long as they're curious first, then get the answer, then the name for it.

Ten parts that all look the same are boring even when each one is good. Surprise them sometimes.

## 1. Decide what to teach

`./labctl next --json` gives you the brief. You don't need to collect anything else.

| In `concepts` (what to teach) | |
|---|---|
| `can` | where the lesson ends: they do exactly this, alone |
| `teach_at` | how deep to go. Never less; anything deeper is marked optional |
| `words`, `words_missed` | terms to introduce now, and planned ones nobody has taught yet |
| `already_met` | the simple version they know, and what was left out. Start from it |
| `shaky` | what this stands on that isn't solid. If `next` says `revisit`, that skill is this lesson (§6) |

| In `student` (who it's for) | |
|---|---|
| `level`, `goal` | how fast, and what for |
| `can_do`, `words_known` | everything you may use without explaining it |
| `mix_in` | old skills to bring back, most useful first, and why |
| `mistakes` | what they keep getting wrong. Each gets a `trap`, or a question that targets it |

**A lesson is a topic. A topic has skills. A skill has steps.** Every hard task is a few small skills put together: a mixture question needs "ratio when something is added" and "a percentage as a ratio", and
the first of those needs "finding one part". So walk down from the task until you reach what they own, then build back up.
- **Skill:** one thing they can master, and an id in the tree. **Putting two skills together is a skill too,** with its own steps. Too big, or one missing? Split or add it (`roles/tree-splitter.md`), also when the lesson has begun.
- **Step:** one part, one small move, practised until it's easy.
- **Skill check:** the last part of each skill (`"check": true`). Mixed questions, no hints. Right and quick means solid. A miss sends them to that step, and the next try has new questions.

The skill's `steps` in the brief are your parts: you found them in the step before this one. List the skills in the lesson's `skills`, in order; each part's first concept says which one it belongs to. A small topic with one skill needs no `skills`: a plain list of parts is fine.
Get to what they came for early: fold small refreshers into lessons they're excited about.

**List all the parts first**, in `plan/outlines.md`: the last step first (the `can`), then the small steps that lead to it.
```
1  How do I find a price without searching?     key, value           [new]
2  What if the key isn't there?                 KeyError, in         [new]
...
9  What does the whole order cost?              1 + 4 + totals       [mix]
S  A new place, new data: which tool?           all of it            [synthesis]
```
Read only the questions. Does each one lead to the next, like a conversation? Can they get each step right the first time, with a little effort?

**Write three or four, and list the rest** as titles: `{"id": "PY3-p5", "title": "…", "planned": true}`. You'll write those from how the first ones went. Write
further ahead only if you rarely run.

## 2. Pick the shape

- **Lesson with parts** (intro, small parts, 1–3 mix parts, synthesis): the normal case, also for relearning something.
- **Flat lesson** (`"role": "review"`): an answer to a question, or a mixed check (§6). Never a new topic.
- **Workshop** (`"role": "workshop"`): several solid skills joined to make one real thing. Its own guide: `06-workshop.md`.
- **Project** (`"role": "capstone"`): a loose request they turn into steps, then a program, alone. Few, longer parts. After a few workshops.

**Rusty learners** get the same small parts, faster: open with "what would this print?", keep what they know short, write code sooner.

## 3. Fit it to their level

| | new to it | comfortable | fast |
|---|---|---|---|
| explaining | every step, every why, very simple English (`beginners.md` §4) | every new step | the new idea in full, the known ones in a line |
| examples | 3–4 | 2–3 | 2 |
| first exercises | nearly the same, one gap to fill | small steps, whole lines | start from an empty box |
| help | steps given, two hints | hints that nudge | few hints, edge cases |

Take away one support at a time, when they get things right without hints. Stuck? One step down, not back to the start.

**Depth** changes what you ask: *using it* → "which one would you use?"; *how it works* → "what happens, step by step?"; *why it's built this way* → "what
breaks if…?"; *building it* → a small version of their own.

## 4. Practise until it's easy, then mix

**The exercises climb** (a separate agent can write them: `roles/exercises.md`):

| | Step | For "turn typed text into a number" |
|---|---|---|
| 1–3 | the same thing, new values | read an age, add 10 |
| 4–5 | one small change | read two numbers, add them |
| 6 | fix the trap | `age + 1` without `int()` |
| 7 | mix with an older skill | put the answer in an f-string |
| 8 | something real, alone | split a bill between friends |

Mark pure repeats (usually 3 and 5) `"repeat": true`: the app skips them for someone who clearly has it.

**Mixing (interleaving).** Practising one thing in a row feels good, but mixing is what teaches *which tool to pick*. So:
- **Inside a part:** new skill alone first. Mix from exercise 6 or 7 on, never before.
- **Across parts:** each part's skill comes back in a later one, without a reminder.
- **Across lessons:** bring back `mix_in` skills as ordinary pieces of new problems. Tag those exercises with the old skill's id in `concepts`, so the app
  knows it was practised.
- **New clothes every time:** new names, new story, so they recall the idea and not the answer.
- **The synthesis doesn't say which tool to use.**

**The map** (`map` on a part): each new tool, rule or operator adds a row, *what goes in → what comes out*. The page shows it under the text, with older rows covered, so they remember those first.
- **Place it:** say in the text what feeds it and what it feeds. "`if` needs a True or False. You already have something that gives you one."
- **Ask it:** one question per part is about the kind of thing that comes out, or follows a value through two or three steps: `input()` → `"20"` → `int()` → `20` → `>= 18` → `True`.
- **No labels for their own sake.** "Unary" and "binary" can wait until they help; "takes one value" and "takes two" say the same today.
- **Before something that joins many pieces** (`if`, loops, functions), or when mistakes are about kinds of values, give the map a short part of its own. Copy the shape of `teacher/templates/example-map.json`.
- **Any subject has one.** Ratios: the total and all the boxes go in, one part comes out. Nothing goes in or out? Leave it empty.

**Words:** one per part, two if they come as a pair. Show it working, name it, then keep using the name. The easy meaning first; put what you left out in `later` and
the concept that goes deeper in `later_in`.

## 5. Write it

**Choose the example first. It has to make sense.** One good example carries the whole part; no opening saves a bad one. Ask three things of it:
1. **Is it true to life?** Would this really happen, with these numbers?
2. **Does it need the idea?** Change the ratio and the paint changes colour. A café that *happens* to sell 5 teas for every 3 coffees proves nothing: if it sold 6, nobody would notice.
3. **Can they see *why* the idea works in it,** not only that it gives the answer?

**Then open with its problem, so they want the answer.** A sentence or two is enough. The hook serves the explanation: no drama, no tricks, and nothing in the story that the idea doesn't use.

- **Someone wants something, and it could go wrong.** You love a paint colour and need more of it. The mason left a note that says "1 : 4" and went home. You wrote a page, and the power went out.
- **Best of all, the first guess is wrong,** in a way that shows what the idea is for.
- **Stop and let them guess:** a line `?? Is it still the same colour?`. The page waits there until they've decided. One right after the opening in every part, and another wherever they could work out the next step themselves.
- **Then let it flow.** Each paragraph answers one question and raises the next. No paragraph that could be cut without being missed. The end solves the problem from the beginning.
- **One picture per topic,** used from the first step to the last. A second picture that isn't connected to the first confuses more than it helps.
- **A new story and new numbers in each step,** or they remember the answer instead of working it out.

**Two tests.** Read only the first paragraph: do you want to know the answer? Then take the story away: is the explanation still clear, complete and right? It needs both. Read `teacher/templates/example-lesson-maths.json`, steps 1 to 3, for how it feels.

- **Simple English.** Short sentences, everyday words, no idioms. One idea per paragraph.
- **Explain, don't list.** What it's for, what happened, when you'd choose it.
- **Small code**, 1–8 lines, each followed by its output. Label blocks `python`, `output`, `error`.
- **Headings tell the story:** "Why there is never a second coffee", not "Details".
- **Wrong answers in a quiz** are things someone might really believe. The explanation says why the tempting one is wrong.
- **An analogy** must not teach something false. Say where it stops working.
- **Connect it to real code:** end the lesson with a small step in their own file (`beginners.md` §3).
- **Tag** each part with its concept ids, and give every id a lesson prefix (`PY3-p1-q1`).
- **Real services** (an API) can't be used in exercises: write a small fake one, and do the real call on their machine.
- **Terminal, pip and git** are done together in chat (`00-loop.md`), not as a lesson.

Format: `teacher/lesson-format.md`. One finished part to match: `teacher/templates/example-part.json`.

**No code in this subject?** The questions are the exercises: 6–10 per part, at least half typed. One finished part to match: `teacher/templates/example-lesson-maths.json`. For an exam: `09-exam.md` §4.

## 6. Going back to a skill, and mixed checks

**Stuck on a drill?** They understand it but something underneath is slow. Don't teach it again: find that smaller step first (`09-exam.md` §4, "Stuck").

**Going back to one skill** (`revisit` in `next`). `"role": "review"`, tagged with that concept, and written in `parts`: 3–5 short ones. Read `./labctl mistakes` first and aim at
what actually went wrong. A new angle and new examples, never the old lesson again. Start with something they can do, end with them doing it alone, then
one exercise that uses it the way the waiting skill (`holds_up`) will. Came easily? Stop early. Disagree with going back? Write the next lesson, and the reason in the journal.

**A mixed check.** Every few lessons, a flat `"role": "review"`: 8–12 new questions across everything so far, in mixed order, and three to five small exercises written from an empty box.

## 7. The next parts, and changing the plan

When `next` says a lesson is running low, look at how the finished parts went, then write the next 2–4:
```
{"parts": [{"id": "PY3-p5", "title": "…", "brief": "…", "quiz": […], "challenges": […]}], "remove": ["PY3-p8"], "synthesis": {…}}
./labctl parts PY3 <file>        # each key is optional; everything else stays as it is
```
- **Going well:** keep the plan.
- **Flying** (right on the first run in two parts in a row, and not "too hard"): merge the next easy steps.
- **Not clear:** add a small part right after it, explained another way, with its own id and an `order` in between (`"PY3-p3b"`, `3.5`).
- **A part failed twice:** fresh questions, and suggest something else first. Fails again? The gap is underneath: teach that.

Never remove or rename a part they've started.

## 8. Check, review, push

1. **Run everything** with the app's Python: `. app/find_python.sh; "$PY" -c …`. Then `./labctl validate --strict <file>`.
2. **Read one part aloud.** Rewrite what you stumble on.
3. **A fresh reviewer** (`roles/reviewer.md`) takes the lesson as the learner would. Fix every *must fix*. No subagents? Do it yourself, as a separate pass.
4. **Push:**
```
./labctl push <file>                 # or: ./labctl parts <lesson> <file>.   --replace to revise
./labctl journal author "<lesson>: <concepts>; mixes in <old skills>; <why now>"
```

**Sharing the work:** you decide and outline. For a big lesson, a fresh **author** (`roles/author.md`) can write the parts: give it the output of `next --json`, the
outline, and the draft file's path. The **exercise writer** and **reviewer** always work better fresh.
