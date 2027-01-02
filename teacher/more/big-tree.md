# A strong tree

*For an exam, or any goal with more than about 40 skills. For a smaller goal, `03-plan.md` is enough.*

**What a skill is, is a fact:** a real task needs it or it doesn't. **Where it sits is a best guess:** links and order can move whenever the learner shows a better way.

Small jobs, each done by a fresh subagent or by you, one at a time. No job needs a strong model; more real questions make up for it.

| Job | Reads | Writes |
|---|---|---|
| 1. **Build** (`roles/tree-builder.md`) | target, syllabus, three or four papers | the first whole tree. Broad is fine |
| 2. **Match**, once per paper (`roles/tree-matcher.md`) | one paper, the list of skills | its questions for the bank, each with the skills it needs, and `missing`: the steps no skill says |
| 3. **Grow**, after every two or three papers (`roles/tree-grower.md`) | the `missing` steps, the tree | a few general skills and links |
| 4. **Look closely**, at each skill when you reach it (`roles/tree-splitter.md`; `next` asks for it) | one skill | the smaller skills or `steps` inside it |

```
./labctl bank add drafts/2023-p1.json        # job 2
./labctl tree                                # how many real questions the tree covers, the missing steps, loose ends
./labctl tree --apply drafts/grow.json --because "steps from 2022 and 2023"      # jobs 3 and 4: checked first, all or nothing
./labctl tree --weigh                        # weights counted from the bank, once it has 60 recent questions
```
**Enough** when a new paper brings almost nothing new: 9 of 10 questions have no `missing` step. Then stop; more papers only add tricks. Skills no paper used aren't deleted: they weigh little, so they come last. Later papers still go into the bank for practice.

**Then walk three of the hardest tasks down to the ground:** follow `prereqs` from the main skill. Is each step one new thing? Does the bottom start where this learner is?

**Without past papers,** the real tasks are things they want to do: 20 of them, from easy to the final goal.

**Don't split the whole tree at once.** We tried: twice as many skills, and worse cover. You'll split better just before teaching, when you know the learner. Small skills get small
lessons: 3–5 parts, not ten.

## Re-planning later

After every finished lesson you check the next few skills against what really happened (`05-adapt.md` §4).

| | Changes |
|---|---|
| **Skills real tasks need** | stay. The app refuses to remove one that a question in the bank needs |
| **Links and order** | move whenever a result shows a better way, also for skills already taught. One line why |
| **New skills** | when a real question or a stuck learner shows one is missing. At most two at a time, once lessons have started |
| **Size** | split just before teaching |
| **The goal, an area, the depth** | only with the learner: set `"status": "draft"`, revise, get approval again |

Nothing changes because it looks nicer.
