# Teaching from a book, or from the news

*When a subject is mostly facts and ideas that good books already explain: history, polity, geography, biology, economics. Also for daily news.*

**In one line:** you read the book, so they don't have to. They get small parts and a quiz, and always know what's next.

**Do**
- Download the book, read the pages yourself, then teach them here, in simple words.
- Make every question from something the part taught, and say which page has it: `from`.
- Ask what it means and where it applies, not only names and dates.
- Use the past papers to choose what gets the most time.

**Don't**
- Send them off to read a chapter. That's where people get lost or stop.
- Copy the book's sentences, or add a fact you didn't find in it or another source you name.
- Teach a whole chapter in one part.

**Done when:** they can answer new questions on it with nothing to look at, now and again a week later.

**Match:** `templates/example-lesson-book.md`.

## The book

1. **Get it** from the publisher or another free, legal page. NCERT: one PDF per chapter at `ncert.nic.in`. `./labctl bank fetch <link>… --book` saves it in the course's `books/`. It's slow sometimes; the download carries on by itself. The site refuses? Ask the learner for that one file.
   It stays on their computer: never in a public repo, never shared.
2. **Open it.** It needs a PDF reader (`poppler`, or `pypdfium2` in a temporary Python environment): ask before you install anything. Look at pages with maps, tables and pictures too; say in words what matters in them.
3. **Put it in the tree.** One chapter is usually 3–8 skills. Give each a `can`, and `"read": "keps201.pdf, pages 2-3"`. `next` then shows you which pages to open.
   The book's order is a good start. What the goal needs decides what stays: a chapter no past question touches can wait.

## One part

1. Read the pages. Write down, for yourself, each thing worth knowing and its page.
2. One idea per part, as always: a problem, a guess, then the idea. The book's own example is often made for a classroom. Use a better one from their life, and don't say it's from the book.
3. `From: Indian Constitution at Work (NCERT, class 11), pages 2–3` on the part, and the page on each question. `push` checks that it's there.
4. **6–10 questions, half typed:** remember it (a word, a name) → recognise it in a new situation → tell it from its lookalike → one in the exam's own style.
5. Check each answer against the page once more. The book is old, or wrong? Say so, with the newer source.

**Facts that must simply be known** (dates, articles, rivers): a small drill with `items` (`more/drills.md`), after they understand why it matters.
**Want to read the book itself?** Good, tell them the pages. It's an extra, never the lesson.

## The news

For an exam that asks about it: write `"news": "polity and economy, for UPSC"` in the profile, and `next` starts a file each day, once the last one is read. One short lesson on one story, `role: review`:
1. **What happened,** in three or four plain sentences. Two sources, official if there is one. `from`: the source and the date.
2. **What it stands on:** the skill in the tree it belongs to. Tag it. They haven't learned that yet? Teach the one thing they need, or leave the story for later.
3. **3–5 questions:** one on the fact, the others on the idea behind it.

Pick by the syllabus, not by how loud the story is. Most days have one that matters, some have none. Stories get old: once a month, one mixed check on those that still count.
