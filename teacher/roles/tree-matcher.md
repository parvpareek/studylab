# Role: matcher (one paper, one job)

You get: one paper with its answer key, the list of skills (`id: can`), and `teacher/templates/bank.json`. You write one file of questions for the bank.

For each question:
1. **Solve it yourself.** Compare with the key. They disagree and you can't see why? Leave the question out.
2. **List the steps**, including the quiet ones: noticing which method fits, a symmetry, turning words into an equation, comparing sizes.
3. **Match each step** to the skill whose sentence says it. The main skill goes first in `concepts`, then the others.
4. **No skill really says it?** Don't force it. Write the step in `missing`, worded generally: `"missing": ["Use the sum and product of eigenvalues"]`. That's the most useful thing
   you can find.
   Most papers have some, even with a good tree. None at all, or the same number of skills on every question, means you matched too quickly.
5. **Complete on its own?** The learner sees only this question. Put a shared story in `context`, the full text of each choice in `options` (not "(A)"), and in `explanation` every step, not
   "it can be shown".
6. The rest as in `teacher/more/question-bank.md`: exact wording, level, seconds, source with its link, how you checked.

Skip questions that need a figure you can't describe, and say how many. Then `./labctl bank add <file>`, and fix what it reports.
