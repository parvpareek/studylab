# Drills

*For a skill that must be quick, in any subject.*

**Drills** can make their own exercises, as many as needed:
```
{"id": "percent-of", "title": "Percent of a number", "concept": "num.percent-of", "seconds": 6,
 "make": {"let": {"p": {"pick": [10, 20, 25, 50, 75]}, "n": [4, 60], "x": "n * 4"}, "if": "p * x % 100 == 0", "ask": "[[p]]% of [[x]]", "answer": "[[p * x / 100]]"}}
```
`let`: a range `[4, 60]`, a `pick` list, or a sum. Usable: `+ - * / // % **`, comparisons, `abs min max round gcd lcm sqrt comb fact log`, and `sin cos tan` in degrees. For fixed facts use `"items": [["1/8 as a %", "12.5%"], …]`.
Ready-made: `teacher/templates/drills-arithmetic.json` (change `concept` to your ids).
- **How much practice is up to them:** a round ends early when the first eight are right and fast. Struggling ones come back more.
- **The goal is the standard for that skill,** and typing is included: a fact they should just know, 5–6 seconds; one small calculation, 8–10. Too strict and everyone looks slow. Check it: could someone good at this
  do it in half that? Drills work in every course, not only for exams: they show up in Practice, one round a day (`./labctl bank add <file>` with only `"drills"`).
- **Stuck** (the app says so: three weak rounds, over two days or more, hardly quicker): don't teach the same thing again, and don't lower the goal. Look at `hard`, the ones that were slow:
  - they share a step (3/12, 5/12, 7/12 → the table of 12) → that step is its own skill. Is it in the tree? If not, add it under this one (`./labctl tree --apply`, `05-adapt.md` §4), with its own small drill
    and, if they don't understand it, a short lesson. The app offers the lower drill first by itself.
  - nothing in common → too much at once. Split the drill: 6–8 facts first, then the rest.
- **Understand first, then fast.** Why 1/8 is 12.5% before drilling it. **Accuracy before speed.**
- One small skill per drill, and only drills the exam needs. Not everything is a drill: judging an argument isn't.

