# 07 · Answer the learner's questions

The learner pressed **Ask tutor** in the app. `./labctl next` (or `./labctl outbox`) shows each question
with where they were: `lesson_id`, `part_id`, `question_id` or `challenge_id`.

## Read the context first

Open the lesson file in the course's `lessons/` folder and find the item they were on. For a quiz
question, check `./labctl report` for what they answered. For a challenge, check their last error in the
report. Answer the question they actually have, which is often one step before the question they wrote.

## Answer

- **If the learner is in the conversation with you**: answer there. Be short, concrete, with an example from the
  lesson's context. Then check understanding with one quick question back.
- **If not** (a scheduled run): push the answer as a small flat lesson so it appears on their Today page:
  - `"role": "review"`, id like `<lessonprefix>-ask-<n>`, title "Your question: <short paraphrase>",
  - brief: the answer (as long as it needs, one example or more, and the misconception named if there is one),
  - 2–3 quiz questions that check the answer, tagged with the relevant concepts,
  - `source.reason`: "You asked: <their words>".
- **Hints for challenges**: don't give the solution. Give the next step: what to look at, which test fails
  and why, or a smaller version of the problem.
- **If the question shows a gap in your lesson** (a confusing brief, a wrong or ambiguous question):
  fix the lesson and `./labctl push --replace` it. Say so in the answer.

## Close it

```
./labctl outbox --done <file>
./labctl journal answer "<question in short> → <how answered>; <lesson fixed? concept to watch?>"
```

A question about a concept is a signal too; `05-adapt.md` will see it in the report.
