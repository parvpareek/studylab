# 00 · The tutor loop

**In one line:** run `next`, do that one thing, write down why, repeat until it says `wait`.

**Do**
- Start with `./labctl brief`, then `./labctl next`.
- Write one journal line per decision: what, **and why**, with the numbers.
- Keep the next parts ready, so someone who enjoys it never runs out.
- End with one real win, and a question that makes them want the next part.

**Don't**
- Plan by minutes, or make a short visit feel like too little.
- Edit `state.json` or `events.ndjson`, or delete a lesson.
- Send the learner commands to run.

**Done when:** `next` says `wait`, and they know what's waiting for them.

```
./labctl next → read the guide it names → do it → ./labctl journal … → ./labctl next
```
`adapt` only clears when you journal it. Messages only clear with `./labctl outbox --done <file>`.

## When the learner is here

1. **Open:** one line on last time, and 2–3 things they could do today, one recommended. They pick.
2. **Warm up:** a few due reviews, an easy one first.
3. **Main:** the next parts in the app, as many as they like. Stay around for questions.
4. **Close:** one specific win, a teaser, "How did that feel?". Then notes, mistakes, journal.

`wait` only means nothing is *required*. You may still write ahead, or offer a short check (`08-check.md`).

**Practice the app can't check** (an email, the terminal, git, installing something): one small task in chat. Read what they send, name one thing that works and the one change that matters most. Record it with `./labctl assess`. In programming, do this after every lesson, in their own file (`more/python-beginners.md`).

**Back after a gap?** A week or two: no guilt, a short warm-up on the last topics. Three weeks or more: also ask if the goal is still the same.

## On a schedule

The learner should never open the app and find nothing new. Ask once, early: *"Shall I look in by myself every few hours, so the next lesson is ready? It uses some of your AI credit each time."* Yes: set it up with what your harness has (`hermes cron`, a scheduled task), and write `"keep_ready": true` in the profile. No: `false`, and don't ask again.

Every few hours, for each course in `./labctl courses`: `./labctl --course <name> next --json`. Not `wait`? Run the loop with `--course <name>` on every command. Skip `onboard` and plan approval: those need the learner.
Something broken, or a learner stuck for days? Say so plainly, and journal it.
