# 06 · Grade explain-backs

After a lesson or synthesis, the learner explains the core idea in their own words. It's often the best
evidence of real understanding: recognizing the right MCQ option is easier than explaining.

`./labctl next` lists ungraded explain-backs with their text. For each one:

## Rubric (0–3)

| score | meaning |
|---|---|
| **none** | says nothing about the idea that could be right or wrong: a feeling ("fine, mostly a refresher"), a list of topics, blank. Not counted; ask the question in chat instead |
| **0** | makes a claim about the idea, but it's wrong at the core |
| **1** | partly right, but with a misconception or a key piece missing |
| **2** | correct core idea, in their own words (not parroting the brief) |
| **3** | correct, *and* explains the mechanism or a trade-off, an edge case, or when it doesn't apply |

**none or 0/1?** Quote the sentence that shows what they understand. If there isn't one, it's `none`.
If the box keeps giving you `none`, stop waiting for it: judge from their answers, code and reviews.

An explain-back alone rarely proves deep understanding: if the area's depth includes "why", confirm it with a
short chat check (`08-check.md`) next time they're here; note it in the journal so you remember.

Grade against the area's chosen depth: where it's "get things done", a correct "how to use it" answer can be a 2;
where it includes "why", a 2 needs the why.

## Record

```
./labctl grade <lesson_id> <0-3|none> --note "<one line: what was right, what was missing or wrong>"
```

Concept tags default to the lesson's; pass `--concepts a,b` to grade specific concepts. A grade of 0–1 is
a misconception signal: `05-adapt.md` will use it, so name the misconception precisely in the note.

The learner sees grades only when you tell them. Next time you talk, mention one thing they explained
well and, if they scored 0–1, the one fix that matters, kindly and specifically.

`./labctl journal grade "<lesson>: <score>, <misconception if any>"` once for the batch is enough.
