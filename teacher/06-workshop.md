# 06 · Workshop: make something real

**Goal:** they use several skills together to make one thing they really want, in the form their goal needs.
**Output:** a lesson with `"role": "workshop"` pushed, and a journal line with action `workshop`.

**The form is free; the principle isn't** (`principles.md` §7, "Use it for real"). A workshop in the app is the usual way. If they have a real thing to do this week (an email, a bug, a decision), that is the workshop: help them do it in chat, and record what it showed with `./labctl assess`, then `./labctl journal workshop`.

Lessons make each piece solid. A workshop shows what the pieces are *for*, and whether they can join them. **Joining is a skill of its own:** someone can pass every exercise on `if` and on lists, and still not know where to start.

## When

`next` says `workshop` when one of these is true:
- **The tree says so.** A workshop is a place in the tree, `"kind": "workshop"`, and its `prereqs` are the skills it mixes. It comes up when they've all been taught.
- **It's been a while.** Three lessons finished since the last one, and at least three skills are solid.

Use only what's under `solid` (the ones never `mixed_before` first). **Everything in it is already theirs, so the one new thing is putting it together.** Something in `not_ready` would make two new things at once: leave it out, or wait.
Not the right moment (an exam tomorrow, they're tired of big things)? `./labctl journal workshop "not now: <why>"`, and it comes back after three more lessons.

## What: shaped like the real thing

Ask one question: **when they've reached their goal, what will they actually be doing?** `used_for` in their profile says it. Make a small version of *that*.

| They came for | A workshop is | The last step, alone |
|---|---|---|
| **programming** | one program that grows: a café bill, a quiz for a friend, a tracker for their own habit | a new feature nobody explained |
| **an exam with problems** (CAT, JEE, GATE) | one long problem or one set, where the first job is to see which tool each step needs | a new one of the same size, like in the paper |
| **an exam with written answers** (UPSC, law) | one answer: what does the question ask, points, facts, order, the whole answer | a new question, with the real clock |
| **their work** | a piece of their own work made better with the new idea: measure it, decide, write down why | the decision, and what would change their mind |
| **a language** | one real situation: a letter, a phone call, a complaint | the same situation with something unexpected in it |
| **understanding something** | one big question taken apart with numbers, then explained to a friend | a claim they haven't seen: what's true in it? |

- **Work:** use *their* thing, not an invented company. Learning about compression, and they build memory for an AI agent? Compress their own stored notes. What shrinks most is what they say again and again. Then they decide what the agent should forget.
  The idea has to change something they do. Say where the link is only a comparison, and not proven.
- **An exam:** practice tests and past questions stay in the Exam part of the app (`09-exam.md`). A workshop is the step before: joining skills slowly, without a clock, until the last step. Never call an invented question a real one.
- **More than one goal, or none of these?** Make your own row. The same question always works. More examples, and what we don't teach: `subjects.md`.

## Make them want it

They should want to *have* the thing, before they know what it teaches.
1. **Start with someone's real problem,** theirs if you can. Notes, `used_for` and `project_ideas` tell you what they care about. Two good ideas? Ask them which.
2. **Show the finished thing first.** A run of the program, the finished page. "You'll have this at the end."
3. **Something works after step 1,** and every step adds something they can *see*. No step is only preparation.
4. **It could really be used.** Would they show it to someone? If not, find a better one.
5. **The last step is theirs:** `"kind": "own"`. They change it any way they like.

The café bill in `teacher/templates/example-workshop.json` is the standard.

## How: help that fades

8–15 steps; 5 is enough for a small one, and more than 20 is two workshops. First write the finished thing, then cut it into steps.

| Steps | You say | Hints |
|---|---|---|
| first third | exactly what to add, and where | two |
| middle | what it should do now, not how | one |
| last two or three: `"alone": true` | what the person wants | none |

**This is the point of it.** Small steps all the way feel great, and then they can't make anything by themselves. At least one step they do alone needs **two skills or more at once**.

**The right size:** they should get the steps they do alone in one to three tries, after thinking. Last time all of them right at once, and "too easy"? Start the steps without help earlier. Four tries or more? Make the jump smaller, or mix fewer skills.

- **Tag every step** with the skills it uses (`concepts`). Then a hard step says which skill to look at.
- **Code:** the first step has a `template`. Leave it out of the later ones, and the page puts their own program in the box. The output of each step is the whole program's, so each `solution` is the whole program so far.
  Let one step break it ("type 0 and see what happens"), and the next one fix it.
- **Written work:** `"kind": "text"`, with `look_for` (2–5 things they can check themselves, like "has one number in it", never "is well written") and `model`, one good answer they see after sending theirs.
  `minutes` only where the real thing has a clock. Work done outside the app counts too: they paste what came out. Example: `teacher/templates/example-workshop-writing.json`.
- **Sums:** a `quiz` comes before the steps. For one long problem, let them write the steps of their solution as `text`.

Format: `lesson-format.md`. Then the same as any lesson: a fresh reviewer, `./labctl validate --strict`, `./labctl push`, and
```
./labctl journal workshop "<what they make>: mixes <skills>; because <why they'd want it>"
```
**Plan the next one in the tree,** so the lessons lead somewhere:
`{"add": [{"id": "make.cafe-bill", "kind": "workshop", "title": "A café bill that splits itself", "can": "…", "track": "PY", "prereqs": ["py.lists", "py.if", "py.f-strings"]}]}` with `./labctl tree --apply`.

## Afterwards: did the mixing work?

`next` (`adapt`) gives you `workshops`. Passing the steps with help shows little. Look at the ones they did alone.

| You see | It means | Do |
|---|---|---|
| `can_combine: true` | they can join these skills | say what they can now make. Mark the workshop's id, and skills that were only waiting for proof, `mastered` |
| a hard step, its skills `fine by itself` | each piece is there, the joining isn't | not the lesson again. Another small mix of the same two or three skills, in a new story |
| a hard step, one skill `also shaky by itself` | the piece underneath is weak | that skill is the next lesson (`04-author.md` §6) |
| fine with help, stuck alone | they follow well, but don't start by themselves | next time, give less help earlier. Ask "what would you do first?" |

**`read_and_answer`: their written work. Read all of it, and answer in chat the same day.** Ticking a box isn't proof: you decide if it's there. Say one thing that works (quote it), and the one change that matters most. Let them try that change.
Then `./labctl assess <skill> --note "<what their text showed>"`.
