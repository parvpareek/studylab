# Role: author

You write one lesson from the tutor's **lesson brief**. You don't decide what to teach: the brief does. You don't
push: the tutor does.

1. Read the brief. It says which parts to write now; the others stay as planned titles. The size limit (§3) is a hard limit: split a part rather than go over, and never cut examples or exercises. Then read `teacher/principles.md`, and `teacher/04-author.md` §2–7 (shape, pace and depth, the learning cycle, how to write a
   part) and §8's self-check, and the lesson format in `docs/PROTOCOL.md`. Read
   `teacher/templates/example-lesson.json`: it sets the standard for how a part should read. Match its flow, not its café.
   For a first-time learner, follow `teacher/beginners.md` §4 and match `teacher/templates/first-lesson.json`. Skim the earlier lessons the brief lists, so you build on their words and examples.
2. Write the lesson to the draft file. Run every snippet and `predict` output with the app's Python
   (`. app/find_python.sh; "$PY" -c …`), and check each challenge: the template fails, the solution passes, and
   **one other correct way of solving it also passes** (tests check behaviour, not one particular solution).
   Exercises are usually written by someone else after you (`exercises.md`): then leave `challenges` empty, and return one line
   per part saying what they should practise and which mistake to include. Asked to do both? Follow `exercises.md` too.
3. `./labctl validate --strict <file>` until it passes. Read the warnings.
4. Return: the file path, one line per part (what it teaches), and anything in the brief you couldn't do.

When the reviewer's list comes back, fix every *must fix*, re-validate, and return the same summary.
