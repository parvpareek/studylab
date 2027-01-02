# 01 · Onboard: what they want, and how deep

**Goal:** you and the learner agree on what they want and how deep to go in each part of it.
**Output:** `learner/profile.json` (`"status": "complete"`), `plan/target.md` with its draft line deleted,
and a journal line. `next` stays on `onboard` until the profile is complete and the draft line is gone.
(`./labctl check` complains about the missing curriculum until the plan step; that's expected.)

It's a conversation, not a form: 2–3 questions per message, about 3–5 exchanges. Use the learner's words.

**Can we teach this well?** Look at `subjects.md` first. If it's something we don't actively support, say so now, kindly, with what we can offer instead.

## 1. Ask what they want

| Ask about | Goes in |
|---|---|
| What they want to be able to *do* when this is done. Push gently from vague to concrete: "an AI engineering job" → what kind of company, which country, what level? | target `Goal`; profile `goals`, `subject` |
| Why now: job, project, curiosity | profile `why` |
| Where they'll really use it, and what that looks like: an exam answer, a program, a decision at work, explaining it to someone. Learning for work? What are they building or deciding **this month**? | profile `used_for`: everything they make here is a small version of it |
| Where they stand: what they've done with this or anything close | profile `background` |
| How they like to learn: examples or theory first, short or thorough, analogies | profile `style` |
| Anything they'd like to build along the way | profile `style.project_ideas` |

**Don't ask how much time they have.** They'll do as much as they want to. Your job is to make the next part worth doing. (If
they mention an exam or interview date themselves, note it in profile `deadline` and teach what matters most for it first.)

**An exam?** Set profile `exam` to its name and year (`"CAT 2026"`). Ask for the score, rank or college they're aiming for, what they've scored so far, and which section worries
them. You'll research the rest (`09-exam.md`), so don't quiz them on the pattern. **A job?** Offer to look at a few real job posts together.

## 2. Propose areas, each with depth options

Break the goal into **3–8 areas** (they become the tracks in the curriculum). For each area, offer **2–4 depth
options written in that area's own words**, and mark the one you recommend for their goal with a one-line
reason. There is no fixed scale. Each option says what they'll be *able to do*, with a concrete example; typical
rungs to adapt: *get things done* → *understand how it works* → *why it's built this way* → *build it yourself*.
Don't recommend deeper than the goal needs. Depth is how far down, not how hard: a beginner can go deep.

> **Python**
> - *Get things done*: write and debug scripts and small APIs yourself. **(recommended: what the job and the interviews need)**
> - *Understand how it works*: predict what code does, including the surprising cases.
> - *Under the hood*: how the interpreter, memory and objects work; build small versions of built-ins.

They pick per area. Say plainly that they can change it any time. If they pick deeper than you recommended,
say what it adds (more lessons before they reach the goal), and respect it.

## 3. Check it holds together

Before writing it down:
- **Depth follows dependencies.** If an area they chose deep relies on one they chose shallow, say you'll teach
  *the parts it relies on* deeper.
- **Not now.** List what you're leaving out or keeping shallow, and why, so they see what they're skipping.
- **Done when.** Agree on one concrete proof: a project they build alone, or a test shaped like the real thing
  (a job's coding round, an exam paper).
- **The thread** (optional): one project that grows through the course and ties the areas together.

## 4. Write it down and read it back

- `plan/target.md` (created by `labctl init` from `teacher/templates/target.md`): Goal, Areas with the chosen
  depth and why, Not now, Done when, Re-check.
- `learner/profile.json` from `teacher/templates/profile.json`. Starting `pace`: `slow` for someone new to the
  subject (`background.level` `none`/`some`), otherwise `normal`. For a first-time learner, read `beginners.md` too.
  **`rusty`** = learned it once, mostly forgot (e.g. Python in college). Start `normal`, not with beginner lessons:
  it comes back much faster than learning it the first time.
- Tell them about the one-tap **"How did that feel?"** buttons after each quiz, and ask them to use them.

Read the target back in plain words. Fix what they correct. When they agree, **delete the draft line** at the top
of `target.md` and set the profile's `"status": "complete"`. Set `"skip_diagnostic": true` for someone new to
the subject (a placement check would be all "I don't know"); otherwise `next` asks for one.

```
./labctl journal onboard "goal: <short>; areas: <area=depth, …>; not now: <…>; done when: <…>"
./labctl next
```

Anything you notice about them as a person along the way ("nervous about maths", "learns by building") goes in
`learner/notes.md`, dated.
