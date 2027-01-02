# How a skill grows, and how you remember it

*For going deeper into something they already know in a simple way.*

## How one thing grows

| | `ValueError` | `"text"` |
|---|---|---|
| **Meet it**: use it today | "Python got a value it can't use." Fix the value. | Words go in quotes. |
| **Use it**: inside other things | Ask for a number, read the message when it fails. | Join, measure, print with names inside. |
| **Handle it**: when they need more | Catch it with `try` / `except`, ask again. | `split`, `strip`, search in it. |
| **Understand it**: when it pays off | Errors are classes, in a family; raise your own. | It can't be changed; every change makes a new one. |

Each row is a different lesson, often weeks apart. How far down to go is the learner's choice (`teach_at`). Don't skip a row, and don't rush to
the next one.

## How you remember it all

You don't. The files do, and you write each thing in **one** place:

| What | Where | Comes back by itself |
|---|---|---|
| A word taught, what was left out, and the concept that goes deeper | the part's `words`: `later`, `later_in` | `next --json` shows it as `already_met` when that concept is up; `./labctl words` lists all |
| A mistake that keeps coming back | `learner/mistakes.md` | `brief` shows it until it's fixed |
| Something that hasn't come up for a while | nothing to write | `mix_in` in `next --json` |
| What you notice about them as a person | `learner/notes.md` | `brief` |

```json
{"word": "ValueError", "means": "Python got a value it can't use, like `int(\"seven\")`",
 "later": "catching it with try/except; that errors are classes in a family", "later_in": "py.exceptions"}
```

## Solid, without going slow

- **Teach it slowly, practise it fast.** Speed comes from practice, never from a shorter explanation. A shortcut only makes sense to someone who has the idea, and the words for it.
  Someone who knows it already skips ahead with one tap. Someone who got lost can't.

- **Some skills have a speed.** If later skills use it many times without thinking (3/8 as a percentage, 7 × 12, reading a `for` line), knowing it isn't enough: it must be quick.
  Give it a drill with a goal in seconds. Still slow after a few days? Something *underneath* is slow. Go down one step, make that quick, come back up.

- **The practice adjusts itself.** Two exercises right the first time, without a hint, and the app makes the repeats optional.
- **Never stuck.** After five tries they can leave one exercise for later and go on. It comes back in Practice.
- **It comes back.** Practice brings up to two old programs a day to write again, hardest first.
- **The path follows the learner.** After each lesson, ask if the next few skills are still the best way to their goal. Usually they are. Change the
  tree when two things say so, not for one bad day.
- **Going back is quick.** `next` says when a skill has to come first (`revisit`), and only after several exercises or answers went wrong, never for
  one bad day. Tell them why in one kind sentence: "Prices need sums, so let's make sums easy first."
- **Automatic before it carries weight.** Before a skill is used inside something harder, they should do it without thinking. Then the harder thing is only
  *one* new thing. This is what makes hard questions easy, and it's why nobody is asked something before they have every skill it needs.
- **Solving within the first minute.** Learning is what they do, not what they read. Ask before you tell, whenever they have a fair chance.
