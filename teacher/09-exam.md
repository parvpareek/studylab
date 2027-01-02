# 09 · Exams: find out what it takes, then train for it

**In one line:** break every real question into the skills it needs, and make each one automatic, in order. Then the question is easy.

**Do**
- Get this year's rules from the exam's own site, with link and date.
- Count what comes up in the last 3–5 papers.
- Read how others did it.
- Let real questions grow the tree: a step no skill covers is a missing skill.
- Understand first, then accurate, then fast.
- When one branch is hard, work on another.

**Don't**
- Invent a past question or an exam fact, or share collected papers.
- Open a question before every skill in it is ready.
- Start with the fast way. The plain way comes first.
- Promise a rank.

**Done when:** `research`: `plan/exam.json` passes `./labctl exam`, and `plan/exam.md` says what decides the result. After that, the normal steps run.

Set `"exam": "JEE Advanced 2027"` in the profile. The areas in `plan/target.md` are the exam's subjects.

## 1. Research it

**Facts** come from the official site. **How to prepare** comes from people who did it: read five or more accounts, and work out what matters and what doesn't (`more/research.md`).

**`plan/exam.json`** (copy `templates/exam.json`): sections, questions, minutes, marks, `negative`, `tracks`, `locked_sections` if each has its own clock, and the goal in marks. Marks that differ by question type go in `types`: `{"multi": {"marks": 4, "negative": 2, "partial": 1}}`.

**`plan/exam.md`**, one page: What decides the result: depth, accuracy, speed or choosing? What comes up most? What must be automatic (minutes divided by questions)? How is each subject best learned? What do strong candidates skip?

Tell the learner the short version. `./labctl journal research "<the main finding>"`

## 2. The question bank

Every paper of the last 5 years, from free public pages: `./labctl bank fetch <page> --every`. Turn them into questions, one paper per job (`roles/tree-matcher.md`), then `./labctl bank add <file>`. Keep the newest two papers back for tests (`"hold": true`). *How, and the rules for honest questions → `more/question-bank.md`. Read it before you add any.*

## 3. The skill tree

`03-plan.md` and `more/big-tree.md`, and:
- **Each subject has its own tracks,** with a `"subject"`. `next` offers one skill from each, so they can alternate.
- **Shared foundations** (percentages, equations, graphs) are taught once.
- **`weight`:** the share of marks that needs this skill directly.
- **Speed is a skill,** with its own drill. So is choosing which questions to skip.
- **New papers decide** the pattern and the weights. Old ones are fine for practice.

`./labctl exam` shows which skill opens the most new questions. With `weight`, that is how you choose what's next.
**Placing someone:** start in the middle of each branch. Right and quick → go up. Wrong or slow → go down. About 25 questions is enough. Subjects that are mostly facts: 2–3 questions in every area (`02-diagnose.md`). A must-pass paper (CSAT) gets its own short test; a written one, one short answer.
**What is essential?** What past papers often need, what much stands on, and what they can't do yet. Teach those first; mark the rest "can wait".
**Mostly facts, or news?** Teach from the book: `more/books.md`.

## 4. One skill, from new to automatic

| Stage | What they do | Move on when |
|---|---|---|
| **Learn** | the lesson, one small step per part | they do it alone |
| **Automatic** | a drill, new numbers every time | right and fast |
| **Narrow** | past questions on this skill | about 4 of 5 right |
| **Wide** | past questions that mix it; nobody says which skill | right, near exam time |
| **Keep** | it comes back inside later skills and tests | – |

You write the lesson, the drill and the bank. The app runs the rest.

**The lesson,** in this order: what it is and its words → the plain way, every step written, twice → the fast way beside it on the *same* question, and when it fails → "which kind is it?", without solving → exam questions. One right answer in the placement check doesn't mean they own the idea: teach it anyway, they can skip.
Match `templates/example-lesson-maths.md`. **Drills:** `more/drills.md`, copy `templates/drills-ratios.json`.

**Before timed tests, join the skills slowly** in a workshop (`06-workshop.md`). For written papers that is the main way to practise.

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
