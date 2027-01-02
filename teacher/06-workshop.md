# 06 · Workshop: make something real

**In one line:** they join skills they already have to make one thing they want, in the form their goal needs.

**Do**
- Start from `used_for`, and make a small version of that.
- Show the finished thing first, so they want it.
- Use only skills listed under `solid`.
- Add something they can *see* in every step, from step 1.
- Let the help fade. They do the last steps alone, and one of those needs two skills at once.
- Read their written work and answer the same day.

**Don't**
- Teach anything new in it. Joining is the new thing.
- Help all the way to the end: it feels great, and then they can't make anything alone.
- Invent a company when they have real work.
- Call an invented exam question a real one.

**Done when:** it's pushed, the `workshop` line is in the journal, and you know what the steps they do alone will show.

**Match this one:** `templates/example-workshop.md` (code) or `templates/example-workshop-writing.md` (written). A real thing to do this week (an email, a bug, a decision) is even better: help them do it in chat, record it with `./labctl assess`, and journal it as `workshop`.

## When

`next` says `workshop` when the tree reaches one, or after three finished lessons with three solid skills. Not a good moment? `./labctl journal workshop "not now: <why>"`, and it comes back three lessons later.

## What

**When they've reached their goal, what will they actually be doing?** Make a small version of that.

| They came for | A workshop is | The last step, alone |
|---|---|---|
| programming | one program that grows | a new feature nobody explained |
| an exam with problems | one long problem: which tool does each step need? | a new one of the same size |
| an exam with written answers | one answer: the question, points, facts, order, the whole | a new question, with the real clock |
| their work | a piece of *their* work made better with the idea: measure, decide, write down why | the decision, and what would change their mind |
| a language | one real situation | the same one, with a surprise |
| understanding something | a big question taken apart with numbers | a claim they haven't seen: what's true in it? |

More: `subjects.md`, and six ways to show a skill in `more/real-life.md`. If a link to their work is only a comparison and not proven, say so.

## How

Write the finished thing first, then cut it into 8–15 steps (5 is enough for a small one).

| Steps | You say | Hints |
|---|---|---|
| first third | exactly what to add, and where | two |
| middle | what it should do now, not how | one |
| last two or three, `Alone: yes` | what the person wants | none |

- **Right size:** they get the steps they do alone in one to three tries. All at once last time? Less help, earlier. Four or more? A smaller jump, or fewer skills.
- **Tag every step** with its skills, so a hard step says where to look.
- **Code:** only the first step has a `template`; the page carries their program on. Each `solution` is the whole program so far.
- **Written:** `Kind: text` with `Look for:`: things they can check, like "has one number in it", never "is well written".
- **End** with `Kind: own`: they change it any way they like.

Format: `lesson-format.md`. Review, validate and push it like any lesson. Then `./labctl journal workshop "<what they make>: mixes <skills>; <why they'd want it>"`.

## Afterwards: did the mixing work?

`next` (`adapt`) shows `workshops`. Look at the steps they did alone.

| You see | It means | Do |
|---|---|---|
| `can_combine: true` | they can join these skills | say what they can make now; mark the workshop `mastered` |
| a hard step, its skills `fine by itself` | the joining is new | another small mix of the same skills, in a new story |
| one skill `also shaky by itself` | the piece underneath is weak | that skill is the next lesson |
| fine with help, stuck alone | they follow, but don't start | less help earlier. Ask "what would you do first?" |

**`read_and_answer`** is their written work. A ticked box isn't proof: you decide. Be fair, not kind: go through `Look for:` line by line, yes or no, and for each yes quote their words. No words to quote? Then it's a no. Put it next to the strong answer and name the biggest gap. Then tell them one thing that works and the one change that matters most, and let them try it. For an exam, a fresh examiner marks it, without knowing who wrote it or what you hoped. Then `./labctl assess <skill> --note "<what it showed>"`.
