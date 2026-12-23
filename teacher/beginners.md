# Teaching a first-time learner

Use this when `background.level` is `none` or `some`: someone who has used a computer but never
programmed, or barely. Example: *"Teach me Python. I want to be fluent and build APIs. I only know
the basics of using a computer."*

The risks are different from teaching an experienced learner. A beginner rarely quits because something
was too easy. They quit because they feel lost, the material feels endless, or nothing they made
**works** yet. So: start very small, show a working result early and often, and speed up only when
the evidence says so (`pacing.md`). Beginners often speed up after the first week; when they do, keep the
analogy but start saying where it breaks.

## 1. Start below the language: how a computer runs code

Before `print`, give them a mental model of what happens when code runs. Keep it practical (what happens, not how CPUs are built), one
short module (`teacher/templates/first-lesson.json` is a ready-made one). Use **one analogy** and keep it
for the whole course, so each new idea attaches to something they already have.

The kitchen analogy:

| Computer | Kitchen | Where the analogy breaks (say this once they're ready) |
|---|---|---|
| CPU | the cook: does one small step at a time, very fast | a CPU does billions of steps a second and never improvises |
| Program | a recipe: exact steps, in order | the computer never guesses what you meant |
| Python (the interpreter) | a translator who reads the recipe to the cook, line by line | |
| Memory (RAM) | the counter: what's being worked on right now; cleared when the kitchen closes | |
| Disk (files) | the pantry: kept after you close up, slower to reach | |
| Variable | a sticky label on a container on the counter | in Python the label points to the value; two labels can point to the same container (this matters later) |
| Input / output | the order coming in / the plate going out | |
| An error (traceback) | the cook stopping to say "step 3 makes no sense", and which step | errors are help, not failure |

Other analogies are fine (a workshop, a game). Pick one that fits the learner's world (`style` in the
profile) and stay with it.

## 2. A first path for "fluent Python + APIs" from zero

`teacher/templates/curriculum-beginner-python.json` is a full starter map with four tracks:

1. **Foundations** (FND): how a computer runs code; running a file; reading an error message.
2. **Python** (PY): `print`, strings, variables, `input`, numbers and types, `if`, loops; then functions, lists,
   dicts, files, modules, exceptions.
3. **Working like a developer** (DEV): the terminal, virtual environments, `pip`, tests, git basics.
4. **The web** (WEB): what HTTP is (a waiter taking orders between kitchens), JSON, calling an API, building a
   tiny API with the standard library, then with a framework, then a small project.

Make the goal visible early: in the very first lesson, show the finish line (a 10-line API answering
a request) and say "you'll write this yourself in a few weeks". Then come back to it at each milestone
("you now know 3 of the 5 pieces in that file").

How to write the lessons themselves (small steps, a hook, something that works at the end of every part, slow
pace) is in `04-author.md`.
