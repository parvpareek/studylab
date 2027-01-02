# 04 · Author: write the next lesson

**In one line:** a real problem that needs the idea, a guess, a clear why, then small exercises until it's easy.

**Do**
- Teach one new idea per part, and only what `next` gives you.
- Choose an example that is true to life and truly needs the idea.
- Open with its problem, then stop for a guess: a line `?? Is it still the same colour?`
- Use as many words as it needs, in simple English. Show every step and every why.
- Make the exercises climb in tiny steps, using only moves your examples showed. The last one they do alone.
- Write three or four parts, and list the rest as `planned`.
- Write in the file `next` started for you. It's Markdown.

**Don't**
- Use a word, tool or skill they haven't been taught.
- Save a weak example with a dramatic story.
- Let an exercise be passed by typing in the answer.
- Ask "What does this print?" without showing the code.
- Repeat an old lesson. Use a new angle and new numbers.

**Done when:** the reviewer finds no *must fix*, and `./labctl push` accepts the file. Push does the rest: ids, running all the code, checking the outputs you show, and the journal.

**How:** `next` ends with `WRITE HERE: <file>`. Open it, and open one finished example: `templates/example-part.md` (code), `templates/example-lesson-maths.md`, steps 1 to 3 (sums), or `templates/example-lesson-book.md` (from a book). Replace every `[[TODO: …]]`, push, and fix what it names. Unsure how to write something? `lesson-format.md`.

## The rules

These are fixed. Everything else is yours: the story, the way in, the order, how many parts. Ten parts that all look the same are boring, so surprise them sometimes.

`push` checks the ones marked ✔. A good reason to break one? `--because "<reason>"`.

| | |
|---|---|
| **With code** | 2+ examples with their output ✔ · 6–10 small exercises ✔ · 3–5 questions, one or more typed ✔ |
| **Without code** | the questions are the exercises: 6–10, at least half typed ✔ |
| **Every part** | a `??` stop ✔ · a **common mistake**: the one people really make here ✔ |
| **Every lesson** | two or more old skills from `mix_in`, tagged with their ids |

## 1. Decide what to teach

`./labctl next --json` has everything: `concepts` (the skill, its `can`, `steps`, how deep: `teach_at`, what's `shaky`, and `read`: open those pages first, `more/books.md`) and `student` (what they can do, the words they know, `mistakes`, `mix_in`, `used_for`).

**A lesson is a topic → a topic has skills → a skill has steps → a step is one part.** Each skill ends in a check: `Check: yes`, mixed questions, no hints. Only one skill? Then a plain list of parts is enough.

List all the parts first in `plan/outlines.md`, as questions. Each should lead to the next, like a conversation:
```
1  How do I find a price without searching?     [new]
2  What if it isn't there?                      [new]
9  What does the whole order cost?              [mix]
```

## 2. Pick the shape

**Parts**, then a last step that mixes them: the normal case, about ten small parts. · **Flat**, `role: review`: an answer or a mixed check, never a new topic. · **Workshop:** `06-workshop.md`.

## 3. Fit their level

| | New to it | Comfortable | Fast |
|---|---|---|---|
| Explain | every step (`beginners.md`) | every new step | the new idea in full |
| Examples | 3–4 | 2–3 | 2 |
| First exercises | fill one gap | whole lines | an empty box |

Take away one support at a time. Stuck? One step down, not back to the start.

## 4. Practise until it's easy, then mix

1–3 the same with new values → 4–5 one small change → 6 fix the trap → 7 mix with an old skill → 8 something real, alone. Mark pure repeats `Repeat: yes`.

**The map:** each new tool adds a `map` row: what goes in → what comes out. Ask one question about what comes out.

## 5. Write it

Test the example: **Would it happen? Does it need the idea? Can they see why it works?** Changing the ratio of a paint mix changes the colour. A café that happens to sell 5 teas for every 3 coffees proves nothing.

Then test the part: read only its first paragraph. Do you want the answer? Take the story away. Is the explanation still clear and complete? It needs both.

- One picture for the whole topic. A new story and new numbers in each step.
- Every paragraph answers one question and raises the next. The end solves the problem from the start.
- Code is 1–8 lines, with its output after it. Label blocks `python`, `output` or `error`.
- Wrong answers in a quiz are things someone might believe. Say why the tempting one is wrong.

*Only when a part feels flat → `more/writing.md`. Seeing is easier than reading? → `more/pictures.md`.*

## 6. Going back to a skill, and mixed checks

**`revisit` in `next`:** a `role: review` lesson with 3–5 short parts. Read `./labctl mistakes`, aim at what went wrong, start with something they can do, and end with them doing it alone, the way the waiting skill needs it.
**Stuck on a drill?** Something underneath is slow: `more/drills.md`.
**A mixed check,** every few lessons: flat, 8–12 new questions and 3–5 small exercises on everything so far.

## 7. The next parts

Look at how the finished parts went. `next` gives you the lesson's file again: write the next 2–4 parts marked `(planned)`, and push with `--replace`. (`./labctl edit <lesson>` gives you that file for any lesson.) Add a part, or take out a planned one, right there in the file. Every `Id:` already there stays as it is.

Flying, twice in a row → merge the next easy steps. Not clear → a small part right after it, another way. Failed twice → the gap is underneath: teach that. Never remove a part they've started.

## 8. Check and push

Read one part aloud. Then a fresh **reviewer** (`roles/reviewer.md`); no helpers? Do it yourself as a separate pass.
```
./labctl push <file>
```
Big lesson? A fresh **author** and **exercise writer** can help (`roles/`). You decide and outline.
