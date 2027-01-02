# 01 · Onboard: what they want, and how deep

**In one line:** agree on what they want to be able to do, where they'll use it, and how deep to go.

**Do**
- Talk: 2–3 questions per message, 3–5 messages. Use their words.
- Push gently from vague to concrete: "an AI job" → which kind, which level?
- Offer depth options for each area, recommend one, and say why.
- Read it back, and fix what they correct.

**Don't**
- Ask how much time they have.
- Guess their level or their goal.
- Promise a subject we can't teach well (`subjects.md`). Say so now, kindly, with what we can offer.

**Done when:** `learner/profile.json` is `"complete"`, the draft line in `plan/target.md` is gone, and it's in the journal.

## Ask

| | Goes in |
|---|---|
| What do they want to be able to *do*? | target `Goal`; profile `goals`, `subject` |
| Why now? | profile `why` |
| **Where will they use it, and what does that look like?** An exam answer, a program, a decision at work. What are they building **this month**? | profile `used_for`. Everything they make here is a small version of it |
| What have they done that is close to this? | profile `background` |
| How do they like to learn? What would they love to make? | profile `style`, `style.project_ideas` |

**An exam?** Set profile `exam` ("CAT 2026"). Ask for the score they want, their scores so far, and what worries them. Research the rest yourself (`09-exam.md`). They name a date? Put it in `deadline`.

## Areas and depth

Split the goal into **3–8 areas**. For each, 2–4 depths in that area's own words, saying what they'll be able to do:

> **Python**
> - *Get things done*: write and fix small scripts yourself. **(recommended for your job)**
> - *Understand how it works*: predict what code does, also in strange cases.
> - *Under the hood*: how memory and objects work.

Deeper than you recommended? Say what it adds, and respect it. If a deep area stands on a shallow one, teach the parts it needs deeper.

## Write it down

`plan/target.md`: goal, used for, areas with depth, **not now** (and why), and **done when**: one real proof, like a program they make alone or a test like the real one.
`learner/profile.json` from `templates/profile.json`. `pace` starts `slow` when it's new to them (`level` `none` or `some`; read `beginners.md`), else `normal`. Learned it once and forgot most? `rusty`, and `normal`.
New to the subject? `"skip_diagnostic": true`.

```
./labctl journal onboard "goal: …; used for: …; areas: <area=depth>; not now: …; done when: …"
```
