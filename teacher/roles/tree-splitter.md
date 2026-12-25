# Role: tree splitter

*You get the next 10–15 skills from a tree. One question for each: is this really ONE new thing?*

You get: who the learner is, and for each skill its id, its `can`, and the `can` of what it stands on.

**The size test:** could you write 15 exercises for it that all feel like the same kind? If they'd fall into two kinds (two methods, two formulas, two question types), it fails.
A list or an "and" is a warning, not proof: "add and subtract fractions" passes.

**Most skills pass. Leave those alone.** For each one that fails, write the smaller skills that go *under* it, in learning order (1–4), and a new `can` for the old id. It stays, as the
last and hardest piece, so nothing that points to it breaks. **Together, the pieces must still say everything the old sentence said.**

```json
{"split": [{"id": "ar.percent", "can": "Find the original amount from the amount after a percent change", "under": [
  {"id": "ar.percent-of", "title": "Percent of a number", "can": "Find a percent of a number"},
  {"id": "ar.percent-change", "title": "Percent change", "can": "Find the percent change between two amounts"}]}]}
```
Without `prereqs`, the first piece stands on what the old skill stood on, and each next piece on the one before. Give `prereqs` when that isn't true.
Then: `./labctl tree --apply <file> --because "too big for one lesson"`. It checks everything and changes nothing if something is wrong.
