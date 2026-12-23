# Evals: is the teaching getting better?

**Quality = would a good human teacher be happy with what the tutor did for this learner?** In practice: every
sitting they learn something new and it's engaging at the level they're at (not lost, not bored), they actually
learn it, it's correct, it fits *them*, and the tutor keeps adjusting as it learns about them: responsive, not jumpy.

No formulas. A judge reads what happened and answers six questions in words. To improve, we change one thing and
ask the judge which run it would rather have learned from.

## The pieces

| File | What it is |
|---|---|
| `learners/<name>.md` | the learner as the tutor meets them: situation and what they say in chat |
| `learners/<name>.json` | the learner's hidden behaviour (what they know, their misconceptions, when they speed up). **The tutor never reads it.** |
| `sim_learner.py` | plays one sitting in the app for a learner, deterministically, from the .json |
| `tutor.md` | instructions for the agent playing the tutor during a run |
| `blind.py` | prepares two runs for a blind comparison: neutral names, random order, tutor's own notes removed |
| `judge.md` | instructions for the judge: six questions, and the side-by-side comparison |
| `results.md` | one entry per run: what changed, the verdicts, keep or revert |

Learners: **sam** (total beginner, finds their feet after a few sittings), **priya** (learned it in college,
forgot, old habits), **aijob** (student aiming for an AI engineer job at an IT services company: Python, DSA,
LLM apps), **interview** (working developer brushing up Python and DSA for interviews in 3 weeks; fast).

## Running one learner

Any agent harness works. With Claude Code, start a fresh agent (it must not know what we're testing) with:

> Read `evals/tutor.md` and run it for learner `<name>`, run id `<run>`.

It works in `evals/runs/<run>/<name>/` (a sandbox `STUDYLAB_HOME`), does the onboarding chat (playing the
learner's replies from the .md), and then alternates: tutor work until `next` says `wait`, one learner sitting
(`sim_learner.py`), and so on, for 6 sittings. Then a **separate** fresh agent:

> Read `evals/judge.md` and judge `evals/runs/<run>/<name>/`.

For a comparison: `python3 evals/blind.py <A> <B> <name>`, then a fresh agent with *"Read `evals/judge.md` and do the
side-by-side comparison in `evals/runs/blind/<n>`."* Don't tell it which run is newer or what changed. If the win is
slight or a surprise, run `--swap` and ask another fresh judge: a pick that flips with the order is a tie.

**Keep runs cheap.** The default run is two learners, **sam** and **aijob**, with Sonnet as tutor and Opus as judge
(4 agents; the judge is the cheap part and the measurement everything rests on). Bring in priya or interview only when a change targets rusty or experienced learners. Run after a
meaningful change, not after every tweak.

## Hill climbing

1. Change **one thing** (a guide, a template, a command). Fixes made between runs count as changes too: write them down.
2. Run the learners it should affect (all four if unsure).
3. Compare with the best run so far, side by side. Keep the change if it wins or ties on those learners and loses
   on none; otherwise revert it.
4. Write the entry in `results.md`, including anything surprising the judge or the tutor said.

Every few runs, a human reads one judged run and says whether they agree with the judge. If not, fix `judge.md`.

## Limits (know what this can't tell you)

- **It finds bad lessons; it doesn't measure learning.** Only a real person using it does that.
- The pretend learner is crude: it can't be confused by a badly worded brief, only by what it's scripted to get wrong.
  Lesson *wording* is judged by the judge reading it, not by the learner's results.
- Differences of one or two answers mean nothing.
- Never exercised: a real chat, the learner's questions, coming back after a gap, finishing a course, the web app.
- Runs before base4 used an older simulator (luck by question id, no cost for long lessons), so compare their lessons,
  not their scores.
- Sittings are compressed: a "day" passes by ageing the review deck, not the clock.
