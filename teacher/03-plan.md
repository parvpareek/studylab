# 03 · Plan: the curriculum

**Goal:** an ordered map of concepts that gets this learner to their goal, approved by them.
**Output:** `plan/curriculum.json` with `"status": "approved"`, `./labctl check` passing, a journal line.

## Inputs

- `plan/target.md`: the goal, the areas with the depth the learner chose for each, not now, done when.
- `learner/profile.json`: time, background, style.
- `./labctl report` and `./labctl mastery`: placement results, if a placement check ran.
- Lessons already in the course (`./labctl inbox`), e.g. from an installed pack. Reuse them where they fit
  by listing their ids in a concept's `modules`.

## Build the concept map

A **concept** is one topic that gets its own lesson: ten small parts by default.
A skill they'll type all the time (f-strings, basic sums, `if`) is its own concept, never a line inside another one.
"Dictionaries" is a concept; "dictionaries, lists and grouping data" is several, so split it; "the `get` method" is one
part of a lesson, not a concept.

- **`can`: one sentence, for every concept.** What they can *write or do alone* when it's learned: "Ask for a number, do a sum with it, and print
  the result". Not "understands types". If you can't write it, the concept is too vague or too big. It's what the lesson builds up to,
  what exercise 8 looks like, and how you decide it's learned.
- **`words`: the terms this lesson introduces**, 2–5 of them. Put a word where they **first use the thing**, never earlier and never as a list to
  learn. A word that gets deeper later belongs in the later concept too (*ValueError* when converting; *exception* when catching).
- **15–60 concepts** for a full goal, as many as the depth they chose really needs.
- **Tracks = the areas in `target.md`**, one each, with a distinct color and the learner's chosen depth in
  plain words (`"depth": "get things done: write and debug scripts yourself"`). Every concept belongs to an
  area; a concept that serves no area doesn't belong in the plan.
- **Order = teaching order.** List prerequisites before the concepts that need them; `check` enforces this.
- **Prerequisites are what it really needs**, not just what comes before it in the list. f-strings need variables, not sums. A plan where everything
  waits for the one before it can't move on when one thing is hard.
- **Split what's crowded:** True/False, then `if`; `for`, then `while`. **Skip what isn't needed yet:** a concept comes just before something uses it.
- **Every 5–8 concepts, let them build something of their own:** a concept with no new ideas, only a loose request ("make a small quiz") that they
  turn into steps and then a program. Fewer, longer parts are fine here: choose, plan, build, break it, improve it.
- **Depth** comes from the concept's area. Add a `depth_note` only where a concept needs something different,
  e.g. a prerequisite that something the learner chose deep relies on ("deeper: how data moves through
  functions, because RAG builds on it"). If they keep asking "why?" later, offer to go deeper (update `target.md`).
- **Status from the placement check**:
  - `tested_out`: strong evidence they know it, e.g. all its placement questions right and no "I don't know".
    For programming, they must also have **written** it (a placement challenge), not only picked the right answer.
  - **Rusty learners:** concepts they recognized but couldn't write fluently stay `todo`, but the lesson
    goes faster (`04-author.md` §2). Also list what has changed since they learned it (e.g. f-strings, venv)
    as new concepts, and put old habits in `learner/mistakes.md` as things to unlearn, with the modern way.
    Be conservative: one right answer is not enough.
  - `todo`: everything else.
  - `skipped`: not needed for this goal; keep it in the map so the reason is visible.
- **Ids**: lowercase, dotted, stable: `py.functions.closures`. Lessons tag questions with these ids, so never
  rename a concept that lessons already use.

Start from `teacher/templates/curriculum.json`, or `curriculum-beginner-python.json` for a beginner in Python.

## Get approval (in conversation)

Show the plan in chat, short:
1. The goal in their words, and what they'll be able to do at the end.
2. Each track with its first few concepts, and what you skipped or marked tested-out and why.
3. The first milestone: the first real thing they'll be able to do, after the first few lessons.

Ask what to change. Edit, then set `"status": "approved"` and `"approved_at": "<ISO UTC>"`.

```
./labctl check
./labctl journal plan "<n> concepts in <tracks>; tested out <…>; first milestone <…>"
./labctl next
```

## Outline the first lessons

Once approved, write `plan/outlines.md`: the list of parts for the first **three** lessons, ten very small steps each
(`04-author.md` §1). Show the learner the first list, so they can see the whole path before starting.

## Re-planning later

The first tree is a good guess. After every finished lesson you check the next few skills against what really happened (`05-adapt.md` §4).

`05-adapt.md` may change statuses, depths, or order. Bigger changes, such as a new goal,
go back through this playbook: set `"status": "draft"`, revise, and get approval again.
