# 05 · Adapt: read what happened, decide what changes

**Goal:** turn what the learner just did into decisions: what they've got, which mistakes to fix, whether to
change pace, and what they asked for.
**Output:** curriculum statuses updated, `learner/mistakes.md` and `learner/notes.md` updated, the profile's pace
changed if warranted, messages handled, and **a journal line with action `adapt`**. `next` keeps returning
`adapt` until that line exists.

## 1. Gather

```
./labctl brief            # skip if you already ran it this session
./labctl mistakes         # wrong answers (with what they typed) and failing runs, by concept
./labctl mastery          # facts per concept
./labctl outbox
```

`./labctl report --since <date>` has the full detail if you need it.

`workshops` in `next --json`? It shows whether they can join their skills, and it may hold written work that waits for your answer: `06-workshop.md`, "Afterwards".

## 2. Find the mistakes to avoid

The wrong answer tells you what they think. For each one in `labctl mistakes`:

| Looks like | Means | Do |
|---|---|---|
| wrong once, right on the retry or a similar question | a **slip** | nothing |
| the same wrong idea twice, or on two different questions | a **misconception** | add it to `learner/mistakes.md` |
| the same error in code across runs (e.g. `TypeError: can only concatenate str`) | a **misconception** | add it |
| 4+ runs on an exercise, or the same kind of typing slip in two exercises | they understand it, but their **hands** don't know it yet | more turns: 2–3 easy exercises on exactly that in each of the next parts, or a practice part (`04-author.md` §7) |
| `left for later` in the flags | that step was too big | don't reteach everything: add one easier exercise just before it, in the next parts |
| wrong everywhere in one concept | the concept didn't land | reinforce it (step 3) |
| `questions_without_code` in `next` | we forgot to show the code; the page no longer asks it and it doesn't count | add the `code`, give the question a **new id** so the old answers stay out, `push --replace` |
| wrong on a question they should have got | maybe a **bad question** | reread it; fix it with `push --replace` |

One line each in `learner/mistakes.md`:

```
- [watching] `input()` gives text, so `input() + 1` fails. Seen: PY3-p2-q4 answered "6"; PY3-p2-c1 TypeError x3. Fix: PY4 warm-up.
```

`watching` → `fixed` once they get it right twice, on different days or in later lessons, on items they hadn't seen (say where).
Don't build a misconception from one odd answer either: wait for the same wrong idea twice. The next lesson
addresses every `watching` line: a short *"Watch out"* note in the brief and one question that targets it.

## 3. Decide, per concept they touched

Read the facts (first try, latest answers, review results, runs, how long right answers took, chat-check notes) and judge.
**Time tells you if it's automatic:** `mastery` lists the seconds of the latest right answers, oldest first. Getting shorter: it's settling. Right but still slow for them: more easy practice, no new
teaching. Compare them with themselves, never with others, and never tell a beginner to hurry.

**Lesson still in progress?** Adjust the parts they haven't started: add, merge or remove (`04-author.md` §7), and update
`plan/outlines.md`.

- **Got it** → `./labctl concept <id> --status mastered`, but only when it **held up later**: right again later
  (a review, or a later lesson using it), on questions or code they hadn't just seen, without a struggle.
  They can do what the concept's `can` says, alone.
  For code, they must have **written** it in several exercises, some from an empty box. Right answers in a quiz alone never count.
  Doing well on the day it was taught means "getting there", not mastered. A retake of the same questions
  doesn't count. Chat replies you didn't actually receive never count.
- **Getting there** → leave it `active`; reviews and later lessons will firm it up.
- **Not landing** → keep it `active`. Still inside the lesson: add a small part right after the one that didn't land
  (`04-author.md` §7). Lesson already finished: a short `review` lesson (`04-author.md` §6), before anything that stands on it. Either way, explain it **from a different angle**
  (new example, new analogy) with fresh questions.
- **Not sure?** Ask one question in chat, or run a short check (`08-check.md`).

Write the evidence in the journal line, briefly.

## 4. After a finished lesson: is this still the best path?

The skill tree matters more than any one lesson: a great lesson on the wrong skill is wasted. When `next` shows `tree_check`, ask these about the
skills in `ahead` (the next five; leave the far end rough, you'll know more by then):

| Ask | If so |
|---|---|
| Can they **not** yet do the finished skill's `can`, alone? | keep it `active`. If something next needs it, `next` makes it the next lesson |
| Did they struggle because a skill is **missing** from the tree, or buried inside another one? | add it, before the first skill that needs it |
| Is one of them **too big**? It has two different `can`s, or the last lesson like it needed extra parts | split it |
| Do they seem to **know one already**? They used it unprompted, or say so | a short test; if they can write it, `tested_out` |
| Does one **no longer help** the goal in `target.md`, or do they want something else sooner? | move it, or `skipped` with the reason |

**Most of the time the answer is "no change", and that's a good answer.** Keep it steady:
- Change something only when **two things point the same way**: two exercises, two lessons, or a result and what they said. One bad day isn't a reason.
- **At most two changes** at a time. Never touch a finished skill, and never rename an id.
- **What a skill is stays; where it sits may move.** Links and order are best guesses, so fix one when a result proves it wrong (`./labctl tree --apply … --because`). Don't reorder for neatness.
- **Small changes: just do them**, and tell the learner in one sentence why ("I'm adding a short lesson on sums, because you'll need it for prices").
  No change: say nothing. **Big ones** (a new goal, a whole area added or dropped): ask first (`03-plan.md`, "Re-planning later").

Then one line, every time, so it isn't asked again until the next lesson is finished:
```
./labctl journal tree "no change: py.for next, nothing shaky"
./labctl journal tree "added py.sums before py.booleans: PY3-p9 and PY3-p10 both stuck on the sum, not on input()"
```

**For an exam,** `next` also shows `exam`: where the most marks are to gain, and what the last tests cost. It decides what to do next as much as the tree does: `09-exam.md` §5.

## 5. Decide the pace

Use `pacing.md`. In short: small steps, only when results and feel agree or repeat; when they disagree,
find out (mistakes, one question) before changing anything. Pace can differ by area: reinforce one weak
area rather than slowing everything.

## 6. Messages

- A request with a note: fold it into the plan (move a concept earlier, add one). If it changes the
  goal, update `plan/target.md` with the learner, then the curriculum.
- Mark each handled: `./labctl outbox --done <file>` (or `--done-all`).

## 7. Record

Add anything you noticed about them as a person to `learner/notes.md` (dated). Then:

```
./labctl check
./labctl journal adapt "<concepts → mastered/reinforce, with the evidence>; mistakes <new/fixed>; pace <old→new or unchanged> because <facts + feel>; <messages handled>"
./labctl next
```

## When `next` says `complete`

Every concept is done. Congratulate them with specifics (what they can do now that they couldn't at the start;
show an early and a recent program of theirs). Then check the target's "Done when": offer the final
check (`08-check.md`, ideally run by an examiner), a capstone project, going deeper in their favourite area, or a new goal.
