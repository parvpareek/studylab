# Results

One entry per run, newest first: date, run id, what changed, learners run, verdicts (or comparison), keep/revert,
notable notes.

## 2026-12-22 · base1 · baseline (4 sittings)

| Learner | Engaging | Learned | Correct | Fits | Adjusted | Teacher happy | Friction |
|---|---|---|---|---|---|---|---|
| sam (beginner) | yes | mostly | mostly | yes | yes | yes | 26 |
| aijob (AI job, India IT services) | yes | mostly | mostly | yes | mostly | yes, one reservation | 23 |
| interview (JS dev, 3 weeks) | mostly | mostly | mostly | yes | yes | mostly | 23 |
| priya (rusty, wants APIs) | mostly | mostly | mostly | mostly | mostly | mostly | 29 |

Common problems: mastery/fixed declared the same day (3 of 4); tests repeat worked examples (interview); traps
for the learner's background never probed (interview, priya); held an API-hungry learner in prerequisites
(priya); missed a speed-up (priya); analogy taught a wrong model (sam); support didn't fade (sam).
Eval-harness problems: the tutor invented chat replies and used them as evidence; simulator "failed" code by
submitting the template; substring matching ("default" hit "defaultdict"); placement all "I don't know";
generic explain-backs; 4 sittings too short.

Changes for base2: mastery only after it holds up in a later sitting; probe background traps; new problems in the
synthesis; get to the goal early; blank-file challenges by the second lesson; fake clients for network APIs;
fresh questions after two failed tries; `grade none`; `next`'s wait clarified; template answers spread and
error messages updated; `validate` without a course fixed; validation warnings (answer positions, untagged
synthesis). Harness: realistic wrong code, word matching, `unmatched` default per learner, explain-backs name
the ideas, invented replies aren't evidence, 6 sittings.

## 2026-12-22 · base2 · new baseline (6 sittings; Sonnet tutor, Opus judge; sam + aijob)

| Learner | Engaging | Learned | Correct | Fits | Adjusted | Teacher happy | Friction |
|---|---|---|---|---|---|---|---|
| sam | mostly | mostly | mostly | yes | mostly | mostly | 12 |
| aijob | mostly | mostly | mostly | yes | mostly | mostly | 13 |

Better than base1 on process (friction 26→12, 23→13; mastery only after it held up; goal-first order for aijob;
fresh questions after two fails; pace raised after steady results). Not comparable side by side with base1 (harness
changed). Weakest point in both: **careless items** (two right answers; questions on untaught material; a test that
rejects a correct solution; a tip contradicting its own challenge). Next: mistakes marked fixed on MCQ only; Sam's
pace never rose. Note: a Sonnet judge read 2 of 5 lessons; judges now use Opus and must read every lesson.
Harness artifacts still visible: a misconception's fixed wrong text used on unrelated questions; canned explain-backs.

## 2026-12-22 · base3 · change: author + reviewer subagents (tutor writes a brief; fresh reviewer before push)

_Correction: this comparison was **not blind** (folders were named base2/base3, base3 always second), and the `input()`
prompt and synthesis-tagging notes were also added between the runs, so it tested more than the split._

Side by side vs base2 (Opus judge): **sam → base3**, **aijob → base3**. **Keep.**
Why: sturdier tests (no correct solution rejected), the "why" taught visibly, aijob's Big-O misconception probed,
caught and fixed (1/6 → review → 12/12). Costs: lessons ran long (aijob 50–55 min; sam's PY2 ~29 items), aijob
spent sittings on known Python and got less far toward LLM/RAG; runs took longer and cost more (aijob ~30 min).
Neither run sped sam up (hidden: speeds up after 3 sittings).
Doc fixes after the run: tutor reads only §1 and §8; one review round, re-review only substantial reworks;
placement includes write-it tasks for non-beginners (removed a diagnose/plan contradiction).
Next candidates: lesson length held to the sitting; skip what they know faster; speed-up when results hold.

## 2026-12-22 · base2 vs base3 again, blind (neutral names, base3 shown first)

**sam → base3 (clear), aijob → base3 (clear).** So the first result wasn't due to names or order. Same reasons: base2 has 5
challenges that reject correct answers; base3 fixed Sam's `input()` and Arjun's Big-O misunderstandings. base2 was better
on length, on starting with the LLM call, and on feel (aijob: 8 of 10 "just right"; base3: 8 of 10 "too easy").
Still unknown: how much came from the reviewer, the author or the notes added between the runs.

Changed since base3, **not yet run**: size limit per lesson; reviewer always, separate author only for big lessons; clearer
`none` vs 0/1 grading; 00-loop no longer repeats the `next` order. Simulator: even misses instead of luck by id, sittings
limited by minutes, "too easy" once they speed up, typos as first failed attempts. Friction count dropped. The next run
is base4; the new simulator means comparing its lessons, not its scores, with base3.
