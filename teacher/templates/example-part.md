---
id: DICT
track: PY
title: Dictionaries: find a thing by its name
subtitle: One finished part, to copy the shape from
skills: py.dicts
why: A menu has a price for every name, and a dictionary keeps them together.
by: studylab template
created: 2026-12-28T09:00:00Z
---

# Asking with a backup answer
Id: DICT-p4
Subtitle: Use get when a missing key is normal
Skills: py.dicts
Pass: 0.75
Order: 4

You want one number: the price if you sell it, or 0 if you don't. With `in`, that takes four lines:

```python
menu = {"coffee": 4, "tea": 2}
if "smoothie" in menu:
    price = menu["smoothie"]
else:
    price = 0
print(price)
```

```output
0
```

That's a lot of typing for such a small question.

?? If you could do it in one line, what two things would you have to tell Python?

## One line instead of four

```python
menu = {"coffee": 4, "tea": 2}
print(menu.get("tea", 0))
print(menu.get("smoothie", 0))
```

It prints:

```output
2
0
```

Read `menu.get("smoothie", 0)` as "get the smoothie price, or 0 if there isn't one". The second value is your **backup answer**. Python uses it only when the key is missing. Tea is on the menu, so its backup was ignored.

`get` is a **method**: a function that belongs to a value and is called with a dot. What you put in its round brackets, like `"tea"` and `0`, are its **arguments**.

## What if you give no backup?

```python
print(menu.get("smoothie"))
```

It prints:

```output
None
```

`None` is Python's way of saying "nothing here". There is no crash.

## The backup can be text

```python
nicknames = {"Robert": "Bob"}
print(nicknames.get("Robert", "Robert"))
print(nicknames.get("Asha", "Asha"))
```

```output
Bob
Asha
```

Apps do this for settings: your choice if you made one, or else the usual one.

## So why not always use `get`?

Because sometimes a missing key is a mistake that you want to hear about. Say you type `"cofee"` by accident:

- `menu["cofee"]` stops and shows you the typo.
- `menu.get("cofee", 0)` quietly gives you 0, and you sell free coffee all day.

## Which one should you use?

- The key **should** be there: use square brackets.
- The key **might not** be there, and that's fine: use `get`.

`get` only reads. It never adds the missing key to the dictionary.

*You can now find any one item. But how do you print the whole menu when you don't know what's in it?*

## Common mistake

```wrong
menu = {"tea": 2}
print(menu.get["cake", 0])
```

`get` is a method, so it takes round brackets. Square brackets give a `TypeError`.

```right
menu = {"tea": 2}
print(menu.get("cake", 0))
```

## Map

| kind | name | takes | gives |
|---|---|---|---|
| Dictionaries | `menu.get(key, backup)` | a key and a backup answer | the value, or the backup if the key is missing |

## Words

- **method**: a function that belongs to a value, called with a dot, like `menu.get()`
  - later: where methods come from: classes, and writing your own
  - later in: py.classes
- **argument**: a value you put in the round brackets when you call a function or method
  - later: default values, naming arguments in a call
  - later in: py.functions

## Quiz

### What does this print?

```python
stock = {"cups": 7}
print(stock.get("forks", 0))
```

Answer: 0
Why: `"forks"` is missing, so you get the backup answer, `0`.
Id: DICT-p4-q1

### What does this print?

```python
stock = {"cups": 7}
print(stock.get("cups", 0))
```

Answer: 7
Why: The key exists, so you get its real value. The backup is ignored.
Id: DICT-p4-q2

### After this runs, what is in `stock`?

```python
stock = {"cups": 7}
n = stock.get("forks", 0)
```

- [ ] `{"cups": 7, "forks": 0}`
- [x] `{"cups": 7}`
- [ ] `{"forks": 0}`

Why: `get` only reads. To add a key you still need `stock["forks"] = 0`.
Id: DICT-p4-q3

### Every order must have a `"table"`. If one doesn't, something is broken and you want to know. How do you read it?

- [ ] `order.get("table", 0)`
- [ ] `order.get("table")`
- [x] `order["table"]`

Why: Square brackets stop with a `KeyError`, so you find the problem straight away. `get` would hide it.
Id: DICT-p4-q4

## Exercises

### Bikes at the station

Print how many bikes are at `station`. A station that isn't in `bikes` has `0`. Do it in one line.

```start
bikes = {"park": 8, "harbour": 3}
station = "library"

# your line here
```

```solution
bikes = {"park": 8, "harbour": 3}
station = "library"

print(bikes.get(station, 0))
```

```output
0
```

Set: station = 'park'

```output
8
```

Set: station = 'harbour'

```output
3
```

Must use: .get(
Hint: Which way of reading lets you give a backup answer?
Hint: Start with `print(bikes.get(`.
Id: DICT-p4-c1

### Votes so far

Print the number of votes for `choice`. A choice with no votes yet isn't in `votes`, so print `0` for it.

```start
votes = {"blue": 5, "green": 9}
choice = "green"

# your line here
```

```solution
votes = {"blue": 5, "green": 9}
choice = "green"

print(votes.get(choice, 0))
```

```output
9
```

Set: choice = 'red'

```output
0
```

Set: choice = 'green'
Set: votes = {'green': 14}

```output
14
```

Must use: .get(
Hint: The key goes first, then the backup.
Hint: Start with `print(votes.get(`.
Id: DICT-p4-c2

### Pages read

Print how many pages were read on `day`. A day with no reading isn't in `pages`, so print `0` for it.

```start
pages = {"Mon": 12, "Wed": 30}
day = "Tue"

# your line here
```

```solution
pages = {"Mon": 12, "Wed": 30}
day = "Tue"

print(pages.get(day, 0))
```

```output
0
```

Set: day = 'Wed'

```output
30
```

Set: day = 'Tue'
Set: pages = {'Tue': 21}

```output
21
```

Repeat: yes
Must use: .get(
Hint: What should a day with no reading count as?
Hint: Start with `print(pages.get(`.
Id: DICT-p4-c3

### Favourite colour

Print the favourite colour of `person`. If we don't know it, print `unknown`.

```start
colours = {"Lina": "red", "Tom": "grey"}
person = "Yara"

# your line here
```

```solution
colours = {"Lina": "red", "Tom": "grey"}
person = "Yara"

print(colours.get(person, "unknown"))
```

```output
unknown
```

Set: person = 'Tom'

```output
grey
```

Set: person = 'Yara'
Set: colours = {'Yara': 'teal'}

```output
teal
```

Hint: This time the backup is text.
Hint: Start with `print(colours.get(person,`.
Id: DICT-p4-c4

### Loyalty points

Print the points of `first` and of `second` on one line, with a space between them. Anyone who isn't in `points` yet has `0`.

```start
points = {"Sam": 12, "Ida": 5}
first = "Sam"
second = "Zoe"

# your line here
```

```solution
points = {"Sam": 12, "Ida": 5}
first = "Sam"
second = "Zoe"

print(points.get(first, 0), points.get(second, 0))
```

```output
12 0
```

Set: first = 'Max'
Set: second = 'Ida'

```output
0 5
```

Set: first = 'Ida'
Set: second = 'Sam'

```output
5 12
```

Repeat: yes
Hint: `print` can take two things with a comma between them.
Hint: Start with `print(points.get(first, 0),`.
Id: DICT-p4-c5

### A day without push-ups

This should print `0` for a day with no push-ups, but it crashes. Fix it in the same line.

```start
pushups = {"Mon": 20, "Tue": 25}
day = "Sun"

print(f"Push-ups: {pushups[day]}")
```

```solution
pushups = {"Mon": 20, "Tue": 25}
day = "Sun"

print(f"Push-ups: {pushups.get(day, 0)}")
```

```output
Push-ups: 0
```

Set: day = 'Tue'

```output
Push-ups: 25
```

Set: day = 'Sun'
Set: pushups = {'Sun': 15}

```output
Push-ups: 15
```

Kind: fix
Hint: Square brackets insist that the key exists. What doesn't?
Hint: Inside the curly brackets, start with `pushups.get(`.
Id: DICT-p4-c6

### The snack bill

Print the total price of everything in `order`. Anything that isn't in `prices` is free.

```start
prices = {"nachos": 6, "cola": 3}
order = ["cola", "napkin", "nachos"]
total = 0

# your loop here

print(total)
```

```solution
prices = {"nachos": 6, "cola": 3}
order = ["cola", "napkin", "nachos"]
total = 0

for item in order:
    total = total + prices.get(item, 0)

print(total)
```

```output
9
```

Set: order = ['cola', 'cola', 'straw']

```output
6
```

Set: prices = {'nachos': 7, 'napkin': 1}

```output
8
```

Skills: py.dicts, py.for
Hint: Go through the order, and add each price or nothing.
Hint: Start with `for item in order:`.
Id: DICT-p4-c7

### A tiny translator

Print each word of `sentence` on its own line, in Spanish if it's in `spanish`, and unchanged if it isn't.

```start
spanish = {"dog": "perro", "and": "y", "sun": "sol"}
sentence = ["dog", "and", "robot"]

# your code here
```

```solution
spanish = {"dog": "perro", "and": "y", "sun": "sol"}
sentence = ["dog", "and", "robot"]

for word in sentence:
    print(spanish.get(word, word))
```

```output
perro
y
robot
```

Set: sentence = ['sun', 'hat']

```output
sol
hat
```

Set: spanish = {'robot': 'robot', 'dog': 'can'}

```output
can
and
robot
```

Skills: py.dicts, py.for
Hint: For a word you don't know, the backup is the word itself.
Hint: Start with `for word in sentence:`.
Id: DICT-p4-c8
