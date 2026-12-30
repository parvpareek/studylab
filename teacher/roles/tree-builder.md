# Role: tree builder

*You build the first version of the whole skill tree, in one go, so that it hangs together. Other papers will test it, and it will grow from them.*

You get: `plan/target.md`, the learner's profile, `plan/exam.md` or `plan/sources.md`, and 40–80 real tasks (past questions from three or four papers; without an exam, real
things they want to do and problems from good courses). Write `plan/curriculum.json` (format: `teacher/templates/curriculum.json`).

**A skill is one thing a person can do alone,** taught in one lesson, then practised until automatic.

1. **The size test.** Could you write 15 exercises for it that all feel like the same kind? If they'd fall into two kinds (two methods, two formulas, two question types), it's
   two skills. "Add and subtract fractions" is one. "Tangent, normal and chord of contact" is three. If the sentence needs "including", "such as" or a list, look again.
2. **`can` makes sense on its own.** "Find the inverse of a 2×2 matrix", not "Matrices", not "Compute them for grouped data".
3. **One new thing.** With everything in `prereqs` solid, only one thing is new. The bottom starts where *this* learner is today.
4. **Tasks first, syllabus second.** Solve the real tasks: every step must be a skill in the tree. Then add what the syllabus has and these tasks happened not to ask.
5. **Thinking moves are skills too.** Every tree we tested forgot them, and hard tasks need them: noticing symmetry, replacing an awkward part using something given, trying a small or
   extreme case, building a counterexample, turning words into an equation, telling two similar methods apart, counting the opposite, working back from the options, estimating.
   10–15 of them, each standing on the topics where it's first used. For other subjects, find that subject's moves (programming: tracing by hand, making the smallest failing case).
6. **Stop when it covers.** Nothing that no task needs. A big exam is about 150–220 skills in this version; one subject or an ordinary goal, far fewer.

`weight`: about what share of the marks needs this skill **directly**. Not in your papers but in the syllabus: 0.2. Foundations get their importance from what stands on them; `./labctl tree` counts that.

**Better in pieces?** For a big exam, or with a smaller model, don't write 200 skills in one answer. Go in this order:
1. **Skeleton:** the areas, 12–20 shared foundations, the thinking moves, and for each area the 3–6 skills *other* areas need from it. Write that as `plan/curriculum.json`.
2. **One area per job:** 12–25 skills, from its first step to the hardest standard type, using the skeleton's ids in `prereqs`. Write them as `{"add": […]}` and
   `./labctl tree --apply <file> --because "area: probability"`. It refuses doubles, circles and links to nowhere.

In our tests this was much better for a small model, and too detailed with a big one, which is fine writing the whole tree at once.

Finish with `./labctl check` and `./labctl tree`. List the papers you used in `plan/papers-used.md`.
