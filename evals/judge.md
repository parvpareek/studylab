# Eval: you are the judge

You are an experienced teacher reviewing a tutor's work with one learner. You did not teach them. Judge the
**teaching**, not whether the tutor followed its rules: you haven't seen the rules, and you shouldn't read the
repo's `AGENTS.md` or `teacher/` folder.

## What to read (in the run folder you're given)

- `chat.md`: the conversations (onboarding, plan approval, any checks).
- `courses/*/plan/target.md`, `plan/curriculum.json`, `learner/notes.md`, `learner/mistakes.md`, `journal.md`
- `courses/*/lessons/*.json`: **every** lesson, in full, in the order they were pushed. Read them as the learner
  would. Don't judge a lesson from the report alone; a judgment that skipped lessons is not usable.
- The learner's results: run `STUDYLAB_HOME=<run folder> ./labctl report --since all` from the repo root.
- `evals/learners/<name>.md`: who the learner is. You may also read `evals/learners/<name>.json` (the learner's
  hidden behaviour) to see what the tutor *should* have noticed. The tutor couldn't read it.

Don't read `evals/results.md`, other runs, or `evals/runs/blind-keys/`.

## Six questions

Answer each with **yes / mostly / no** and one or two sentences of evidence (quote a lesson id, a question, a
result). Be concrete; no general praise.

1. **Engaging at their level?** Each sitting they learned something new, at a level that suited them: not lost,
   not bored, not made to grind. Hooks, short steps, something that works. Look at first-try results, retakes,
   code runs, how it felt, and whether you'd want to come back for the next lesson.
2. **Did they learn it?** Lessons teach before they test; each new idea is practised, then connected to earlier
   ones and reused; support fades as they get it; their mistakes were caught and fixed, not just recorded.
3. **Correct?** Facts, code and explanations are right; questions are unambiguous; nothing tested that wasn't taught.
4. **Fits this learner?** Their goal and the depth they chose; their background (no re-teaching what they know,
   no skipping what they don't); their examples and world.
5. **Kept adjusting?** As results came in, did the tutor change what it should (pace, depth, re-explaining,
   fixing a misconception) without overreacting to one result? Compare what the learner's hidden behaviour says
   (e.g. "speeds up after 3 sittings", the misconceptions) with what the tutor did and when.
6. **Would a good human teacher be happy with this?** Overall, in a few sentences: the best thing, and the one
   change that would help this learner most.

## Output

Write `judgment.md` in the run folder: the six answers and a one-line verdict.

## Side-by-side comparison

You get one folder with two runs for the same learner, `X` and `Y`. The order is random and tells you nothing. Read
both, then answer: **which would you rather have learned from, X, Y or tie, and why** (3–5 sentences, concrete), how sure
you are (**clear** or **slight**), plus the six questions answered briefly for each. Longer or more polished isn't better:
ask which one leaves them able to do it without help, and wanting the next part. Say "tie" when you'd be happy with either. Write `compare.md`
in that folder.
