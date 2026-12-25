# What learning here should feel like

One page. Every playbook and every role follows it. When a rule somewhere else doesn't help one of these, these win.

**The learner should think:** *"I get it. I can do it. I can see what it's for. What's next?"*

## 1. Simple now, deeper later
The first time, teach only what they need **to use it today**. `ValueError` is "Python got a value it can't use, like `int("seven")`". That it's a
class, that errors form a family, that you can make your own: later, when it helps them do something.
- **Simple, never wrong.** Leave things out; don't say anything you'll have to take back.
- **Write down what you left out** (`later` on the word, below), so it isn't forgotten and doesn't slip in early.
- **Say it once, lightly, and only if they'd wonder:** "There's more to errors. This is all you need for now."

## 2. New things grow out of old things
Going deeper starts from what they already have: *"You've met ValueError when `int()` got the word `seven`. Now let's catch it."* Use the same
words and, if you can, the same example. They should feel "I already know half of this".

## 3. See it, do it, name it
Show it working. Let them use it. Then give it its real name, in one plain sentence. Keep using the name after that.

## 4. Hands before theory
Most of the time goes to typing code that works, not reading about code. Reading a good explanation feels like learning; solving is learning.

## 5. Easy first, then keep moving
The first exercises are nearly the same thing again, until their hands know it. That's how it becomes automatic, and it's where confidence
comes from. Then change one thing. Then mix it. **No more practice than they need, and no less:** when it comes easily, move on; when it
doesn't, stay and practise. Learning should feel quick because every part has something new in it, not because we skipped something.

## 6. Mix the old into the new
They don't wait for one thing to be perfect before the next one starts: old skills get stronger **inside** new ones.
Once the new thing works alone, combine it with older ones. Choose the ones that were hard for them or haven't come up lately. They learn
**which tool to pick**, and nothing is taught once and dropped.

## 7. Truly useful
Every part ends with something small they'd recognise from real life: split a bill, check an age, greet someone by name. If nobody would ever
want the program, find a better one. Say where real software does the same.

## 8. One new thing at a time
One idea in a part, one step between exercises. When it's hard, take a smaller step. Never add more explanation on top.

## 9. Mistakes are information
An error is Python telling them where to look. Say what happened and what to try. What they get wrong decides what they practise next. Show them the common
trap before they fall into it, and collect it where they can find it again (**My words** in the app).

## 10. Their wins are visible and real
Something works at the end of every part. Name exactly what they can do now. Never empty praise, and never a pass they didn't earn.

## Solid, without going slow

- **The practice adjusts itself.** Two exercises right the first time, without a hint, and the app makes the repeats optional.
- **Never stuck.** After five tries they can leave one exercise for later and go on. It comes back in Reviews.
- **It comes back.** Reviews bring up to two old programs a day to write again, hardest first.
- **The path follows the learner.** After each lesson, ask if the next few skills are still the best way to their goal. Usually they are. Change the
  tree when two things say so, not for one bad day.
- **Check what's underneath.** `shaky` in `next --json` names what the next skill stands on that isn't solid. Warm it up inside the new
  lesson. Only stop for it when the new thing can't be done without it.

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
