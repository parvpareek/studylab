# 02 · Diagnose: a short placement check

**Goal:** find out what the learner already knows, so the plan neither repeats what they know nor
skips what they don't. Self-reported background is a starting guess; this is the evidence.
**Output:** one lesson with `"role": "diagnostic"`, pushed, and a journal line.

## Design

- **12–20 questions.** No brief needed (a one-paragraph "what this is" is fine).
  Keep code challenges small (see below).
- **Span the range** of the goal, from fundamentals to the hardest thing the goal needs. Roughly a third
  easy, a third medium, a third hard.
- **Tag every question with `concepts`**: the concept ids you expect to use in the curriculum
  (e.g. `py.functions.closures`). That's how results map to the plan.
- **Make guessing unnecessary.** Every question has an *"I don't know this yet"* button (you can also make it an option). Tell the
  learner in the brief that choosing it is the most useful answer when it's true.
- **For programming, add 2–3 tiny "write it" challenges** (for anyone who isn't a total beginner). Recognition
  comes back before writing, so a quiz alone overestimates, and nothing can be marked `tested_out` without one
  (`03-plan.md`).
- **Prefer `predict` questions** (what does this code print?) for programming. They show mental models better than definitions.
- **Time counts too.** The app notes how long each answer takes, without a clock on the screen. Keep prompts short, so the time is thinking and not reading.
- In the app, placement checks never go into review and show no pass/fail.

Lesson skeleton (flat lesson; see `docs/PROTOCOL.md` for every field):

```json
{
  "id": "PY0-placement",
  "track": "PY0",
  "track_meta": {"name": "Start here", "color": "#38bdf8"},
  "role": "diagnostic",
  "title": "Placement check",
  "subtitle": "Not graded; it decides where we start.",
  "brief": "This tells your tutor where to start. Answer honestly and pick **I don't know yet** whenever that's true; it helps more than a guess.",
  "quiz": [ { "id": "PY0-q1", "type": "mcq", "concepts": ["py.basics.types"], "prompt": "…",
              "options": ["…", "…", "…", "I don't know yet"], "answer": 1, "explanation": "…" } ],
  "explain_prompt": "Anything about your experience you want your tutor to know?",
  "source": {"generated_by": "<your harness>", "created_at": "<ISO UTC>", "reason": "Placement check before planning"}
}
```

A complete, valid example is in `teacher/templates/diagnostic-lesson.json`.

## Steps

1. Draft the concept list you expect the curriculum to need (you'll formalize it in `03-plan.md`).
2. Write the lesson; check it against `04-author.md` §8.
3. `./labctl validate --strict <file>` then `./labctl push <file>`.
4. `./labctl journal diagnose "placement check <id>: <n> questions over <concepts…>"`
5. Tell the learner it's waiting in the app (not graded).

`next` will say `wait` until they take it, then `plan`.
