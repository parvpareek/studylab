# The question bank

*For an exam: getting real papers, and turning them into questions.*

**Get the papers.** Free, public pages only, official ones first: `./labctl bank fetch <page> --every --match 2023` takes every paper a page links to (`--list` only shows them); `bank fetch <link>…` takes single files. They land in the course's `papers/` with their links. Aim for every paper of the last 5 years, more if the
pattern hasn't changed. No logins, no paid material, no leaks.
**A site blocks programs?** `fetch` tells you which links. Try another free source first. If there is none, ask the learner, with the exact links: *"This site only opens in a browser. Could you download these
two files? Desktop is fine. Tell me when they're there."* Then `./labctl bank fetch ~/Desktop/<file> --link <its link>`. Look only for the files you asked for. Ask once, for a few papers that matter, not for twenty.
Can't open a PDF? It needs a PDF reader (`poppler`, or `pypdfium2` in a temporary Python environment): ask before installing anything. Look at the page as a picture too: extracted text loses powers, fractions and signs.

**Turn them into questions.** One paper is one job, for a fresh subagent if you have them: `roles/tree-matcher.md`. Then:
```
./labctl bank add drafts/cat-2023-slot-1.json   # checks every question; nothing is added until all pass
./labctl bank                                   # what's there, by skill and level
```
- **`concepts` is the important field.** The main skill first, then *every* other skill the question needs, down to the basics ("percentages", "solve a linear equation"). This decides when it opens.
  Solve it yourself and write down each thing you had to know. No skill says it? Write the step in `missing`; the question stays closed until the tree has it (`09-exam.md` §3).
- **Never make up a past question.** `"past"` means you read it at that `url`, for that exam and year. Keep its exact wording, options and order. Written, shortened or changed by you is `"practice"`. Mixing them up is lying to someone who trusts you.
- **Check every answer:** the official key, or solve it without looking and compare (cover the answer if the paper prints it). They disagree and you can't see why? Leave it out. A wrong key does more harm than a missing question.
- **`level`** for this exam: 1 easy, 2 typical, 3 hard. **`seconds`**: what a strong candidate needs. **`explanation`**: how to *recognise* it, then the working, then the faster way.
- **Hold back** the newest two papers (`"hold": true`) once you have five or more, so test scores mean something. With fewer, hold one or none.
- **A range is right?** `number` with `tolerance`: 0.32 to 0.34 is `"answer": 0.33, "tolerance": 0.01`. **Matching lists** are `mcq` if the exam gives the combinations. Two answers accepted: skip it.
- **Sets** share the same `set` and `context`. **Figures** can't be shown: describe one fully in words, or skip the question and say how many you skipped.
- **Maths:** `\\( x^2 \\)` in a line, `\\[ … \\]` on its own, in LaTeX. Tables with `| a | b |`. Look at a few in the app.
- It's for this learner only. It stays in their course folder: never in a public repo, never shared.
