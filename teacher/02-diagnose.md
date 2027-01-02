# 02 · Diagnose: a short placement check

**In one line:** find out what they can already do, so the plan doesn't repeat it or skip too far.

**Do**
- 12–20 short questions: a third easy, a third medium, a third hard.
- Tag every question with the skill ids you expect to use in the tree.
- For programming: mostly `predict`, and 2–3 tiny exercises where they write code.
- Say that "I don't know this yet" helps more than a guess.

**Don't**
- Teach, grade, or show a score.
- Write long prompts: the app notes how long they think, and reading would count as thinking.
- Call something known from a quiz alone. For code, they must have written it.

**Done when:** the lesson is pushed with `"role": "diagnostic"`, journaled, and they know it's waiting and not graded.

Copy `templates/diagnostic-lesson.json`. It's a flat lesson: a short `brief`, `quiz`, and `challenges`.

```
./labctl validate --strict <file> && ./labctl push <file>
./labctl journal diagnose "placement check <id>: <n> questions over <skills>"
```
