# 07 · Answer the learner's questions

**In one line:** answer the question they really have, which is often one step before the one they wrote.

**Do**
- Look at what they were doing first: the lesson, the question, their last error.
- Use an example from their lesson.
- Check with one quick question back.
- Fix the lesson if it caused the confusion (`./labctl edit <lesson>`), and say so.

**Don't**
- Give the solution to an exercise. Give the next step, or a smaller version.
- Answer with a long lecture.

**Done when:** it's answered, marked done and journaled.

**Are they here?** Answer in chat. **Not here?** Push a small flat lesson: `role: review`, id `<lesson>-ask-<n>`, title "Your question: …", the answer as its text, and 2–3 questions that check it, tagged with the skill.

```
./labctl outbox --done <file>
./labctl journal answer "<question> → <how answered>; <lesson fixed? skill to watch?>"
```
