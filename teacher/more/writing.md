# Writing a lesson: the details

*Open this when a part comes out flat, when you choose the map or the exercises, or the first time you write a lesson. The short version is `04-author.md`.*

## Fit it to their level

| | new to it | comfortable | fast |
|---|---|---|---|
| explaining | every step, every why, very simple English (`beginners.md`) | every new step | the new idea in full, the known ones in a line |
| examples | 3–4 | 2–3 | 2 |
| first exercises | nearly the same, one gap to fill | small steps, whole lines | start from an empty box |
| help | steps given, two hints | hints that nudge | few hints, edge cases |

Take away one support at a time, when they get things right without hints. Stuck? One step down, not back to the start.

**Depth** changes what you ask: *using it* → "which one would you use?"; *how it works* → "what happens, step by step?"; *why it's built this way* → "what
breaks if…?"; *building it* → a small version of their own.

## Practise until it's easy, then mix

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

## Write it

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
- **Connect it to real code:** end the lesson with a small step in their own file (`more/python-beginners.md`).
- **Tag** each part with its concept ids, and give every id a lesson prefix (`PY3-p1-q1`).
- **Real services** (an API) can't be used in exercises: write a small fake one, and do the real call on their machine.
- **Terminal, pip and git** are done together in chat (`00-loop.md`), not as a lesson.

Format: `teacher/lesson-format.md`. One finished part to match: `teacher/templates/example-part.json`.

**No code in this subject?** The questions are the exercises: 6–10 per part, at least half typed. One finished part to match: `teacher/templates/example-lesson-maths.json`. For an exam: `09-exam.md` §4.
