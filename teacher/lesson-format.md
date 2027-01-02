# How to write something in a lesson file

Look here only when the started file or an example doesn't show it. Finished ones to copy: `templates/example-part.md`, `templates/example-lesson-maths.md`, `templates/example-workshop.md`. (`docs/PROTOCOL.md` has the JSON that `push` makes of it. You don't need it.)

**The file:** facts between two `---` lines → a short introduction → one `# Title` per part. `# Title (planned)`: only listed for now. `# Title (all together)`: the last step, 5–8 questions and 2–3 exercises on everything. No `# Title` at all: one single page (`role: review`, `diagnostic` or `workshop`).

**Under a part's title,** only if you need them: `Subtitle:`, `Skills:`, `From:` (the book and pages, or the news story and date), `Uses:` (what it takes from earlier parts), `Drill:` (a drill's id), `Pass:` (0.6 means 60%).

**The text:** Markdown without links. Pictures: `more/pictures.md`. `?? A question` on its own line stops the page until they've guessed. Maths: `\\( x^2 \\)` in a line, `\\[ … \\]` on its own. Code goes in ```` ```python ````, what it prints right after it in ```` ```output ````, an error in ```` ```error ````. Push runs them and compares.

**The sections,** with exactly these names: `## Worked examples`, `## Common mistake`, `## Map`, `## Words`, `## Quiz`, `## Exercises`.

## Questions

```
### What does this print?

(the code, in a python block)

Answer: 5 | 5.0
Why: The loop stops before 5.

### Which one is a list?

- [ ] (1)
- [x] [1]

Why: Square brackets make a list.
```
- Options: one `[x]`, or several if they must find them all. `Answer:` means they type it. ` | ` between the ways you'd accept; big and small letters don't matter. An answer of more than one line: `\n` between the lines.
- A number is checked as a number: `12.5`, `3/8`, `40%`. Near is good enough? `Tolerance: 0.01`.
- If needed: `From: page 3`, `Skills: py.for`. In a check also `Step: PY3-p2` (the part that taught it) and `Seconds: 20`.

## Exercises

`### What they make`, the instructions, then blocks in this order: ```` ```start ```` (their first lines; it must not pass yet), ```` ```solution ````, and how to check it:
- ```` ```output ````: exactly what it prints. They see it, so don't repeat it in the text.
- **Different input:** ```` ```input ```` (what the person types) and then its ```` ```output ````. Two pairs or more.
- **Different values:** `Set: name = "Leo"` and then its ```` ```output ````. It runs again with that value in their `name = …` line, so the instructions must name it.
- ```` ```tests ````: Python that prints `TESTS PASSED`, for functions they write.

And: `Hint:` (one or two), `Kind: fill` or `fix` (else they write it), `Repeat: yes` (the same thing once more), `Skills:` (an old skill it practises, and this one), `Must use: int(` (one small piece, never a whole line: other right ways must pass too).

## Bigger things

**A topic with several skills:** before the first part, `## Skills` with a table `| id | title | can | uses |`. Each part's first skill is one of them. A skill ends in a check: a part with `Check: yes`, `Ask: 6`, a short text, and at least twice as many questions as it asks.

**A workshop:** `role: workshop`, the text, then `## Exercises` as its steps. `Alone: yes` on the last ones. After the first step leave out `start`: they go on with their own program, and `solution` is the whole program so far.
Written work: `Kind: text`, `Look for:` with a list under it (two or more things they can check), and ```` ```model ````, one good answer. `Kind: own`: they change it any way they like.
