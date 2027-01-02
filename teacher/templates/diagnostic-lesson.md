---
id: PY0-placement
track: PY0
track name: Start here
track color: #38bdf8
track blurb: Placement and orientation
title: Placement check
subtitle: Not graded: it decides where we start.
role: diagnostic
why: Placement check before planning
by: template
created: 2026-01-05T18:30:00Z
---

This check tells your tutor what you already know, so lessons skip what you know and slow down where it matters.

Answer honestly. **Pick "I don't know yet" whenever that's true**: it is more useful than a guess. Nothing here goes into your review queue.

## Quiz

### What does this print?

```python
a = [1, 2]
b = a
b.append(3)
print(a)
```

Answer: [1, 2, 3] | [1,2,3]
Why: `b = a` makes `b` a second name for the same list, so appending through `b` changes the list `a` names too. Prints `[1, 2, 3]`.
Skills: py.basics.references
Id: PY0-q1

### What does the last line print?

```python
def add(x, items=[]):
    items.append(x)
    return items

add(1)
print(add(2))
```

- [ ] [2]
- [x] [1, 2]
- [ ] An error: items is not defined
- [ ] I don't know yet

Why: The default list is created once, when `def` runs, and shared by every call that doesn't pass `items`. The first call appended 1, the second appends 2: `[1, 2]`.
Skills: py.functions.defaults
Id: PY0-q2

### What does `make()` return?

```python
def make():
    fs = []
    for i in range(3):
        fs.append(lambda: i)
    return [f() for f in fs]
```

- [ ] [0, 1, 2]
- [x] [2, 2, 2]
- [ ] [3, 3, 3]
- [ ] I don't know yet

Why: Each lambda looks up `i` when it is *called*, not when it is created. By then the loop has finished with `i == 2`, so all three return 2: `[2, 2, 2]`.
Skills: py.functions.closures
Id: PY0-q3

### What does this print?

```python
print([n * n for n in range(5) if n % 2])
```

Answer: [1, 9] | [1,9]
Why: `range(5)` is 0..4; `n % 2` is truthy for the odd numbers 1 and 3; their squares are 1 and 9.
Skills: py.iteration.comprehensions
Id: PY0-q4

### What does the last line print?

```python
def gen():
    yield 1
    yield 2

g = gen()
print(next(g), list(g))
```

- [ ] 1 [1, 2]
- [x] 1 [2]
- [ ] 1 []
- [ ] I don't know yet

Why: A generator remembers where it stopped. `next(g)` consumes the first value (1); `list(g)` collects what's left: `[2]`.
Skills: py.iteration.generators
Id: PY0-q5

### You want `len(obj)` to work on your own class. What do you define?

- [ ] A method named `length`
- [x] A method named `__len__`
- [ ] A property named `size`
- [ ] I don't know yet

Why: `len()` calls the object's `__len__` method. This is Python's data model: built-in functions and operators call special ("dunder") methods.
Skills: py.data-model
Id: PY0-q6

### What is a virtual environment (`python -m venv .venv`) for?

- [ ] It makes Python run faster
- [x] It gives a project its own installed packages, separate from other projects
- [ ] It is required to run any Python script
- [ ] I don't know yet

Why: A venv is an isolated set of installed packages (and a link to an interpreter), so each project can pin its own dependency versions.
Skills: py.tooling
Id: PY0-q7
