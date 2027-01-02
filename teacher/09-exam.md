# 09 · Exams: find out what it takes, then train for it

For a goal like "ace CAT", "JEE" or "GATE CS". The idea in one line:

> **Break every real question into the skills it needs. Make each skill automatic, in order. Then the question is easy.**

- **The tree comes from the questions.** Real papers show what's needed. If a question needs a skill that isn't in the tree, the tree is missing a skill.
- **Nothing is built on something shaky.** The app opens a past question only when every skill it needs is ready.
- **Active, not passive.** They're solving within the first minute of every part. Reading is short, and only to make the next try possible.
- **Narrow, then wide.** One skill on easy numbers → until it's quick → exam questions on that skill → questions that mix skills → timed tests.
- **Never stuck.** When one branch is hard, another one is open.

**Set `"exam": "JEE Advanced 2027"` in `learner/profile.json`** during onboarding. `next` then says `research` until §1 is done.
The areas in `plan/target.md` are the exam's subjects; finish that file first, as always.

## 1. Research the exam, and how to teach it

Search the web. Trust in this order: the exam's own site (bulletin, syllabus, official papers and keys) → well-known coaching sites → toppers and forums (how it *feels*, not facts).
**This year's rules:** patterns change. Can't confirm something? Say so; never guess.

**`plan/exam.json`** (copy `teacher/templates/exam.json`, check with `./labctl exam`): sections with questions, minutes, marks, `negative`, and `tracks`; `locked_sections` if each has its own clock;
the goal in marks; a link and date for every fact.
Marks differ by question type? Say so with `types`, e.g. JEE Advanced's several-right-answers questions:
`"types": {"multi": {"marks": 4, "negative": 2, "partial": 1}}` (`partial`: for each right choice, if none are wrong). One odd question can have its own `marks`, `negative`, `partial`.

**`plan/exam.md`**, one page in plain words:
1. **What decides the result?** Depth, accuracy, speed, choosing what to skip, stamina: usually one or two. Say which, and how you know.
2. **What comes up most?** Count topics over the last 3–5 papers (fetch them now: §2). Counting beats opinion. Counted fewer? Say how many.
3. **What must be automatic?** Minutes divided by questions. If that's two minutes, everything they have to work out from nothing is lost time.
4. **How is each subject best learned?** They differ: maths is methods and recognising types; physics is drawing the situation and choosing the law; organic chemistry is patterns and memory; reading is
   daily practice with hard texts; CS theory is precise definitions and tracing. Look up what strong teachers and toppers of *this* exam do, keep what fits the ideas above, and write two lines per subject.
5. **What do strong candidates do in the exam itself?** Order, what they skip, when full tests start.

Tell the learner the short version, with where they stand. `./labctl journal research "<the main finding>"`.

## 2. The question bank

**Get the papers.** Free, public pages only, official ones first: `./labctl bank fetch <page> --every --match 2023` takes every paper a page links to (`--list` only shows them); `bank fetch <link>…` takes single files. They land in the course's `papers/` with their links. Aim for every paper of the last 5 years, more if the
pattern hasn't changed. No logins, no paid material, no leaks.
**A site blocks programs?** `fetch` tells you which links. Try another free source first. If there is none, ask the learner, with the exact links: *"This site only opens in a browser. Could you download these
two files? Desktop is fine. Tell me when they're there."* Then `./labctl bank fetch ~/Desktop/<file> --link <its link>`. Look only for the files you asked for. Ask once, for a few papers that matter, not for twenty.
Can't open a PDF? It needs a PDF reader (`poppler`, or `pypdfium2` in a temporary Python environment): ask before installing anything. Look at the page as a picture too: extracted text loses powers, fractions and signs.

**Turn them into questions.** One paper is one job, for a fresh subagent if you have them: `roles/tree-matcher.md`. Then:
```
./labctl bank add drafts/cat-2023-slot-1.json   # checks every question; nothing is added until all pass
./labctl bank                                   # what's there, by skill and level
```
- **`concepts` is the important field.** The main skill first, then *every* other skill the question needs, down to the basics ("percentages", "solve a linear equation"). This decides when it opens.
  Solve it yourself and write down each thing you had to know. No skill says it? Write the step in `missing`; the question stays closed until the tree has it (§3).
- **Never make up a past question.** `"past"` means you read it at that `url`, for that exam and year. Keep its exact wording, options and order. Written, shortened or changed by you is `"practice"`. Mixing them up is lying to someone who trusts you.
- **Check every answer:** the official key, or solve it without looking and compare (cover the answer if the paper prints it). They disagree and you can't see why? Leave it out. A wrong key does more harm than a missing question.
- **`level`** for this exam: 1 easy, 2 typical, 3 hard. **`seconds`**: what a strong candidate needs. **`explanation`**: how to *recognise* it, then the working, then the faster way.
- **Hold back** the newest two papers (`"hold": true`) once you have five or more, so test scores mean something. With fewer, hold one or none.
- **A range is right?** `number` with `tolerance`: 0.32 to 0.34 is `"answer": 0.33, "tolerance": 0.01`. **Matching lists** are `mcq` if the exam gives the combinations. Two answers accepted: skip it.
- **Sets** share the same `set` and `context`. **Figures** can't be shown: describe one fully in words, or skip the question and say how many you skipped.
- **Maths:** `\\( x^2 \\)` in a line, `\\[ … \\]` on its own, in LaTeX. Tables with `| a | b |`. Look at a few in the app.
- It's for this learner only. It stays in their course folder: never in a public repo, never shared.

## 3. The skill tree

`03-plan.md`, plus:
Build it the way `03-plan.md` says ("A strong tree"): build, match papers, grow, split what comes next. The bank and the tree make each other better. On top of that:
- **Subjects stay separate:** give each track a `"subject"` (`"Physics"`), with a few tracks per subject (Mechanics, Electricity). `next` offers one skill from each, so they can alternate.
- **Foundations are shared:** one track for what several subjects stand on (percentages, equations, graphs, logarithms, vectors). Taught once, a prerequisite everywhere.
- **`weight`** on every concept (`"weight": 12`): about what share of the marks needs it directly, from your count.
- **Speed skills are skills:** "Fractions, decimals and percentages without thinking" is its own concept with a drill, early. So is "Which questions to skip", before the first tests.
- **Old papers are useful, new ones decide.** Take questions of any age for practice if the topic is still in the syllabus. Take the pattern, the weights and the difficulty from the last five years.

`./labctl exam` shows how many real questions they could try today, and **which skill opens the most new ones**. That, with `weight`, is how you choose what's next.

**Find their edge with the tree.** Don't test 200 skills. In each branch, start in the middle: right and quick → what's under it is `tested_out` too, go up; wrong or slow → go down.
About 25 questions place someone. Unsure about one? Leave it `todo`: a skill they know goes by in minutes.

## 4. One skill, from new to automatic

| Stage | What they do | Move on when |
|---|---|---|
| **Learn** | the lesson: the idea and its words first, slowly, one small step per part | they do it alone |
| **Automatic** | a drill: many easy ones, new numbers every time | right and fast (the app checks) |
| **Narrow** | past questions on this skill | about 4 of 5 right |
| **Wide** | past questions that mix it with others; nobody says which skill | right, near exam time |
| **Keep** | it comes back inside later skills, in reviews and in tests | – |

The app runs the last four. You write the lesson, the drill and the bank.

**Lessons** as in `04-author.md`. Without code, the questions are the exercises: 6–10 per part, at least half typed (`number`), from nearly-the-same to exam-like. Match `teacher/templates/example-lesson-maths.json`. The parts of a lesson, in order:
1. **What it is.** A problem from life that needs it (`04-author.md` §5), then its words (ratio, part), then the smallest question there is. Also when the placement check says they know it: **one right answer shows they found
   the answer, not that they own the idea.** They can skip a part they know in one tap, so nobody is held up.
2. **The plain way,** worked out in full: numbered steps, one thing per step, every calculation written, nothing done in their head, and a check at the end. Two of these before the first question.
3. **The fast way,** set next to the plain way on the *same* question, so they see why it works. And *when it fails*.
4. **Exam questions,** last. Show one at the start of the lesson if it makes them curious, as "you'll solve this by the end", never as the way in.

**One step, one part.** Solve a typical question and write down every step your head takes. Each step is a part, practised until it's quick, before the next. The last ones are
**"which kind is it?"** (no solving, similar questions side by side: that is what makes it feel automatic) and then all of it together.

**Inside a part:** the idea, slowly → `examples`: 3 or more, one line per step (the app shows them line by line, and more on request) → the rule, after an example → `trap` → 6–10 questions on only that step → its `drill`.
Copy `teacher/templates/example-lesson-maths.json` and `drills-ratios.json`.

**Drills** can make their own exercises, as many as needed:
```
{"id": "percent-of", "title": "Percent of a number", "concept": "num.percent-of", "seconds": 6,
 "make": {"let": {"p": {"pick": [10, 20, 25, 50, 75]}, "n": [4, 60], "x": "n * 4"}, "if": "p * x % 100 == 0", "ask": "[[p]]% of [[x]]", "answer": "[[p * x / 100]]"}}
```
`let`: a range `[4, 60]`, a `pick` list, or a sum. Usable: `+ - * / // % **`, comparisons, `abs min max round gcd lcm sqrt comb fact log`, and `sin cos tan` in degrees. For fixed facts use `"items": [["1/8 as a %", "12.5%"], …]`.
Ready-made: `teacher/templates/drills-arithmetic.json` (change `concept` to your ids).
- **How much practice is up to them:** a round ends early when the first eight are right and fast. Struggling ones come back more.
- **The goal is the standard for that skill,** and typing is included: a fact they should just know, 5–6 seconds; one small calculation, 8–10. Too strict and everyone looks slow. Check it: could someone good at this
  do it in half that? Drills work in every course, not only for exams: they show up in Practice, one round a day (`./labctl bank add <file>` with only `"drills"`).
- **Stuck** (the app says so: three weak rounds, over two days or more, hardly quicker): don't teach the same thing again, and don't lower the goal. Look at `hard`, the ones that were slow:
  - they share a step (3/12, 5/12, 7/12 → the table of 12) → that step is its own skill. Is it in the tree? If not, add it under this one (`./labctl tree --apply`, `03-plan.md`), with its own small drill
    and, if they don't understand it, a short lesson. The app offers the lower drill first by itself.
  - nothing in common → too much at once. Split the drill: 6–8 facts first, then the rest.
- **Understand first, then fast.** Why 1/8 is 12.5% before drilling it. **Accuracy before speed.**
- One small skill per drill, and only drills the exam needs. Not everything is a drill: judging an argument isn't.

**Joining skills** before timed tests: a workshop (`06-workshop.md`). For written papers it's the main way to practise: one whole answer, built slowly, then a new question with the clock.

## 5. Tests, and what to do with them

Section tests from the first few skills on (the app uses only open questions). Full tests once most heavy skills are ready, then regularly.

After a miss they can tap what happened, or write it in their own words: `adapt` lists it as `what_happened`, with the skills that question needs. **Their words come first.** "I didn't
see that the triangles are similar" names a skill better than any score. Then place it on the tree:
- It names a step the tree has → that skill isn't solid, whatever its numbers say. Practise or teach *that*, not the whole topic.
- It names a step the tree doesn't have → add it (`missing` on the question, then `03-plan.md`).
- **Guessed** and right counts as not known; the app already does that. **Small mistake:** the skill is there. Don't teach it again.
- They may be wrong about why. "Small mistake" three times on one skill is not a small mistake. Look at what they answered, and ask.

`adapt` shows `exam`: the most marks to gain, what opens the most questions, and what the last tests cost. Read *why* marks were lost; the cure is different:

| Lost because | Do |
|---|---|
| didn't know how | find the exact skill underneath; teach that |
| it needed a skill nobody listed | add it to the tree, and to that question |
| knew it, made a slip | the same slip twice → `learner/mistakes.md`, and a quick check to build in |
| right, but slow | a drill, or the faster way. Until most right answers take under 1.5 times the target, the skill isn't `solid` and questions that mix it stay closed |
| guessed wrong | when to leave it: is the gain bigger than the likely loss? |
| never reached it | choosing: easy ones first, a limit per question |

Change one or two things, not ten. Tell them one thing that got better, with the number.

**Be honest about where they are.** The score, the goal, the gap. Don't promise a rank.
