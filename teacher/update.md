# After an update of StudyLab

**In one line:** bring the course up to date once, quietly, and the learner loses nothing.

**Do**
- Read the guides again. What you remember may be old.
- Rewrite only parts they haven't opened, the next two first.
- Put the next one or two workshops in the tree.
- Tell them in two or three lines what they'll notice.

**Don't**
- Change a part they opened, their answers, or what they finished.
- Make a new plan, or rename an id.

**Done when:** `./labctl journal update "<what you changed, and what you left>"`. This step then goes away.

1. **Read again:** `principles.md`, `04-author.md`, `lesson-format.md`.
2. **The tree.** Give the next 10 skills (`next_skills_without_can`) a clear `can`. Break the very next one into its steps (`roles/tree-splitter.md`). Keep ids, and what is taught. No new approval unless the goal changes.
3. **Parts they haven't opened** (`unopened`): each comes with what it misses. Rewrite the next two now: a problem they'd want solved, a guess, and `map` rows. `./labctl edit <lesson>` opens it as a file. Keep every `Id:`. The rest can be `(planned)` until they're close.
   Learned five tools or more already? Start with one short review lesson that puts them on the map, like `templates/example-map.md`.
4. **Not solid yet** (`not_solid`): older lessons often had too little practice. That isn't their fault, and they don't repeat the lesson. If the next skill needs it: short, fresh practice first (`04-author.md` §6).
5. **Workshops** (`06-workshop.md`). Ask in one question where they'll really use this, and write it in the profile as `used_for`. An old "build something" skill becomes one: `"kind": "workshop"`, with the skills it mixes as `prereqs`.
6. **Tell them,** for example: *"New lessons start with a problem and let you guess before they explain. Every few lessons, you make something real. All your work is still here."* Was the app open? Ask them to reload the page.
