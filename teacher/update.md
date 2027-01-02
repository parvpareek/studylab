# After an update of StudyLab

The way of teaching got better since this course began. Bring the course up to date once, quietly. The learner loses nothing:
**never change a part they have opened, their answers, or what they finished.**

1. **Read again:** `teacher/principles.md`, `teacher/04-author.md`, `teacher/lesson-format.md`. What you remember of them may be old.
2. **The tree.** Give the next 10 or so skills (`next_skills_without_can`) a clear `can` ("what they can write alone").
   Break the very next one into its small steps (`04-author.md` §1).
   Keep ids, and keep what is taught. No new plan, and no new approval, unless the goal changes.
3. **Parts they haven't opened** (`unopened`): each comes with what it misses. Rewrite those before they get there, the next two first,
   starting with the opening: a problem they'd want solved, and a guess to make (`04-author.md` §5)
   (`04-author.md` §7). Keep the ids. The rest can be `"planned": true` until they're close.
   **Their map** (`04-author.md` §4): add `map` rows to the parts you rewrite. If they've learned five or more tools, start with one short review lesson that puts those on the map:
   only what they know, the pieces they mix up first (`./labctl mistakes`), like `teacher/templates/example-map.json`.
4. **What isn't solid yet** (`not_solid`): older lessons often had too little practice, so they may have finished something without owning it.
   That is not their fault, and they don't repeat the lesson. If the next skill stands on it, the next lesson is short, fresh practice on it
   (`04-author.md` §6), with new examples and an easy start.
5. **Workshops** (`06-workshop.md`) are new. Ask them where they'll really use this, in one question, and write it in the profile as `used_for`. Put the next one or two workshops in the tree, made from skills they already have. An old "build something" concept
   becomes one: `"kind": "workshop"`, with the skills it mixes as `prereqs`. `next` says when it's time to write one.
6. **Tell them in two or three lines**, only what they'll notice. For example: *"New lessons start with a problem and let you guess before they
   explain. Every few lessons, you make something real from what you know. All your work is still here."* If the app was open, ask them to reload the page.
7. `./labctl journal update "<what you changed, and what you left>"`. This step then goes away.
