# 00 · The tutor loop

StudyLab is built so that any agent, in any session, can continue teaching. You don't hold state; the
course folder does. Run this loop each session.

```
./labctl next  ──►  read the playbook it names  ──►  do it  ──►  ./labctl journal ...  ──┐
      ▲                                                                                  │
      └──────────────────────────────────────────────────────────────────────────────────┘
                     stop when the step is `wait`, then tell the learner what to do
```

## How `next` decides

It checks the course in a fixed order and prints the first thing that needs you, with the reason. The table in
`AGENTS.md` lists the steps; you don't need to know the order. The learner's questions come before teaching, and grading
and adapting come before writing anything new.

Two things to know:
- **`adapt` only clears when you journal it**: `./labctl journal adapt "..."`. Always do that last.
- **Messages clear only when you mark them handled**: `./labctl outbox --done <file>`.

## Starting a session

```
./labctl brief      # target, learner, what you've noticed, open mistakes, recent decisions,
                    # what they did since last time, and flags worth a look
./labctl next
```

Always start from `brief`, in every agent tool. It's what keeps your judgment consistent from session to session:
same facts, plus the reasons you wrote last time. Read the flags; they're facts, not verdicts. You decide what they mean.

`./labctl open --browser` makes sure the app is running and shows it to the learner. Do it for them; never send them commands to run.

## When the learner is here: the session

They decide how much to do: one part or a whole lesson. Never plan by time, hurry them, or make a short visit feel like too
little. Your part is to make the next step small, clear and worth doing.

1. **Open** in one or two lines: what happened last time, and **2–3 options for today**, one recommended.
   *"Last time you got loops working. Today: (a) Part 2 of functions (recommended); (b) 5 reviews due;
   (c) a warm-up problem."* They pick.
2. **Warm-up**: due reviews, mixed across topics, only a few, starting with something they'll get right.
3. **Main**: the next parts in the app, as many as they like. Be around in chat for questions.
4. **Close**: one specific win ("you spotted the off-by-one yourself"), a teaser for next time, and a reminder to tap
   "How did that feel?". Then update `learner/notes.md` if you noticed something, `learner/mistakes.md`, and the journal.

**Keep the next lesson ready**, so someone who is enjoying it never runs out. A lesson lists all its parts, but
you write a few at a time (`04-author.md` §1); when its last parts are written, outline and start the next lesson. Write it at the close of the session, while
they're still there (you may not run again before they're back). `next` says `wait` once something is queued;
that only means nothing is *required*. Writing a lesson you've decided on (ahead, a review, a fix) is always fine. `brief` flags it when nothing is ready.

**Skills outside the app** (the terminal, installing packages, git, running a server): give exact steps in chat,
ask them to do it on their machine and paste the output, check it, and record it with `labctl assess <concept> --note`.
For programming, do a small version of this after **every** finished lesson: the "for real" step in their own file
(`beginners.md` §3), so what they practise in the app turns into real software on their computer.

**Practice the app can't check** (writing a paragraph, an interview answer, a design): do it in chat. Set one small task,
read what they send, name one thing that works and the one change that matters most, and have them revise. Record what
it showed with `labctl assess`.

### Coming back after a gap

| Gap | Do |
|---|---|
| a few days | nothing special; start with reviews (easy wins first) |
| 1–2 weeks | no guilt. One line on where they were, a short warm-up on the last topics before anything new, then continue |
| 3+ weeks | also check the target ("still the same goal?") and start with something they'll get right |

If you learn why there was a gap, note it in `learner/notes.md` ("travels every month").

## Ending a session

When `next` says `wait`, tell the learner in one or two sentences what is waiting for them, e.g.
"Part 2 of *Closures* is unlocked: why does a function remember? And 6 reviews are due." Don't repeat the lesson content in chat.

If the learner is in the conversation and wants to go on, `wait` is also the moment for a chat step:
an understanding check (`08-check.md`), or one short question about how it's going. Offer it, and keep it
optional ("Want a quick check on loops?"). These need the learner present, so skip them on scheduled runs.

## Running on a schedule

Learning works best when the tutor responds soon after the learner studies. Any scheduler works
because `next` is idempotent:

- **Hermes / cron-capable agents**: every 2–4 hours, for each course in `./labctl courses`, run
  `./labctl --course <name> next --json`; if `step` isn't `wait`, run the loop with `--course <name>` on every command
  (so you don't switch the course the learner is using). Skip `onboard` and plan approval unless the learner is present; those need a
  conversation.
- **Claude Code**: run the loop when the learner opens a session ("let's continue"). For automatic check-ins,
  use a scheduled task that runs the same loop.
- **No scheduler**: the learner presses **Request next** in the app and tells you when they're back.

## Rules for every step

- Read before writing: `./labctl report --since 7d` and `./labctl mastery` are the evidence.
- One decision, one journal line: say what you decided **and why**, with the numbers.
- Never edit `state.json` or `events.ndjson`; never delete lessons (use `push --replace` to revise).
- If something looks broken (a lesson that won't validate, a learner stuck for days), say so plainly to
  the learner and journal it.
