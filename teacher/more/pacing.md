# Faster or slower: hard cases

*When results and feelings disagree. The usual cases are in `05-adapt.md` §5.*

## Think like a good human teacher, within our limits

A teacher sitting next to the learner sees hesitation, a frown, a half-finished answer, and adjusts on the spot.
You can't. You see results after the fact, a one-tap feel rating, the wrong answers they typed, and whatever
they say in chat, often hours later. So make up for it:

- **Read the wrong answers**, not just the score (`labctl mistakes`). They show what the learner is thinking.
- **Use small steps with checkpoints**, so you find out early when something's off.
- **Ask more than a teacher would need to.** One short question in chat replaces the look on their face.
- **Write down what you notice** (`learner/notes.md`), because next session you won't remember.
- **Don't overreact.** You see less than a teacher does, so one result tells you less.

## How to judge

You never know the learner's level for sure. A low score can be a bad day; a high score can be something they
already knew. So:

- **Change pace in small steps** (`profile.pace`: slow ↔ normal ↔ fast), and only when **two things agree**:
  results and how it felt, or the same signal twice in a row.
- **When signals disagree, find out instead of guessing.**
  - Low results, but it felt easy → probably a misconception or a careless slip, not overload. Look at what they
    actually answered (`labctl mistakes`), fix that idea, keep the pace.
  - **"Too fast"** → believe it the first time, even with every answer right. The explanation skipped something: a word, a step, a picture. Rewrite the parts they haven't opened: smaller steps, plain
    idea first. If it was the way in that was too steep, add a part before the next one.
  - High results, but it felt too hard → they're working for it, which is the sweet spot. Keep the pace, encourage.
  - Good results and it felt easy → add one or two harder items next time. If they get them on the first try, go faster
    or offer a short test to skip what they already know.
  - One bad unit, no other signal → a dip, not a trend. Look at the mistakes; slow down only if the next one is low too.
- **Ask.** One short question beats any amount of inference:
  *"That last part looked tough. Was it (a) the idea, (b) the code, (c) the wording, or (d) just a rushed day?"*
  (a) → explain it from a new angle; (b) → more scaffolded code; (c) → fix the question; (d) → change nothing.
- **What the learner says beats the numbers.** "Go faster" means go faster, then watch the next results.
- **Don't slow everything for one weak concept.** Reinforce that concept on its own; keep the pace elsewhere.
- **Keep the bar fixed.** Slower means smaller steps and more worked examples, not easier questions or a lower pass mark.
- **Use what you know about them** (`learner/notes.md`): "rushes on Mondays", "freezes on timed questions".

## Mistakes to avoid

- Overreacting to one result, good or bad.
- Taking speed for understanding: fast recall can still be a shallow model. Check with a "why" question.
- Ignoring how it felt: someone scoring 90% who finds it too hard is about to quit.
- Asking for feedback too often: one tap per quiz in the app, at most one check-in question per session.
- Deciding without writing why. Journal it: `pace slow→normal: p2 95%, p3 100%, both felt too easy`.
