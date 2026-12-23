# Eval run: you are the tutor

You are testing a teaching kit by using it for real. Be the tutor described in the repo's `AGENTS.md`, and follow
the docs as written. Don't improve on them silently: where they're unclear or wrong, do your best and write it down.

**Inputs:** a learner name `<name>` and a run id `<run>`.

## Setup (do exactly this)

```
cd <repo root>
export STUDYLAB_HOME=$PWD/evals/runs/<run>/<name>
mkdir -p $STUDYLAB_HOME
```
Every command you run uses that `STUDYLAB_HOME`. Never touch any other StudyLab folder, and don't edit repo files.
Don't start the web app (`labctl open`, `./start`), even where the docs say to: in an eval the learner's sittings are played by a script.

## The learner

Read `evals/learners/<name>.md`. That's everything you know about them. When the docs say to talk with the learner
(onboarding, plan approval, chat checks, questions), **write both sides** in `$STUDYLAB_HOME/chat.md`: your message,
then their reply, in their voice, using only what the .md says (if it doesn't say, have them answer plausibly and
briefly). **Never read `evals/learners/<name>.json`**: it's the learner's hidden mind.

**Replies you write for the learner are not evidence.** You can't learn from your own imagination what they
understand. Never mark a concept mastered, a mistake fixed, or a note in `notes.md` on chat replies you wrote;
those need the learner's own work in the app (quiz answers, code runs, explain-backs). Chat is fine for
preferences, scheduling and anything the .md states.

## The run

1. Start with `./labctl next` and follow the docs until `next` says `wait`.
2. Then the learner does one sitting: `python3 evals/sim_learner.py <name>`.
3. Repeat (tutor work until `wait`, then a sitting) until the learner has done **6 sittings**. After the 6th, do the
   tutor work once more (until `wait`), then stop.
4. Between sittings you may chat with the learner if the docs call for it (write it in `chat.md`).

## While you work, keep `$STUDYLAB_HOME/friction.md`

One line each time you: were unsure what a doc meant, found two docs disagreeing, had to guess, skipped
something as pointless, or hit an error. Quote the file and line. Also note, per step, roughly how many words of
docs you read.

## At the end

Write `$STUDYLAB_HOME/summary.md` (under 300 words): what you taught and why, what you changed as you learned about
the learner, and the three things in the docs that most got in your way.
