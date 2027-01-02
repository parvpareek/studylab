---
id: MAP
track: PY
title: What goes in, what comes out
subtitle: How the pieces you know fit together
role: review
skills: py.numbers-types
why: You know all these pieces. Seeing how they connect makes the next ones easier.
goals: Say what comes out of each piece | Find the step where a line goes wrong
intro title: One picture of everything so far
by: studylab template
created: 2026-01-10T09:00:00Z
---

You already know every piece in this lesson. Today you'll see how they fit together, and why some of them won't.

# What goes in, what comes out
Id: MAP-p1
Subtitle: Text, number, or True/False?
Skills: py.numbers-types
Pass: 0.6

A shop adds 5 for a bag. The person types the price, `20`, and the screen shows this:

```python
price = "20"
print(price + "5")
```

```output
205
```

Nobody pays 205 for a 20 shirt.

?? Python did exactly what it was told. So what went wrong?

## Look at what went in

`+` is like a small machine. You put two things in, and one thing comes out. **What** comes out depends on what you put in:

- two numbers go in → a **number** comes out: `20 + 5` gives `25`
- two texts go in → a **text** comes out: `"20" + "5"` gives `"205"`

The price came from typing, and typing always gives text. So `+` got two texts, and it joined them.

Everything you've learned works like this. Something goes in, and something comes out.

## What comes out goes into the next one

You want to know if someone is 18 or older. They type `20`. Here is the whole line:

```python
print(int("20") >= 18)
```

?? Follow the 20 from the inside out. What do you have after `int`? And after `>=`?

| Step | Goes in | Comes out |
|---|---|---|
| typing | the keys 2 and 0 | `"20"`, a text |
| `int()` | `"20"` | `20`, a number |
| `>= 18` | `20` and `18` | `True` |
| `print()` | `True` | `True` on the screen |

```output
True
```

It's a chain. Each piece takes what the last one gave.

## When the chain breaks

Take `int` out, and `>=` gets a text and a number:

```python
print("20" >= 18)
```

```error
TypeError: '>=' not supported between instances of 'str' and 'int'
```

`str` is text and `int` is a whole number. The message tells you **what went in**: one of each. `>=` can't put a text and a number in order.

So when something looks wrong, don't stare at the whole line. Ask one question at each step: **what do I have now, a text, a number, or True/False?**

*Soon you'll meet `if`. It takes a True or False, and you already have something that gives you one.*

## Common mistake

```wrong
age = input()
print(age >= 18)
```

`input()` gives text, and `>=` can't compare a text with a number.

```right
age = int(input())
print(age >= 18)
```

## Map

| kind | name | takes | gives |
|---|---|---|---|
| Asking and changing | `input()` | what the person types | text, always |
| Asking and changing | `int()` | text like `"20"`, or a number | a whole number |
| Asking and changing | `str()` | anything | text |
| Asking and changing | `len()` | text | a whole number: how many characters |
| Sums | `+` with numbers | two numbers | a number |
| Sums | `+` with text | two texts | one text, joined |
| Sums | `/` | two numbers | a number with a point, like `4.0` |
| Comparisons | `>` `<` `>=` `<=` | two numbers, or two texts | `True` or `False` |
| Comparisons | `==` `!=` | any two values | `True` or `False` |
| Joining tests | `and` `or` | two True/False answers | `True` or `False` |
| Joining tests | `not` | one True/False answer | the opposite |

## Quiz

### What does this print?

```python
print("3" + "8")
```

Answer: 38
Why: Both have quotes, so two texts go in and one joined text comes out.
Id: MAP-p1-q1

### The person types `7`. What comes out of `input()`?

- [ ] the number `7`
- [x] the text `"7"`
- [ ] `True`

Why: Typing always gives text, even when it looks like a number.
Id: MAP-p1-q2

### What does this print?

```python
print(len("50") >= 18)
```

Answer: False
Why: `len` takes the text `"50"` and gives `2`, because it has two characters. Then `2 >= 18` gives `False`.
Id: MAP-p1-q3

### `age >= 18 and has_ticket`: what goes **into** `and`?

- [ ] two numbers
- [x] two True/False answers
- [ ] a number and a text

Why: `>=` runs first and gives True or False. That goes into `and`, together with `has_ticket`.
Id: MAP-p1-q4

### Which line stops with an error?

- [ ] `print("6" + "1")`
- [ ] `print(int("6") + 1)`
- [x] `print("6" + 1)`
- [ ] `print(6 + 1)`

Why: `+` gets a text and a number. It can join two texts or add two numbers, but not one of each.
Id: MAP-p1-q5

## Exercises

### The bag

Read a price and print it with 5 added for the bag.

```start
price = input()
print(price + 5)
```

```solution
price = int(input())
print(price + 5)
```

```input
20
```

```output
25
```

```input
40
```

```output
45
```

Kind: fix
Hint: What comes out of `input()`: a text or a number?
Hint: Put `int( … )` around `input()`.
Id: MAP-p1-c1

### Two of them

Read how much one ticket costs and print the cost of two.

```start
cost = input()
print(cost * 2)
```

```solution
cost = int(input())
print(cost * 2)
```

```input
7
```

```output
14
```

```input
30
```

```output
60
```

Kind: fix
Hint: Run it with 7. Why does it show `77`?
Hint: `*` got a text. Turn it into a number first.
Id: MAP-p1-c2

### Boys and girls

Read two numbers, one per line, and print how many children there are.

```start
boys = input()
girls = input()
print(boys + girls)
```

```solution
boys = int(input())
girls = int(input())
print(boys + girls)
```

```input
4
5
```

```output
9
```

```input
10
12
```

```output
22
```

Kind: fix
Repeat: yes
Hint: What does `+` do when two texts go in?
Hint: Both lines need `int`.
Id: MAP-p1-c3

### How long is it?

Read a word and print how many letters it has.

```start
# your program here
```

```solution
word = input()
print(len(word))
```

```input
lemon
```

```output
5
```

```input
tea
```

```output
3
```

Hint: Which piece takes a text and gives a number?
Hint: `len()` takes the text just as it is. No `int` here.
Id: MAP-p1-c4

### Old enough?

Read an age. Print `True` if it's 18 or more, or else `False`.

```start
age = input()
print(age >= 18)
```

```solution
age = int(input())
print(age >= 18)
```

```input
20
```

```output
True
```

```input
12
```

```output
False
```

Kind: fix
Hint: Read the last line of the error. What went into `>=`?
Hint: Change the text into a number where you read it.
Id: MAP-p1-c5

### Is it Rome?

Read a city. Print `True` if it is `Rome`, or else `False`.

```start
# your program here
```

```solution
city = input()
print(city == "Rome")
```

```input
Rome
```

```output
True
```

```input
Paris
```

```output
False
```

Hint: What kind of thing is a city: text or number? Does it need changing?
Hint: `==` takes two values and gives True or False.
Id: MAP-p1-c6

### Say how many

Read a word and print how many letters it has, like `Letters: 5`.

```start
word = input()
print("Letters: " + len(word))
```

```solution
word = input()
print("Letters: " + str(len(word)))
```

```input
lemon
```

```output
Letters: 5
```

```input
tea
```

```output
Letters: 3
```

Kind: fix
Hint: What comes out of `len()`? Can `+` join that to a text?
Hint: Use `str( … )`, or an f-string.
Id: MAP-p1-c7

### At the door

Read an age, then on the next line `yes` or `no` for a ticket. Print `True` only if they are 18 or more **and** typed `yes`. Or else print `False`.

```start
# your program here
```

```solution
age = int(input())
ticket = input()
print(age >= 18 and ticket == "yes")
```

```input
20
yes
```

```output
True
```

```input
20
no
```

```output
False
```

```input
12
yes
```

```output
False
```

Hint: Which of the two answers has to become a number?
Hint: Make two tests, each giving True or False. Which piece takes those two?
Id: MAP-p1-c8

# Follow the chain (all together)
Pass: 0.8

Follow each value from step to step. What do you have now: a text, a number, or True/False?

## Quiz

### What does this print?

```python
print(int("6") + 2)
```

Answer: 8
Why: `int` gives the number 6, and `6 + 2` is 8.
Skills: py.numbers-types
Id: MAP-s-q1

### What does this print?

```python
print(str(6) + "2")
```

Answer: 62
Why: `str` gives the text `"6"`, and `+` joins two texts.
Skills: py.numbers-types
Id: MAP-s-q2

### What comes out of `9 / 3`?

- [ ] `3`
- [x] `3.0`
- [ ] `"3"`

Why: `/` always gives a number with a point.
Skills: py.numbers-types
Id: MAP-s-q3

### What comes out of `"5" == 5`?

- [ ] `True`
- [x] `False`
- [ ] an error

Why: `==` takes any two values. A text and a number are never equal, and that is not an error.
Skills: py.numbers-types
Id: MAP-s-q4

### What does this print?

```python
print(not 4 > 1)
```

Answer: False
Why: `4 > 1` gives True, and `not` turns it round.
Skills: py.numbers-types
Id: MAP-s-q5

## Exercises

### Long enough?

Read a password. Print `True` if it has 8 letters or more, or else `False`.

```start
# your program here
```

```solution
word = input()
print(len(word) >= 8)
```

```input
sunflower
```

```output
True
```

```input
tea
```

```output
False
```

Skills: py.numbers-types
Hint: Text goes in, a number comes out: which piece does that?
Hint: Now compare that number with 8.
Id: MAP-s-c1

### Free delivery

Read two prices, one per line. Print `True` if together they are 50 or more, or else `False`.

```start
# your program here
```

```solution
a = int(input())
b = int(input())
print(a + b >= 50)
```

```input
30
25
```

```output
True
```

```input
10
15
```

```output
False
```

Skills: py.numbers-types
Hint: What must both prices become before `+`?
Hint: `+` runs before `>=`, so the total goes into the test.
Id: MAP-s-c2
