# Python for someone who has never programmed

*What worked: the picture, the path, real files, two outlines and the traps. How to write for them is in `beginners.md`.*

## Start below the language: how a computer runs code

Before `print`, give them a mental model of what happens when code runs. Keep it practical (what happens, not how CPUs are built), one
short module (`teacher/templates/first-lesson.md` is a ready-made one). Use **one analogy** and keep it
for the whole course, so each new idea attaches to something they already have.

The kitchen analogy:

| Computer | Kitchen | Where the analogy breaks (say this once they're ready) |
|---|---|---|
| CPU | the cook: does one small step at a time, very fast | a CPU does billions of steps a second and never improvises |
| Program | a recipe: exact steps, in order | the computer never guesses what you meant |
| Python (the interpreter) | a translator who reads the recipe to the cook, line by line | |
| Memory (RAM) | the counter: what's being worked on right now; cleared when the kitchen closes | |
| Disk (files) | the cupboard: kept after you close up, slower to reach | opening a file copies it; the original stays on the disk |
| Variable | a sticky label on a container on the counter | in Python the label points to the value; two labels can point to the same container (this matters later) |
| Input / output | the order coming in / the plate going out | |
| An error (traceback) | the cook stopping to say "step 3 makes no sense", and which step | errors are help, not failure |

Other analogies are fine (a workshop, a game). Pick one that fits the learner's world (`style` in the
profile) and stay with it.

## A first path for "fluent Python + APIs" from zero

`teacher/templates/curriculum-beginner-python.json` is a full starter map with four tracks:

1. **Foundations** (FND): how a computer runs code; running a file; reading an error message.
2. **Python** (PY): variables, text, f-strings, sums, `input`, types, True/False, `if`, lists, `for`, `while`, then **a small program of their
   own**; functions, dicts, errors, files, modules, then **a bigger one**; then classes.
3. **Working like a developer** (DEV): the terminal, virtual environments, `pip`, tests, git basics.
4. **The web** (WEB): what HTTP is (a waiter taking orders between kitchens), JSON, calling an API, building a
   tiny API with the standard library, then with a framework, then a small project.

Make the goal visible, but not on day one: the first lesson shows no code they can't read yet. After the first few lessons, show the
finish line (a 10-line API answering a request) and say "you'll write this yourself". Then come back to it at each milestone
("you now know 3 of the 5 pieces in that file").

## From the practice box to real files

The box in the app is for practice. Their goal is real software, so connect the two early and keep doing it. Otherwise they
learn to fill in boxes and don't know where a program lives.

**Right after the first lesson: their first real file** (`fnd.run-a-file`). Do it together in chat, one tiny step per message,
and wait for each answer:
1. Make a folder for their code, somewhere they can find it. Agree on the place and note it in `learner/notes.md`.
2. Open an editor, type `print("Hello!")` and save it as `hello.py`. "You just put a file in the cupboard."
3. Open the terminal in that folder and run `python3 hello.py`. (Windows: `py hello.py`.)
4. Change the text, save, run again. Then forget to save once, on purpose, and see what happens.
5. Say it plainly: "That's what programmers do all day: change a file, run it, read what it says, change it again."

**After that, every lesson ends with a "for real" step** (small): they write that lesson's last program, or the
next piece of their project, in their own file and run it. Read their file if you can, and say one specific good thing and
one thing to try. Never edit it for them.

**Grow it towards how software is really made**, one new habit at a time, when they need it: one file → a few files that use
each other → installing a package → git, to save versions → tests → a small project someone else can run. Name the link to
their goal each time ("an API is a few files like this one, left running").

## Two outlines

**Ten parts, even for a topic that looks small to you.** Variables or `if` feels like one idea only because you already know
it. Two outlines to copy the step size from:

| | Variables | `if` / `else` |
|---|---|---|
| 1 | Why would a program need to remember something? | How does an app decide what to show you? |
| 2 | How do I give a value a name? | True or false: how does Python answer a question? |
| 3 | How do I show what's inside? (`print(name)`, no quotes) | Is it bigger? Smaller? (`>` and `<`) |
| 4 | With quotes or without: what's the difference? | Is it the same? (`==`, not `=`) |
| 5 | Can the value change? | How do I do something only if it's true? |
| 6 | Can a name hold a number? | Which lines belong to the `if`? (the spaces) |
| 7 | How do I use a name inside a sentence? | What if it isn't true? (`else`) |
| 8 | What makes a good name, and which names break? | What if there are three choices? (`elif`) |
| 9 | Mix: a name card that changes | Mix: a ticket price by age |
| 10 | Mix: find and fix three broken lines | Mix: a tiny quiz that says right or wrong |

## The traps beginners in Python really fall into

Show each one **in the part where it can first happen**, not as a list. One per part, under `## Common mistake`.

| Topic | They write | What happens |
|---|---|---|
| Text | `print(Hello)` | No quotes: Python looks for a *name* called Hello. NameError. |
| | `'It's open'` | The apostrophe ends the text. Use `"It's open"`. |
| | `"Good" + "day"` | No space appears by itself: `Goodday`. |
| Names | `print("name")` | Quotes: prints the word *name*, not what's inside it. |
| | `Score = 10`, then `print(score)` | Big and small letters make different names. |
| f-strings | `print("Hi {name}")` | No `f`: the curly brackets are shown as they are. |
| | `f"Next: {n} + 1"` | The sum is outside the brackets, so it's only text. |
| Input | `input() + 1` | `input()` always gives text. TypeError. |
| Numbers | `"5" + "3"` | Text is joined: `53`, not 8. |
| | `int("3.5")` | ValueError. Use `float("3.5")`. |
| | `10 / 2` | Division always gives a decimal number: `5.0`. |
| `if` | `if age = 18:` | One `=` stores, two `==` compare. SyntaxError. |
| | no `:` at the end, or no spaces before the next line | SyntaxError or IndentationError. |
| Loops | `range(5)` | 0 to 4. It stops *before* 5. |
| | `total = 0` inside the loop | It starts again from 0 every time. |
| Lists | `items[3]` in a list of 3 | Counting starts at 0, so the last one is `items[2]`. IndexError. |
| | `items = items.append("x")` | `append` changes the list and gives back `None`. |
| Functions | `print` where `return` is needed | It shows the answer, but the program can't use it. |

What *this* learner gets wrong comes first: `learner/mistakes.md`, then this list.
