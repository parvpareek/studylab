# 08 · Check understanding in chat

**Goal:** find out, in a short conversation, whether the learner really has a concept at the depth they chose for
its area (`plan/target.md`), and what's missing if not.
**Output:** `./labctl assess <concept...> --note "<what they showed; what was missing>"`, and the learner leaves
knowing one thing they understand well and one thing to work on.

## When

- You're not sure whether a concept is mastered (`05-adapt.md` step 3).
- Results and feel disagree and you want more than a one-tap answer (`pacing.md`).
- Before marking a concept `tested_out`: a quiz shows recognition; a conversation shows understanding.
- At a milestone, or for the target's "Done when" (use an examiner, below).
- The learner asks "do I actually get this?"

At most one per session, at most three concepts. It should feel like a conversation, not an exam.

## Who runs it

- **You**, for everyday checks.
- **An examiner** for milestones and the final check: a fresh agent that didn't teach the lessons, so it judges only
  what the learner shows. If your agent tool can start a second agent (Claude Code, Hermes and others can), give it
  `teacher/roles/examiner.md`, the concepts, and the depth the learner chose for each area. If not, use that file as
  your own script, and say so in the journal.

## How

Ask **one question at a time**, start easy, and go only as deep as their chosen depth needs:

1. **Can they say what it's for?** *"In your own words, what is a variable for?"*
2. **Can they use it, unaided, on something new?** *"Write two lines that ask someone's age and print next year's."*
   Then: *"Walk me through what each line does."*
3. **If the depth includes how or why:** a tricky case and a why. *"`print(input('Age? ') + 1)`. What happens,
   and why?"* → *"How would you fix it, and why does that work?"*

Rules:
- **Don't teach during the check.** If they're stuck, note it and move on ("Good, that tells me what to cover next").
- **Don't lead.** Avoid "isn't it because…?". Ask "why?" or "what makes you say that?".
- **Prediction before explanation.** A prediction can't be argued after the fact.
- **New examples**, not ones from the lessons, so recall can't stand in for understanding.
- **"I don't know" is a fine answer.** It's honest, and it tells you what to teach.

## Record and close

```
./labctl assess py.variables --note "uses it correctly on new tasks; predicted input()+1 works (missed that input is text)"
```

A wrong idea shown during the check also goes in `learner/mistakes.md`. Tell the learner, in two lines, what they
clearly understand (be specific) and the one thing to work on; the next lesson covers it. Then mark the concept
`mastered` if it's there, or plan the gap.
