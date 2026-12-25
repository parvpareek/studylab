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
| wrong on a question they should have got | maybe a **bad question** | reread it; fix it with `push --replace` |

One line each in `learner/mistakes.md`:

```
- [watching] `input()` gives text, so `input() + 1` fails. Seen: PY3-p2-q4 answered "6"; PY3-p2-c1 TypeError x3. Fix: PY4 warm-up.
```

`watching` → `fixed` once they get it right twice, on different days or in later lessons, on items they hadn't seen (say where).
Don't build a misconception from one odd answer either: wait for the same wrong idea twice. The next lesson
addresses every `watching` line: a short *"Watch out"* note in the brief and one question that targets it.

## 3. Decide, per concept they touched

Read the facts (first try, latest answers, review results, runs, explain grade, chat-check notes) and judge:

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
  (`04-author.md` §7). Lesson already finished: a short `review` lesson. Either way, explain it **from a different angle**
  (new example, new analogy) with fresh questions. If something coming next relies on it, do this first.
- **Not sure?** Ask one question in chat, or run a short check (`08-check.md`).

Write the evidence in the journal line, briefly.

## 4. Decide the pace

Use `pacing.md`. In short: small steps, only when results and feel agree or repeat; when they disagree,
find out (mistakes, one question) before changing anything. Pace can differ by area: reinforce one weak
area rather than slowing everything.

## 5. Messages

- **Request next** with a note: fold it into the plan (move a concept earlier, add one). If it changes the
  goal, update `plan/target.md` with the learner, then the curriculum.
- Mark each handled: `./labctl outbox --done <file>` (or `--done-all`).

## 6. Record

Add anything you noticed about them as a person to `learner/notes.md` (dated). Then:

```
./labctl check
./labctl journal adapt "<concepts → mastered/reinforce, with the evidence>; mistakes <new/fixed>; pace <old→new or unchanged> because <facts + feel>; <messages handled>"
./labctl next
```

## When `next` says `complete`

Every concept is done. Congratulate them with specifics (what they can do now that they couldn't at the start;
quote their first and latest explain-backs if you have them). Then check the target's "Done when": offer the final
check (`08-check.md`, ideally run by an examiner), a capstone project, going deeper in their favourite area, or a new goal.
