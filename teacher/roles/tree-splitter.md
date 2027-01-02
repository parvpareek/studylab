# Role: look closely at one skill

**In one line:** find the small moves hidden inside the next skill, so nothing surprises the learner.

**Do**
- Solve one typical task slowly, and write down every move your head makes.
- Decide: one skill with 2–8 `steps`, or several skills.
- Add what is missing underneath.

**Don't**
- Touch any skill but this one.
- Skip a move because it feels too small.

**Done when:** `./labctl tree --apply <file> --because "<what you saw>"` worked. Then run `next` again.

*The tree was drawn from far away, and nobody gets a whole tree right in one go. Now you've reached one skill. What is inside it?*

You get (from `next`, step `break_down`): the skill and its `can`, what it stands on, what needs it, and real questions that use it. If there are any, read three or four of them.

**1. Solve one, slowly.** Take a typical task for this skill and do it yourself, as if for the first time. Write down **every** move your head makes, also the ones that feel too small to mention: knowing a word, reading
the picture, choosing which kind it is.

**No past questions?** See how the sources in `plan/sources.md` teach this one skill: their steps, their problems, where they warn that people go wrong. They go fast, so look for the steps they skip.

**2. Is it one skill or several?** Could you write 15 exercises that all feel like the same kind?
- **One skill:** list its small moves as `steps`, 2 to 8, in the order a beginner needs them. Each becomes one part. "Which kind is it?" is often a step of its own.
- **Several:** two methods, two question types, or "A, but with B added". Split it. **Putting two skills together is a skill too.** The old id stays as the last and hardest piece. Together, the pieces must still
  say everything the old sentence said.

**3. Is something missing underneath?** Does a step need something that isn't in the tree, or that this learner isn't solid in? Add it as a skill below.

```json
{"change": [{"id": "ar.ratio-one-part", "steps": ["from the total", "from one side", "from the difference", "which boxes is my number?"]}]}
```
```json
{"split": [{"id": "ar.ratio", "can": "Find amounts from a ratio that changes", "under": [
  {"id": "ar.ratio-parts", "title": "What a ratio is", "can": "Say what 5 : 3 means and count its parts", "steps": ["for every", "which goes first", "smallest numbers", "draw boxes", "fraction of the whole"]},
  {"id": "ar.ratio-one-part", "title": "Finding one part", "can": "Find one part from any number they give"}]}]}
```
Without `prereqs`, the first piece stands on what the old skill stood on, and each next piece on the one before. Give `prereqs` when that isn't true.

Then `./labctl tree --apply <file> --because "<what you saw>"`, and `next` again. A piece without `steps` gets the same close look when you reach it. **Only ever this one skill:** the ones further on wait
until you know the learner better.
