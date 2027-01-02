# StudyLab

**Tell your AI agent what you want to learn. It becomes your tutor: it plans, writes lessons, watches how you do, and adapts.**
Everything runs on your machine.

![A lesson in the StudyLab app](docs/images/lesson.png)

## Start

You need Python 3.10+ and an agent that can read files and run commands, such as
[Claude Code](https://claude.com/claude-code) or Hermes. There is nothing else to install.

```bash
git clone https://github.com/parvpareek/studylab.git
```

Open your agent in the `studylab` folder and say:

> **I want to learn Python.**

It creates the course, opens the app in your browser and asks about your goals. If it doesn't, say *"Read AGENTS.md and
teach me"*. From then on, just talk to it. You never need to run a command.

| You say | It does |
|---|---|
| "Let's continue" | picks up where you left off, even in a new session or a different agent |
| "I also want to get better at writing" | starts a second course beside the first, with its own plan and link |
| "This is too easy" | changes the pace |
| "How am I doing?" | reads your results and tells you |

You study in the app: short lessons, quizzes, code exercises and reviews. You talk to the tutor in your agent.

**Works for** things you can practise on a computer and check: programming, exams, data, writing, a new idea for your job, understanding how something works.
**Not for** things it can't see, hear or check: speaking, instruments, sport, drawing, or work where a mistake hurts someone. The full list: [teacher/subjects.md](teacher/subjects.md).

## Why it exists

Asking a chatbot to teach you works for an afternoon. Then it forgets who you are, explains instead of making you practise,
and never checks whether last week stuck. StudyLab gives the agent what a tutor needs:

- **A memory.** Your goal, plan, mistakes and results live in plain files, so any agent can carry on next month.
- **A way to teach.** Playbooks for interviewing you, planning, writing lessons and judging when to speed up or slow down.
- **Real files, not just a box.** After each programming lesson, the tutor helps you write and run the same thing in your
  own files, the way software is really made.
- **Real practice.** Quizzes you answer without notes, code that has to pass hidden tests, and reviews spaced over weeks.
- **Things you make.** Every few lessons, your skills come together in a workshop: a program you'd really use, a whole exam answer, or a piece of your own work. The help fades, and the last steps
  are yours alone.
- **Exams.** Say "I want to ace CAT" or "JEE". The tutor researches the exam, collects past papers on your computer, and breaks the questions
  into skills. You make each skill automatic, and real questions open up as soon as you have every skill they need.
- **Honest evidence.** The code records facts; the agent judges them and writes down why. Something counts as learned only
  when it holds up in a later session.

## How it works

```
 you ──► web app ──► events.ndjson, state.json ──► ./labctl brief / next ─────────► agent
  ▲                                                                                      │
  └──────── new lessons appear on Today ◄──── ./labctl push ◄── teacher/ playbooks ◄────┘
```

1. **Onboard**: what you want to be able to do, why, and what you already know. The tutor splits your goal into
   areas and offers depth options for each, in that area's own words; you pick, and can change them any time.
2. **Placement check**: a short, ungraded quiz, so the plan skips what you know.
3. **Plan**: a map of concepts with prerequisites, grouped into tracks. You approve it. There is no schedule: do as
   much or as little as you like.
4. **Lessons**: one topic, usually in ten small parts, all listed up front. The tutor writes a few at
   a time, using how the earlier ones went. Each part answers one question and has a short quiz on just
   that; the last parts mix the earlier ones, and a synthesis tries it all somewhere new. The tutor adds a part when
   something isn't clear, and removes steps you already know. Wrong answers come back on a 1 → 3 → 7 → 14 → 30 day
   schedule, at most 8 at a time.
5. **Adapt**: the app keeps the facts (first-try answers, reviews, code runs, how each part felt); the tutor
   reads them, judges like a human tutor would, and writes down why. It speeds up when it's easy, re-explains from
   a different angle when something doesn't land, and asks you when the signals are unclear. First-timers start slow.
6. **Talk back**: **Ask tutor** when stuck, or to ask for something different; one tap says how each part felt.

## What works well, and what doesn't yet

This is an early version.

- **Programming in Python is the best supported.** Code exercises run Python only.
- **Other subjects work through lessons, quizzes and review.** Anything that needs a person to read it, such as a
  paragraph you wrote, is practised in chat with the tutor. No non-programming course has been tested properly yet.
- **Tested so far with simulated learners, not real ones** (see [`evals/`](evals/README.md)). If you try it, please open an
  issue about anything boring, confusing or too long.
- **Exam courses are new.** Past questions are found, tagged and checked by the AI, so an answer can still be wrong: tell your tutor. Questions
  that need a picture are described in words or left out. No score or rank is promised.
- **macOS and Linux.** It should work in WSL on Windows, but that's untested.
- **Lessons are written by an AI.** Every code solution is run before you see it, and a second agent reviews each lesson
  when your tool supports that, but mistakes are still possible.

## Privacy and safety

- The app has no account, tracking or cloud service. Your data stays in `~/.studylab`. Your agent does send what it reads
  to its own AI provider, as it always does.
- The app only listens on your own machine and refuses requests from other websites.
- **Exercises run real Python on your computer, without a sandbox.** Packs from outside the repo are
  refused unless you allow them; read their tests first.

## What's in the repo

| Path | What |
|---|---|
| `AGENTS.md` | entry point for the agent (Claude Code reads it via `CLAUDE.md`) |
| `teacher/` | principles, one short guide per step, `more/` (details), `templates/` (finished examples), `roles/` (jobs for helper agents) |
| `docs/PROTOCOL.md` | lesson JSON format, events, state, HTTP API |
| `app/` | the web app and `labctl` (Python standard library only) |
| `packs/` | ready-made lesson packs: `./labctl pack list` |
| `~/.studylab/courses/<name>/` | your data: lessons, progress, profile, plan, journal. Never inside the repo. |

You can learn several things at once: each course has its own plan, progress and link. Set `STUDYLAB_HOME` to
keep data somewhere else.

## Driving it yourself

The agent does all of this for you, but you can too:

```bash
./labctl init demo --pack packs/systems-prep   # a course from a ready-made pack
./labctl open --browser                        # open the app
./labctl next                                  # what the tutor should do now
./labctl --help
```

## Contributing

Run `python3 tests/run_all.py` before opening a pull request. Keep `app/` free of dependencies and the web app free of a build
step. Everything follows from one truth: the skill tree, and how solid each skill is (`teacher/principles.md`). A feature that doesn't make a skill solid,
or show whether it is, doesn't belong. The other design rule is that **the agent judges and the code keeps facts**: no formulas that decide what someone knows.

To change how it teaches, edit the playbooks in `teacher/`, then compare before and after with [`evals/`](evals/README.md).
Lesson packs for new subjects are welcome; the format is in [`docs/PROTOCOL.md`](docs/PROTOCOL.md).

## License

[MIT](LICENSE)
