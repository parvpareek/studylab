# 04 · Author: write the next lesson

Everything about writing a lesson is in this file. The JSON format is in `docs/PROTOCOL.md`;
**`teacher/templates/example-lesson.json` is the standard to match**:
ten small parts on dictionaries. For someone's first lessons, match `teacher/templates/first-lesson.json` instead: slower and
simpler (`beginners.md` §4). Read two or three parts before you write.

**First:** `principles.md`, one page. It says what a lesson should feel like; this file says how to make one.

**Goal:** one lesson that is not too hard and not too easy for this learner, at the depth they chose.
**Output:** the lesson pushed, a journal line, and a one-line heads-up to the learner.

**Four roles**, so no one holds everything at once:

| Role | Does | Reads |
|---|---|---|
| **tutor** (you) | decides what to teach, outlines it, writes the lesson brief (§1), pushes and journals (§8) | §1 and §8 |
| **author** | writes the lesson from the brief, self-checks, validates | §2–7, `roles/author.md` |
| **exercise writer** | writes about eight small exercises for each part, easy to harder | §4, `roles/exercises.md` |
| **reviewer** | takes the finished lesson cold, as the learner would, and lists problems | `roles/reviewer.md` |

- **Always use a fresh reviewer** (a subagent that didn't write the lesson). It catches what the writer can't see.
- **Write the lesson yourself** by default (then you read §2–7 too). Start an author subagent for a big one (more than
  6 parts, a capstone), or when you're already holding a lot.
- **Hand the exercises to an exercise writer** after the parts are written: eight per part is a job of its own, and it goes better fresh.
- No subagents? Play each role yourself in turn, and review as a separate pass.

## 1. Decide what to teach

Read `./labctl next --json` (the next concepts, each with `can` = what the lesson builds up to, `words` = the terms to introduce, `words_missed` = planned terms no lesson has
taught yet, `shaky` = what it stands on that isn't solid, `teach_at` = its depth and `already_met` = the simple version they know and what was left for now; recent units; flags;
`fold_in_reviews`), `learner/mistakes.md`, and the last ~10 journal lines (did you promise anything?).

**One lesson = one topic, taught all the way through** ("dictionaries", not "dictionaries and functions"): usually one
concept, or two that can't be taught apart. Priorities, in order (your judgment, not a formula):
1. **Fix what blocks**: an open mistake, or a concept that isn't landing and that the next topic builds on.
   (`next` offers concepts whose prerequisites are done *or being taught*; holding back is your call.)
2. **Something new**: the next concept(s) whose prerequisites are done. Rotate areas across lessons (Python, then DSA, then Python).
   **Get to what they came for early** (by the second or third lesson): if they want APIs, don't hold them in
   prerequisites; fold small refreshers into the lessons they're excited about.
3. **Every few lessons, a mixed check** (section 6).
4. **At a milestone**, a bigger proof: a capstone, or the "Done when" check (`08-check.md`).

### Outline the whole lesson first

**Write the last step first.** The concept's `can` is where the lesson ends: one exercise in the last parts asks for exactly that, from an empty box.
Every part should be a step towards it; drop the ones that aren't.

**Something `shaky` underneath?** Use it in the first two parts' examples and exercises, as a warm-up with a new story. Hold the new lesson back
only if they can't follow it without that skill; then write a short practice lesson first. Don't stop everything for one weak spot.

**Start from ten parts.** Break the topic into ten very small steps, then use fewer only if they've
shown they already know a step. If you can't find ten, your steps are probably too big.

Before writing any part, list all of them. Each part answers **one question**, and its answer raises the next one:
```
1  How do I find a price without searching?     key, value, d[key]        [new]
2  How do I add juice? Change a price?          d[key] = value            [new]
3  What if the key isn't there?                 KeyError, in              [new]
4  Is there a shorter way to say "or 0"?        get with a backup         [new]
...
9  What does the whole order cost?              uses 1, 4, 5              [mix]
10 Which drinks go to which table?              uses 3, 7, 8              [mix]
S  A new place, new data: which tool?           all of it                 [synthesis]
```
Check the outline before going on:
- Read only the questions, top to bottom. Does each one follow from the last, like a conversation?
- Does a part need the word "and" to describe it? Split it.
- Does a part use something no earlier part (or lesson) taught? Move it or add a part.
- Is each step small enough that they'll probably get its quiz right the first time, and do it without thinking after a
  little practice? If not, split it. Small wins, one after another, are what build confidence and make them want the next part.
- Are the last 1–3 parts a **mix** that adds nothing new and only combines?

**Keep the outlines in `plan/outlines.md`:** this lesson's, plus a first draft for the next two, so you always plan ahead.
The outline is a plan, not a promise.

**List all ten, write three or four.** Push the lesson with the first 3–4 parts written and every other part as a title only:
`{"id": "PY3-p5", "title": "Printing the whole menu", "planned": true}`. The learner sees the whole path, and the later parts get
written from how the first ones went. Write the mix parts and the synthesis last, around what they found hard. `next` tells you
when they're down to two written parts. If you're rarely running (no schedule, they open you now and then), write further
ahead: running out of parts just when they want more is the worst moment to stop.

### The lesson brief (what you hand the author)

Short, in plain words. Everything the author needs and nothing else:
```
Lesson id and track:        PY3 (track PY)
Concepts and depth:         py.dicts at "get things done" (from next --json teach_at)
Outline:                    the list above
The learner in two lines:   total beginner, book-club tracker project
Builds on (taught already): FND1 print/errors, PY1 strings/variables, PY2 lists/loops
Mistakes to target:         [watching] input() is text (Watch out + one question)
Fold in from reviews:       fnd.errors (fold_in_reviews)
Already met (deepen it):    KeyError = "that key isn't there"; left out: catching it (already_met)
Promised:                   PY2's teaser: "next, find things by name"
Next lesson:                files, which needs looping over items()
Draft file:                 drafts/PY3.json
```

## 2. Pick the shape

| Shape | Use it for |
|---|---|
| **Parts module** (intro → small parts → mix parts → synthesis) | the normal case, for new topics **and** for relearning one. |
| **Flat lesson** | an answer to a question (`07-answer.md`) or a review of things already taught (`"role": "review"`). Never for teaching a topic. |
| **Capstone** (`"role": "capstone"`) | a small project at a milestone that combines areas. Mostly challenges. |

**Rusty learners get the same small parts**, not a summary page: they half-remember ten things, and a page listing all ten
helps with none. Go faster by opening each part with a small "what would this print?", keeping what they know short, and
getting them writing code sooner. If they pass a part easily, the next one can carry more.

They can stop after any part, and their place is kept. Don't plan a lesson around time: the topic and its depth decide.

## 3. Size it: pace and depth

**Pace** (`profile.pace`) sets the step size and the scaffolding. Keep the pass marks where they are;
go faster by dropping steps they know and explaining less, not by asking easier questions.

| | slow (new to the subject) | normal | fast |
|---|---|---|---|
| parts | 10 | 10 | 10, minus steps they've shown they know |
| explaining, per part | 1 idea, 150–300 words (parts before any code: 100–200, see `beginners.md` §4) | 1 idea, 180–350 words | 1 idea, less explaining, harder practice |
| worked examples, per part | **3–4**, each with its output explained | 2–3 | 1–2 |
| questions per part | 3–4, on this part's idea only | 4 | 4, more edge cases |
| exercises per part with code | **about 8**, tiny (1–5 lines), easy to harder (§4) | about 8, starting further up | 6, mostly `write` alone |
| mix parts | 2 | 2–3 | 1–2 |
| synthesis | 5 questions, 2–3 exercises | 5–6, 3 | 6–8, 2–3 open `write` |

For a beginner it's ten even for variables or `if` (`beginners.md` §4 has both outlines). Reach ten with smaller steps and
more practice, never by saying the same thing twice.

Scaffolding fades: when they pass without hints (`mastery` shows hints used), give less next time. By the second
lesson in an area, at least one challenge starts from a blank file, with hints that nudge rather than give the answer.
At `fast` and still finding it easy: offer a short test to skip ahead, rather than more of the same.

**Size.** **6–10 exercises** in every part with code: fewer is a *must fix*, just like too many. At most **5 questions per part**, **10 parts
plus the synthesis** (parts added later, §7, don't count), and **350 words of explaining** in a part. Code, output, the word box and
exercises don't count as words: never cut an example or an exercise to save space.
Set `"passMark": 0.75` on parts with 4 questions, so one miss still passes. A topic that needs more than 10 parts is two
lessons. If a part is too long, split it; don't squeeze it into bullet points. Going over is a *must fix*. A flat review has at
most 8 questions (a mixed check, §6, up to 12).

**Depth** (`teach_at`, the learner's choice for the area) sets how far down you explain. Never go below it;
anything deeper is marked optional ("Going deeper: …").

| If the depth is about… | the brief gives | questions ask | challenges | explain-back |
|---|---|---|---|---|
| using it | a recipe, 1–2 examples, the pitfalls | "which of these does X?" | fill in / small write | "when would you use X, not Y?" |
| how it works | a mental model (analogy) + examples that test it | predict the output; "what if…" | fix a bug caused by a wrong model | "what happens, step by step, when…" |
| why it's built this way | the problem, the constraints, the alternatives | "why does it…", "what breaks if…" | make the trade-off visible | "why this design, and what does it cost?" |
| building it | a spec for a minimal version | edge cases, complexity | the mini-implementation, in steps | "what rule does your version rely on?" |

## 4. Scaffold it, then make it automatic

Two jobs, in this order: help them do it at all, then help them do it without thinking.

### Scaffold: one step up at a time

| Step | They… | For example |
|---|---|---|
| 1 | **watch** it done | a worked example with its real output |
| 2 | **guess** what it does | "what does this print?" |
| 3 | **finish** it | one gap to fill |
| 4 | **fix** it | one mistake to find |
| 5 | **write** it with the steps given | the plan is there in plain words |
| 6 | **write** it alone | an empty box |
| 7 | **choose** it | a new problem, and nobody says which tool |

A part covers two or three of these steps for its one idea; the lesson climbs to 6 in the mix parts and to 7 in the synthesis.
- **Move up when it's easy:** right the first time, without a hint. Then take one support away, not all of them.
- **Stuck? Go down one step**, not back to the start, and not to an easier topic.
- Change **one thing at a time**: a new idea with familiar code, or a harder exercise with a familiar idea. Never both.
- Hints go from a nudge, to a question, to the first line. Never the whole answer.

### The exercises: about eight, one small step at a time

Reading and choosing answers feels like learning. **Typing it is what makes it stick**, and solving something is what makes them want
the next one. Never teach something with one exercise and then use it everywhere. For "turn typed text into a number":

| | Step | Example |
|---|---|---|
| 1–3 | **The same thing, new values.** Easy on purpose: this builds the habit. | read a number, add 1 · read an age, add 10 · read a price, take 2 off |
| 4–5 | **One small change** | read two numbers and add them · show the answer in a sentence |
| 6 | **Fix it**: the mistake people really make here | `age + 1` without `int()` |
| 7 | **Mix it** with something they learned before | with `len`, with an f-string, with a name that changes |
| 8 | **A tiny real thing, alone**: an empty box and a use they recognise | split a bill between friends |

- **Mark one or two `"repeat": true`** (usually 3 and 5): the ones that only do the same thing once more. The app makes them optional after two
  exercises right on the first run without a hint. Never mark the fix, the mix or the last one: those are what prove it.
- Each one is 1–5 lines and about a minute. **Doing the same thing again with new values is good**, not filler. Change the story each time.
- By number 4 they type whole lines, not one word in a gap. The last two start from an empty box.
- The answer must need the skill. If `print(8)` passes, add a second case with another value (`cases`, `docs/PROTOCOL.md`).
- Exact text matters, so keep it short. Punctuation shouldn't be the hard part of an exercise about numbers.
- Something they'll type every day (f-strings, `int(input())`, loops) also gets one or two exercises in **each of the next three parts**.
- **Writing them is its own job:** hand it to a separate agent (`roles/exercises.md`) once the parts are written. The checks are one line each.

### Automatic: use it again, and again, somewhere new

Understanding comes from the explanation. Automatic comes from **pulling it out of memory many times**. Plan for each core skill to
come back at least five times:
1. in its own part (quiz and exercise),
2. inside the exercise of a later part, without a reminder,
3. in a mix part,
4. in the synthesis, or in their own file,
5. in the next lessons, as an ordinary piece of something bigger. The app's reviews also bring back up to two old exercises a day to write again.

- **Same skill, new clothes.** Change the names, the data and the story each time, so they recall the idea and not the answer.
- **Small and often.** Eight one-line exercises build more than one long one.
- **Spread it out.** Again after a gap beats again right now. Remembering it on another day is the real proof.
- **It's automatic when** they write it from an empty box, first try, no hint, and it's no longer the part they think about.
- **Not automatic yet? Don't build on it.** Add a practice part with no new idea, only more turns with fresh examples.

### Words: name what they just did

They need the real words to read an error, search for help, and talk about code (in an interview, for example). Not knowing that `+` is an
*operator* makes someone who can code look like they can't.
- **Show it working, then name it:** *"You joined two strings with `+`. A sign that does a job like this is an **operator**. The two things
  beside it are its **operands**."*
- **One new word per part, two if they come as a pair** (operator and operand, argument and return value). Put them in the part's `words`
  (the page shows a small box), and explain them in the text too.
- **Then keep using it.** `./labctl words` lists every word so far and where it came back. Use the older ones in later parts, in a
  question ("which are the operands here?"), and in the explain-back. A word said once is forgotten.
- **The easy version first** (`principles.md` §1): what they need to use it today, true but not complete. Put what you left out in `later`, and
  the concept that goes deeper in `later_in`. When you write that lesson, start from the simple version they have, list the word again with its
  fuller meaning, and say what's *still* left.
- **Say the simple word first, the real one right after**, and be exact: *argument* isn't *value*, an *error message* isn't an *exception*.
- At most one question per part is about a word. The rest are about using the idea.
- For Python, the ones that matter early: string, function, call, argument, operator, operand, variable, assign, value, type, integer,
  float, convert, return, expression, condition, index, error message, exception.

### And around both
- **Why**: one line on how this serves *their* goal (`plan/target.md`).
- **Connect, and say so** ("this uses the loop from FND2"); set `connects` on the part.
- **Reviews**: fold one or two `fold_in_reviews` concepts into this lesson, tagged. It's empty when everything due was used lately.
- **A running project** (optional, agreed in onboarding) does much of this for you: each lesson adds a piece to it.

## 5. Write it

**It should feel good to read.** Someone tired at the end of the day should be able to follow a part without rereading a line.

**The flow of a part:**
1. **A situation with a problem in it** (2–4 lines): something concrete that what they know so far can't quite do.
   End on a real question. *"Which one is the tea? The list can't tell you."*
2. **The answer, shown first:** the smallest example that solves it, with its real output.
3. **What just happened**, in plain words. Point at pieces of the example. Name the new thing *after* they've seen it work.
4. **The next thing they'd ask:** why it works this way, what if it's missing, which one to use when.
5. **Again, twice:** two more small examples with new values and a new scene, each with its output. Then the word for it (§4).
6. **Where you'll use this:** one or two lines from real life or real software. *"A shop does this when you type how many you want."*
7. **The trap:** the one mistake people really make here, in the part's `trap` (the page shows wrong and right side by side). For a
   beginner in Python, pick from the list in `beginners.md` §5. Exercise 6 fixes the same mistake.
8. **"Remember"**: one line they could repeat to a friend.
9. **The question that leads to the next part**, in italics. *"But what happens when the key isn't there?"*

Vary it so ten parts don't read like a form, but keep the order: **curious first, then the answer, then the name for it.**

**How it reads:**
- **Simple English, always.** Many learners read in their second language. Short sentences, everyday words, no idioms. If a
  line needs rereading, it's too dense: split it, or leave something out.
- **Explain; don't list.** "`get` gives a default" is a note for someone who already knows it. Say what it's for, show it,
  say what happened, say when you'd choose it. Bullets are for real lists, never for teaching an idea.
- **One idea per paragraph**, 1–4 short sentences. Everyday words, and the real name for a thing once they've seen it work (§4).
- **A heading every few paragraphs**, 3–5 in a part. Each says what the section tells you ("Why there is never a second
  coffee"), not a category ("Details"). Reading only the headings should tell the story.
- **Code in small pieces**, 1–8 lines, each followed by its output and a sentence about it. Never two new things in one snippet.
- **Label every block:** ` ```python ` for code, ` ```output ` for what it prints, ` ```error ` for an error message. The page shows
  output as a dark screen, so nobody mistakes it for code. In an exercise, put the exact text the program must print in an
  `output` block; the page adds "Your program must print exactly this".
- **Trace it** when something changes step by step (a loop, a counter): walk through the first two or three turns.
- **One small world** for the whole lesson (a café, their project), so each example adds to a scene they already know.
- **Call back:** "it's the same problem you had with counting" ties a new idea to an old one.
- **Hooks are honest questions**, not slogans. "Get this automatic and half of every endpoint writes itself" sells; it
  doesn't make anyone curious.

**The quiz tests this part, narrowly.** First question an easy win; then the idea from another side; then the mistake people
make. Nothing from later parts, and nothing the part didn't say. Each `explanation` says why the right answer is right *and* why
the tempting wrong one is wrong. In a part with code, **one or two questions are typed** (`predict` or `short`): recognising the right
option is much easier than remembering it, so a quiz of only multiple choice looks better than it is.

**Mix parts and the synthesis:** a mix part says the plan in plain words, matches each step to the part that taught it, then
writes the code. Set `connects`. The synthesis is a new setting, where nobody says which tool to use.

Also:
- **Mistakes:** every `watching` line in `learner/mistakes.md` gets a `trap` (or a short "Watch out" note) and one question
  that targets it. A concept that isn't landing gets an extra part (§7).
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
- **Checking programs that print or read input:** use `output` or `cases` (`docs/PROTOCOL.md`), never hand-written `tests`. Write `tests`
  only for functions the learner defines.
- **Calling real services** (an LLM API, a web API): tests can't use the network, so write a small fake client in
  the real SDK's shape and say how it maps to the real thing; the real call is a step on their machine (below).
- **Connect it to real code.** The app's box is practice; real programs are files on their computer. End each lesson with a
  short "for real" step in their own file (`beginners.md` §3), and say where this shows up in real software. Rusty and
  experienced learners do this from the first lesson, in their own project folder.
- **Skills outside the app** (terminal, pip, git): if `next` offers one, do it in chat (`00-loop.md`) next time
  the learner is here, then `labctl concept <id> --status mastered`. Not as a lesson.

## 6. Mixed check

Every few lessons, a flat lesson with `"role": "review"`: 8–12 **new** questions across everything so far, in
mixed order (they must recognize *which* idea applies), mostly solid material plus a few shaky or due ones, three to
five small exercises: old basics written from an empty box, then one that combines two or three concepts.

## 7. The next parts, and changing the plan

When `next` says a lesson is running low, look at how the finished parts went, then write the next 2–4 planned parts in one file:
```
{"parts": [{"id": "PY3-p5", "title": "...", "brief": "...", "quiz": [...]}, ...]}
./labctl parts PY3 drafts/PY3-5-7.json       # fills in those parts; everything else stays as it is
```
The same file can add a part (a new id, and an `order` in between), take one out (`"remove": ["PY3-p6"]`), or bring the
`"synthesis"` once the last parts are written. Read the parts they've already done first, so the story, the examples and the
words carry on. A fresh reviewer checks each batch.

Whenever new results are in, look at how the finished parts went, then fix the ones they haven't started:
- **Not clear yet:** add a part (below).
- **Easy, and they say so too:** remove or merge the next steps they clearly know already. Keep the mix parts: they prove it.
- **Going well:** keep the plan. Good results on small steps are the plan working.
- **Flying** (code right on the first run in two parts in a row, and they don't call it hard): merge the next two easy steps into one, and make the
  next lesson shorter. Every part must still teach something new or mix something old.

Never remove or rename a part they've started.

### When something isn't clear: add a part

If they say a part was confusing, the wrong answers show one shared wrong idea, or a part failed twice, **add a small part
right after it**: the same idea from another angle (a new scene, a slower trace, the mistake itself), with fresh questions.
Give it its own id and an `order` in between (`PY3-p3b`, `"order": 3.5`) and add it with
`labctl parts`: everything they've finished stays finished. Keep the other parts' ids as they are. Fix the original
part too if its explanation was the problem.

### When a part fails twice

The flags show it. Replace its questions with fresh ones (`push --replace`), so a retake isn't just memory of the
last one. Suggest switching to something unrelated and coming back later. If it fails again, check the
prerequisites underneath (`labctl mistakes`) and teach those from a new angle. If the part itself is the problem
(too big a step, a confusing question), fix it with `push --replace`.

## 8. Check, review, push

**Author's self-check** (before handing over), the things validation can't catch:
- [ ] Every fact is right; every snippet and `predict` output was actually **run**, with the Python the app uses
      (`. app/find_python.sh; "$PY" -c …`; error messages differ between versions). No invented APIs.
- [ ] Every block is labelled `python`, `output` or `error`, and an exercise's `output` is exactly what its tests accept.
- [ ] Briefs use only headings, paragraphs, lists, code, **bold** and *italic* (no tables, links or images).
- [ ] MCQ wrong options are things a learner might believe; one clearly right answer; no trick wording.
      `accept` lists cover reasonable variants. Typed answers ignore big/small letters, so test those with an MCQ.
- [ ] Challenge prompts give the goal, inputs/outputs and an example; templates **fail** the tests; failure
      messages are plain words. Tests are pure computation: no network, no deleting files, timeouts ≤ 10s.
- [ ] The synthesis mixes the parts; it isn't the part questions again, and its challenges are **new problems**,
      not the brief's worked examples, so a pass shows they can transfer it.
- [ ] Positions of the right MCQ answer vary.
- [ ] From the first part with code on, every part has 6–10 exercises: the first three nearly the same, the last from an empty box.
- [ ] No exercise can be passed by typing the answer or changing the given values.
- [ ] Every part with code has 3+ examples, a line on where they'll use it, one named word in `words`, a `trap`, and a typed question.
- [ ] Read one part aloud. Anything you stumble on, or that sounds like reference notes, gets rewritten.
- [ ] Read all the headings and closing questions in order: they tell one story.

Then `./labctl validate --strict <file>` until it passes.

**Review:** a fresh reviewer (`roles/reviewer.md`) takes the lesson as the learner would and lists problems.
Whoever wrote it fixes every *must fix*; the tutor decides on each *consider* (a word in the journal is enough). One
round is normal. A substantial rework later (a new part, a new set of questions) gets a fresh review; small edits don't.

**Push** (the tutor):
```
./labctl push <file>                   # --replace to revise; progress is kept for unchanged ids
./labctl parts <lesson id> <file>      # later: fill in, add or remove parts (§7)
./labctl journal author "<lesson id>: <concepts>, <depth>, <pace> pace, <n> parts; <why now>"
```
`push` links the lesson to its tagged concepts in the curriculum and marks `todo` ones `active`. Then tell the
learner in one line what they'll be able to do after it.
