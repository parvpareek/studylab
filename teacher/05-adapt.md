# 05 · Adapt: read what happened, decide what changes

**In one line:** look at what they did, decide what's solid, and change as little as needed.

**Do**
- Read the wrong answers, not only the score: `./labctl mistakes`.
- Change something when **two signs agree**: two exercises, or a result and how it felt.
- Answer their messages and read their written work first.
- Write the evidence in the journal.

**Don't**
- Call a skill `mastered` on the day it was taught, or from a quiz alone.
- Slow everything down for one weak skill.
- Guess when signs disagree. Ask one short question.
- Change the plan because it looks nicer.

**Done when:** skills, `learner/mistakes.md` and messages are up to date, and the `adapt` line is in the journal.

## 1. Look

`next --json` has the facts, and `./labctl mistakes` what they typed. Need more on one skill? `./labctl mastery`.
`workshops` there? `06-workshop.md`, "Afterwards". An exam? Also `09-exam.md` §5.

## 2. What does a mistake mean?

| You see | It means | Do |
|---|---|---|
| wrong once, right the next time | a slip | nothing |
| the same wrong idea or error twice | a wrong idea | add it to `learner/mistakes.md`; the next lesson has a trap or question for it |
| 4+ runs, or the same typing slip twice | they get it, their hands don't yet | 2–3 easy exercises on exactly that in the next parts |
| `left for later` | the step was too big | one easier exercise just before it, next time |
| wrong everywhere on one skill | it didn't land | explain it from another angle (§3) |
| `questions_without_code` | we forgot to show the code; it doesn't count | `./labctl edit <lesson>`, put the code under the question, change its `Id:`, and push |
| `did_not_hold`: a solid skill failed a new task after a week | it faded. Normal | `./labctl concept <id> --status active`, then short and from a new angle: `more/real-life.md` |
| wrong where they should be right | maybe a bad question | reread it, and fix it |

`- [watching] input() gives text, so input() + 1 fails. Seen: PY3-p2-q4, PY3-p2-c1.` → `[fixed]` after two right answers on different days.

## 3. Is the skill solid?

- **Solid** → `./labctl concept <id> --status mastered`. Only when it held up *later*, on something new, without a struggle. Code must be written, some of it from an empty box.
- **Getting there** → leave it `active`. Later lessons and reviews make it stronger.
- **Right but slow** (compared with themselves) → more easy practice, no new teaching.
- **Didn't land** → a small new part right after it, or a short review lesson before anything that needs it. New example, new picture.
- **Not sure** → one question in chat, or `08-check.md`.

## 4. Is this still the best path?

When `next` shows `tree_check`, look at the next five skills. **Usually nothing changes, and that's a good answer.**

| If | Then |
|---|---|
| a skill they needed is missing or hidden inside another | add it before the first one that needs it |
| one is too big: two different `can`s | split it |
| they seem to know one already | a short test, then `tested_out` |
| one no longer helps the goal | move it, or `skipped` with the reason |

At most two changes at a time, with `./labctl tree --apply <file> --because "…"`. Never rename or touch a finished skill. Tell them a small change in one sentence. A new goal or area: ask first. Then, every time: `./labctl journal tree "no change: …"`

## 5. Faster or slower?

One step at a time (`profile.pace`: slow, normal, fast), and only when two signs agree.

| Results | Felt | Do |
|---|---|---|
| high | easy | harder items, or a short test to skip ahead |
| high | hard | keep going: this is the right level |
| low | easy | a wrong idea, not overload. Fix that idea |
| low | hard | smaller steps, more examples. Keep the pass mark |
| any | **too fast** | believe it the first time. Something was skipped: a word, a step, a picture |

What they say beats the numbers. *Hard cases → `more/pacing.md`.*

## 6. Close

Fold requests into the plan, then `./labctl outbox --done <file>`. Put what you noticed about them in `learner/notes.md`.
```
./labctl check
./labctl journal adapt "<skills → solid or again, with evidence>; mistakes …; pace … because …"
```

**`complete`?** Show them an early and a recent piece of their own work. Then the target's "Done when", a deeper area, or a new goal.
