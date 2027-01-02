---
id: PY-DICTS
track: PY
track name: Core Python
track color: #38bdf8
track blurb: Values, decisions, loops, functions, data
title: Dictionaries: finding things by name
subtitle: Run a small café, one little idea at a time
role: lesson
skills: py.dicts
why: You can keep things in a list. Now learn to find them by name.
goals: Look things up by name instead of by position | Add, change and check things without crashing | Count and group a pile of data | Read the kind of data that real apps send around
intro title: How does your phone find Mum?
order: 10
by: studylab template
created: 2026-12-25T08:00:07Z
---

You tap a name, and your phone calls the right number. It doesn't read out every number you've saved and ask, "Is it this one?" You give it a name, and it gives you the number.

Python can do that too, with something called a **dictionary**. It's one of the most useful things in the language. Contacts, menus, shopping carts, game scores and the data behind most websites are stored this way.

## How this lesson works

There are ten short parts. Each one teaches a single idea, then asks a few questions about that idea only. The first eight give you the pieces. The last two put them together, and then you finish with a program of your own.

Stop after any part. Your place is saved.

You'll need lists, `for` loops, `if` and f-strings. Functions come in near the end.

# Finding a price without searching
Id: DICT-p1
Subtitle: What a dictionary is, and how to read from it
Skills: py.dicts
Pass: 0.75

You run a small café. A customer asks, "How much is the tea?" You have the prices in a list:

```python
prices = [3, 4, 2]
```

Which one is the tea? The list can't tell you. It only knows positions: 0, 1, 2. You would have to remember that tea sits at position 2.

?? What would you rather type to get the price of tea?

## A dictionary finds things by name

```python
menu = {"coffee": 3, "cake": 4, "tea": 2}
print(menu["tea"])
```

It prints:

```output
2
```

No counting and no remembering positions. You gave Python a name, and it gave you the price.

## The two halves

Look at one piece of that dictionary: `"tea": 2`.

- `"tea"` is the **key**. It's what you look up.
- `2` is the **value**. It's what you get back.

A paper dictionary works the same way: you look up a word and read its meaning.

## Names can lead to text too

```python
capitals = {"Kenya": "Nairobi", "Peru": "Lima"}
print(capitals["Peru"])
```

```output
Lima
```

The key can be held in a variable:

```python
friend = "Ravi"
phones = {"Ana": "555-21", "Ravi": "555-88"}
print(f"Calling {phones[friend]}")
```

```output
Calling 555-88
```

Your phone's contact list and a game's high-score table work like this.

## How to write one

Curly brackets go around the whole thing. A colon joins each key to its value. Commas separate the pairs.

To read a value, use square brackets with the key inside: `menu["tea"]`. The quotes matter. `"tea"` is text, while `tea` without quotes would be a variable.

**Remember:** a list answers "what is in position 2?" A dictionary answers "what belongs to this name?"

*Your menu works. But tomorrow you start selling juice. Do you have to write the whole menu again?*

## Common mistake

```wrong
menu = {"tea": 2}
print(menu[tea])
```

The key is text, so it needs its quotes. Without them, Python looks for a variable called `tea`.

```right
menu = {"tea": 2}
print(menu["tea"])
```

## Words

- **key**: the name you look something up by in a dictionary
- **value**: what a dictionary gives you back for a key

## Quiz

### What does this print?

```python
menu = {"coffee": 3, "cake": 4, "tea": 2}
print(menu["cake"])
```

Answer: 4
Why: The key `"cake"` is joined to the value `4`, so that's what you get back.
Id: DICT-p1-q1

### In `{"juice": 5}`, which part is the key?

- [ ] `5`
- [x] `"juice"`
- [ ] `{"juice": 5}`

Why: The key comes before the colon. It's what you look up. `5` is the value, which is what you get back.
Id: DICT-p1-q2

### Which line reads the price of coffee?

- [ ] `menu("coffee")`
- [ ] `menu[coffee]`
- [x] `menu["coffee"]`

Why: Square brackets, with the key in quotes. Without quotes, Python looks for a variable called `coffee`. Round brackets would try to call `menu` like a function.
Id: DICT-p1-q3

### You want to find a phone number from a person's name. What fits best?

- [x] A dictionary: the name is the key, the number is the value
- [ ] A list of phone numbers
- [ ] A dictionary: the number is the key, the name is the value

Why: You start from the name, so the name is the key. With the pairs the other way round, you could only look up a name from a number.
Id: DICT-p1-q4

## Exercises

### The price of a bagel

Fill the gap so the program prints the price of a bagel. Get it from `bakery`.

```start
bakery = {"bread": 6, "bagel": 3, "pie": 9}

print(bakery[___])
```

```solution
bakery = {"bread": 6, "bagel": 3, "pie": 9}

print(bakery["bagel"])
```

```output
3
```

Set: bakery = {'bread': 7, 'bagel': 5, 'pie': 8}

```output
5
```

Kind: fill
Hint: Which name are you looking up?
Hint: The gap is the key, in quotes: `"ba..."`.
Id: DICT-p1-c1

### The bus to the beach

`buses` says which bus number goes where. Print the number of the bus to the beach.

```start
buses = {"museum": 14, "beach": 30, "airport": 7}

# your line here
```

```solution
buses = {"museum": 14, "beach": 30, "airport": 7}

print(buses["beach"])
```

```output
30
```

Set: buses = {'museum': 2, 'beach': 51, 'airport': 9}

```output
51
```

Hint: Look the place up, the same way you looked up a price.
Hint: Start with `print(buses[`.
Id: DICT-p1-c2

### Priya's high score

Print Priya's score from `scores`.

```start
scores = {"Jon": 410, "Priya": 985, "Mo": 770}

# your line here
```

```solution
scores = {"Jon": 410, "Priya": 985, "Mo": 770}

print(scores["Priya"])
```

```output
985
```

Set: scores = {'Jon': 500, 'Priya': 1200, 'Mo': 30}

```output
1200
```

Repeat: yes
Hint: The name is the key.
Hint: Start with `print(scores[`.
Id: DICT-p1-c3

### Count the legs

`animal` holds the name of one animal. Print how many legs that animal has, using `legs` and `animal`.

```start
legs = {"hen": 2, "spider": 8, "goat": 4}
animal = "spider"

# your line here
```

```solution
legs = {"hen": 2, "spider": 8, "goat": 4}
animal = "spider"

print(legs[animal])
```

```output
8
```

Set: animal = 'hen'

```output
2
```

Set: animal = 'crab'
Set: legs = {'crab': 10, 'hen': 2}

```output
10
```

Hint: The key is already stored in a variable. Does a variable need quotes?
Hint: Start with `print(legs[`.
Id: DICT-p1-c4

### Call Nina

This should print Nina's phone number, but it stops with an error. Fix it.

```start
phones = {"Omar": "555-10", "Nina": "555-64"}

print(phones[Nina])
```

```solution
phones = {"Omar": "555-10", "Nina": "555-64"}

print(phones["Nina"])
```

```output
555-64
```

Set: phones = {'Omar': '555-33', 'Nina': '555-02'}

```output
555-02
```

Kind: fix
Hint: Is `Nina` meant to be a variable, or a piece of text?
Hint: Put quotes around the key.
Id: DICT-p1-c5

### Lunch for one

You buy a wrap and a water. Print what they cost together, taking both prices from `kiosk`.

```start
kiosk = {"wrap": 6, "water": 1, "crisps": 2}

# your line here
```

```solution
kiosk = {"wrap": 6, "water": 1, "crisps": 2}

print(kiosk["wrap"] + kiosk["water"])
```

```output
7
```

Set: kiosk = {'wrap': 8, 'water': 3, 'crisps': 2}

```output
11
```

Hint: Each lookup gives you a number. What can you do with two numbers?
Hint: Start with `print(kiosk["wrap"] +`.
Id: DICT-p1-c6

### The shopping bag

`basket` lists the fruit in your bag, and `prices` says what each one costs. Print the total cost.

```start
prices = {"pear": 2, "fig": 5, "kiwi": 1}
basket = ["pear", "fig", "pear"]
total = 0

# your loop here

print(total)
```

```solution
prices = {"pear": 2, "fig": 5, "kiwi": 1}
basket = ["pear", "fig", "pear"]
total = 0

for fruit in basket:
    total = total + prices[fruit]

print(total)
```

```output
9
```

Set: basket = ['kiwi', 'kiwi', 'fig']

```output
7
```

Set: prices = {'pear': 3, 'fig': 4, 'kiwi': 2}

```output
10
```

Skills: py.dicts, py.for
Hint: Go through the bag one fruit at a time. What is the price of this one?
Hint: Start with `for fruit in basket:`.
Id: DICT-p1-c7

### Your first dictionary

Make a dictionary called `ages` with two pairs: Mia is `30` and Leo is `25`. Then print the age of the person named in `who`, by looking it up.

```start
who = "Leo"

# your code here
```

```solution
who = "Leo"

ages = {"Mia": 30, "Leo": 25}
print(ages[who])
```

```output
25
```

Set: who = 'Mia'

```output
30
```

Must use: { | [who]
Hint: Curly brackets hold the pairs, and a colon joins each name to its age.
Hint: Start with `ages = {"Mia": 30,`.
Id: DICT-p1-c8

# Changing the menu
Id: DICT-p2
Subtitle: Add a new pair, or update an old one
Skills: py.dicts
Pass: 0.75

Juice arrives tomorrow, and coffee is going up to 4. Two different jobs: one adds something new, one changes something old.

Python uses the same line for both.

?? How could it know which one you mean?

## Adding something new

```python
menu = {"coffee": 3, "tea": 2}
menu["juice"] = 5
print(menu)
```

It prints:

```output
{'coffee': 3, 'tea': 2, 'juice': 5}
```

Read `menu["juice"] = 5` as "under the name juice, store 5". There was no juice before, so Python made a new pair.

## Changing something old

```python
menu["coffee"] = 4
print(menu)
```

It prints:

```output
{'coffee': 4, 'tea': 2, 'juice': 5}
```

This time `"coffee"` was already there. Python kept the key and replaced its value. The old price is gone.

Giving something a value with `=` is called **assigning**. You assign to a key just as you assign to a variable.

## Why there is never a second coffee

That answers the question. Python looks for the key first:

1. If the key **isn't** there, it adds a new pair.
2. If the key **is** there, it replaces the value.

So a key can appear only once. That's a good thing: if the menu had two coffees, which price would `menu["coffee"]` give you?

Values are different. Tea and water can both cost 2, because you never look things up by price.

## Starting from nothing

```python
seats = {}
seats["Ines"] = "12A"
print(seats)
```

```output
{'Ines': '12A'}
```

`{}` is an empty dictionary. You can fill it one pair at a time.

A new value can be worked out from the old one:

```python
battery = {"phone": 40}
battery["phone"] = battery["phone"] + 25
print(battery)
```

```output
{'phone': 65}
```

Apps do this when you save a new contact or change your password.

**Remember:** `menu[key] = value` means "make this true", whether the key is new or not.

*Now a customer asks for a smoothie. You don't sell smoothies. What does Python do when you look up a key that isn't there?*

## Common mistake

```wrong
menu = {"tea": 2}
menu.append("juice", 5)
```

`append` is for lists. In a dictionary, you assign to a key.

```right
menu = {"tea": 2}
menu["juice"] = 5
```

## Words

- **assign**: to give a name or a key its value with `=`

## Quiz

### What does this print?

```python
menu = {"tea": 2}
menu["tea"] = 3
print(menu["tea"])
```

Answer: 3
Why: `"tea"` was already a key, so its value was replaced. The old `2` is gone.
Id: DICT-p2-q1

### What does this print?

```python
menu = {"tea": 2}
menu["tea"] = 3
menu["cake"] = 4
print(len(menu))
```

Answer: 2
Why: `len` counts the pairs. The first line after the menu only changed tea; the next one added cake. That makes 2 pairs.
Id: DICT-p2-q2

### Which line adds water, at a price of 1, to `menu`?

- [x] `menu["water"] = 1`
- [ ] `menu.append("water", 1)`
- [ ] `menu["water": 1]`

Why: `append` belongs to lists, which add to the end. A dictionary stores a value under a key.
Id: DICT-p2-q3

### Which of these can a dictionary **not** have?

- [ ] Two keys with the same value
- [ ] A value that changes later
- [x] The same key twice, with different values

Why: Each key appears once, so a lookup always has one answer. Two keys may share a value: tea and water can both cost 2.
Id: DICT-p2-q4

## Exercises

### A new book on the shelf

The library now has `6` copies of `"comics"`. Add that pair to `shelf`, then print `shelf`.

```start
shelf = {"atlas": 2, "poems": 4}

# your line here

print(shelf)
```

```solution
shelf = {"atlas": 2, "poems": 4}

shelf["comics"] = 6

print(shelf)
```

```output
{'atlas': 2, 'poems': 4, 'comics': 6}
```

Set: shelf = {'maps': 1}

```output
{'maps': 1, 'comics': 6}
```

Hint: Which name goes in the square brackets, and what goes after `=`?
Hint: Start with `shelf["comics"]`.
Id: DICT-p2-c1

### A new pet

Miso has joined the house, and Miso is a `"cat"`. Add Miso to `pets`, then print `pets`.

```start
pets = {"Biscuit": "dog"}

# your line here

print(pets)
```

```solution
pets = {"Biscuit": "dog"}

pets["Miso"] = "cat"

print(pets)
```

```output
{'Biscuit': 'dog', 'Miso': 'cat'}
```

Set: pets = {'Nemo': 'fish', 'Kiwi': 'bird'}

```output
{'Nemo': 'fish', 'Kiwi': 'bird', 'Miso': 'cat'}
```

Hint: The pet's name is the key.
Hint: Start with `pets["Miso"] =`.
Id: DICT-p2-c2

### A new bike price

Renting a tandem now costs `11`. Change its price in `rent`, then print `rent`.

```start
rent = {"city bike": 5, "tandem": 9}

# your line here

print(rent)
```

```solution
rent = {"city bike": 5, "tandem": 9}

rent["tandem"] = 11

print(rent)
```

```output
{'city bike': 5, 'tandem': 11}
```

Set: rent = {'city bike': 6, 'tandem': 8, 'scooter': 4}

```output
{'city bike': 6, 'tandem': 11, 'scooter': 4}
```

Repeat: yes
Hint: Changing uses the same line as adding.
Hint: Start with `rent["tandem"] =`.
Id: DICT-p2-c3

### Update the stock

The café has some cups and plates in `stock`. Cups go **down to 7**, and there are now **12 spoons**. Make both changes, then print `stock`.

```start
stock = {"cups": 10, "plates": 4}
# your two lines here

print(stock)
```

```solution
stock = {"cups": 10, "plates": 4}
stock["cups"] = 7
stock["spoons"] = 12

print(stock)
```

```output
{'cups': 7, 'plates': 4, 'spoons': 12}
```

Set: stock = {'cups': 9, 'plates': 2, 'bowls': 3}

```output
{'cups': 7, 'plates': 2, 'bowls': 3, 'spoons': 12}
```

Hint: Both lines have the same shape: `stock[key] = value`.
Hint: Start with `stock["cups"] =`.
Id: DICT-p2-c4

### Join the team

Kai should join with shirt number `3`. This code stops with an error. Fix it.

```start
team = {"Ada": 9, "Sol": 1}

team.append("Kai", 3)

print(team)
```

```solution
team = {"Ada": 9, "Sol": 1}

team["Kai"] = 3

print(team)
```

```output
{'Ada': 9, 'Sol': 1, 'Kai': 3}
```

Set: team = {'Ada': 4}

```output
{'Ada': 4, 'Kai': 3}
```

Kind: fix
Hint: `append` belongs to lists. How does a dictionary store a new pair?
Hint: Start with `team["Kai"]`.
Id: DICT-p2-c5

### Coins for Ana

Ana wins `prize` more coins. Add the prize to what she already has in `coins`, then print `coins`.

```start
coins = {"Ana": 50, "Bo": 20}
prize = 15

# your line here

print(coins)
```

```solution
coins = {"Ana": 50, "Bo": 20}
prize = 15

coins["Ana"] = coins["Ana"] + prize

print(coins)
```

```output
{'Ana': 65, 'Bo': 20}
```

Set: prize = 40

```output
{'Ana': 90, 'Bo': 20}
```

Set: coins = {'Ana': 5, 'Bo': 90}

```output
{'Ana': 20, 'Bo': 90}
```

Hint: The new value is the old value plus the prize.
Hint: Start with `coins["Ana"] = coins["Ana"]`.
Id: DICT-p2-c6

### A new record

`best` holds Mei's best number of jumps. If `today` is bigger, store it as her new best. Print `best` either way.

```start
best = {"Mei": 40}
today = 55

# your code here

print(best)
```

```solution
best = {"Mei": 40}
today = 55

if today > best["Mei"]:
    best["Mei"] = today

print(best)
```

```output
{'Mei': 55}
```

Set: today = 31

```output
{'Mei': 40}
```

Set: today = 62

```output
{'Mei': 62}
```

Skills: py.dicts, py.if
Hint: Compare `today` with the number already stored under Mei.
Hint: Start with `if today > best["Mei"]:`.
Id: DICT-p2-c7

### A fresh scoreboard

A game is starting. Make a dictionary called `board` where every name in `players` has `0` points, then print `board`.

```start
players = ["Uma", "Raj", "Finn"]

# your code here
```

```solution
players = ["Uma", "Raj", "Finn"]

board = {}
for name in players:
    board[name] = 0
print(board)
```

```output
{'Uma': 0, 'Raj': 0, 'Finn': 0}
```

Set: players = ['Zed', 'Amy']

```output
{'Zed': 0, 'Amy': 0}
```

Skills: py.dicts, py.for
Hint: Start with an empty dictionary and fill it one player at a time.
Hint: Start with `board = {}`, then `for name in players:`.
Id: DICT-p2-c8

# When the key isn't there
Id: DICT-p3
Subtitle: Read a KeyError, and check before you look
Skills: py.dicts
Pass: 0.75

A customer asks for a smoothie, so you look it up:

```python
menu = {"coffee": 4, "tea": 2}
print(menu["smoothie"])
```

A person would say, "Sorry, we don't have that."

?? What does Python say?

```error
KeyError: 'smoothie'
```

The program stops right there. That looks harsh, but the message is useful once you can read it.

## Reading the message

It has two pieces:

- `KeyError` tells you **what kind** of problem it is: a key that doesn't exist.
- `'smoothie'` tells you **which key** Python couldn't find.

A **KeyError** is the error Python gives when you ask for a key that isn't there. The next time you see one, look at the name after it. Often it's a small slip, such as `"Tea"` instead of `"tea"`. Python treats those as two different keys.

## Ask first with `in`

You can avoid the crash by checking whether the key exists:

```python
if "smoothie" in menu:
    print(menu["smoothie"])
else:
    print("Sorry, we don't have that")
```

It prints:

```output
Sorry, we don't have that
```

`"smoothie" in menu` is a yes-or-no question. The answer is `True` or `False`, so it fits neatly into an `if`.

## Watch out: `in` looks at keys only

`"tea" in menu` is `True`. But `2 in menu` is `False`, even though tea costs 2. The `2` is a value, and `in` doesn't look at values.

## Two more checks

```python
guests = {"Noor": 2, "Sam": 1}
print("Noor" in guests)
print("Lee" in guests)
```

```output
True
False
```

```python
seats = {"A1": "Ravi"}
if "A2" in seats:
    print("Taken")
else:
    print("Free")
```

```output
Free
```

Websites check like this before they let you pick a username.

**Remember:** when you *read* with square brackets, the key must exist. `in` asks politely first.

*Checking takes four lines, though. If all you want is "the price, or 0 if we don't sell it", is there a shorter way?*

## Common mistake

```wrong
menu = {"tea": 2}
print(2 in menu)
```

`in` looks at the keys, not the values. The first one prints `False`.

```right
menu = {"tea": 2}
print("tea" in menu)
```

## Words

- **KeyError**: the error you get when you ask a dictionary for a key it doesn't have
  - later: catching it with try/except; that errors are classes in a family
  - later in: py.exceptions

## Quiz

### What happens when this runs?

```python
menu = {"tea": 2}
print(menu["cake"])
```

- [ ] It prints `0`
- [x] It stops with a `KeyError`
- [ ] It prints `None`

Why: When you read with square brackets, the key must exist. Python doesn't make up a value for a missing one.
Id: DICT-p3-q1

### What does this print?

```python
menu = {"coffee": 4, "tea": 2}
print("tea" in menu)
```

Answer: True
Why: `"tea"` is one of the keys, so the answer is `True`.
Id: DICT-p3-q2

### What does this print?

```python
menu = {"coffee": 4, "tea": 2}
print(4 in menu)
```

Answer: False
Why: `4` is a value, not a key. `in` only checks keys.
Id: DICT-p3-q3

### Your menu has `"tea"`, but you get `KeyError: 'Tea'`. What went wrong?

- [ ] The menu is empty
- [ ] Tea has no price
- [x] The code looked up `"Tea"` with a capital T, which is a different key

Why: The name after `KeyError` is exactly what the code asked for. `"Tea"` and `"tea"` are different text, so they are different keys.
Id: DICT-p3-q4

## Exercises

### Is it in the fridge?

Print `True` if `food` is one of the keys in `fridge`, and `False` if it isn't.

```start
fridge = {"eggs": 6, "milk": 1}
food = "jam"

# your line here
```

```solution
fridge = {"eggs": 6, "milk": 1}
food = "jam"

print(food in fridge)
```

```output
False
```

Set: food = 'milk'

```output
True
```

Set: food = 'jam'
Set: fridge = {'jam': 2}

```output
True
```

Hint: There is a small word that asks this question.
Hint: Start with `print(food`.
Id: DICT-p3-c1

### On the guest list?

Print `True` if `visitor` is on the guest list, and `False` if not.

```start
tables = {"Iris": 4, "Theo": 2}
visitor = "Theo"

# your line here
```

```solution
tables = {"Iris": 4, "Theo": 2}
visitor = "Theo"

print(visitor in tables)
```

```output
True
```

Set: visitor = 'Max'

```output
False
```

Set: visitor = 'Theo'
Set: tables = {'Iris': 4}

```output
False
```

Hint: The names are the keys.
Hint: Start with `print(visitor in`.
Id: DICT-p3-c2

### Is the name taken?

`users` holds the usernames already in use. Print `True` if `wanted` is already taken, and `False` if not.

```start
users = {"sunny": 1, "pixel": 2}
wanted = "comet"

# your line here
```

```solution
users = {"sunny": 1, "pixel": 2}
wanted = "comet"

print(wanted in users)
```

```output
False
```

Set: wanted = 'pixel'

```output
True
```

Set: wanted = 'comet'
Set: users = {'comet': 3}

```output
True
```

Repeat: yes
Hint: A taken name is one that is already a key.
Hint: Start with `print(wanted`.
Id: DICT-p3-c3

### Say it in French

If `word` is in `french`, print the French word. If it isn't, print `no idea`.

```start
french = {"cat": "chat", "bread": "pain"}
word = "bread"

# your code here
```

```solution
french = {"cat": "chat", "bread": "pain"}
word = "bread"

if word in french:
    print(french[word])
else:
    print("no idea")
```

```output
pain
```

Set: word = 'train'

```output
no idea
```

Set: word = 'milk'
Set: french = {'milk': 'lait'}

```output
lait
```

Hint: Ask first, then look up.
Hint: Start with `if word in french:`.
Id: DICT-p3-c4

### No more crash

This code crashes, because pizza isn't on the menu. Change it so it prints the price when `item` is on the menu, and `not on the menu` when it isn't.

```start
menu = {"coffee": 4, "tea": 2}
item = "pizza"

print(menu[item])
```

```solution
menu = {"coffee": 4, "tea": 2}
item = "pizza"

if item in menu:
    print(menu[item])
else:
    print("not on the menu")
```

```output
not on the menu
```

Set: item = 'tea'

```output
2
```

Set: item = 'pizza'
Set: menu = {'pizza': 9}

```output
9
```

Kind: fix
Hint: Which question can you ask before you read the price?
Hint: Start with `if item in menu:`.
Id: DICT-p3-c5

### Find the capital

This should print the capital of Japan, but it stops with a `KeyError`. Read the name in the error and fix the lookup. Don't change the first line.

```start
capitals = {"japan": "Tokyo", "egypt": "Cairo"}

print(capitals["Japan"])
```

```solution
capitals = {"japan": "Tokyo", "egypt": "Cairo"}

print(capitals["japan"])
```

```output
Tokyo
```

Set: capitals = {'japan': 'TOKYO', 'egypt': 'CAIRO'}

```output
TOKYO
```

Kind: fix
Hint: Compare the name in the error with the keys, letter by letter.
Hint: The key starts with a small `j`.
Id: DICT-p3-c6

### Sign the visitor book

If `name` is already in `visits`, print `welcome back`. If not, add the name with the value `1`, then print `visits`.

```start
visits = {"Ola": 3}
name = "Ben"

# your code here
```

```solution
visits = {"Ola": 3}
name = "Ben"

if name in visits:
    print("welcome back")
else:
    visits[name] = 1
    print(visits)
```

```output
{'Ola': 3, 'Ben': 1}
```

Set: name = 'Ola'

```output
welcome back
```

Set: name = 'Kim'

```output
{'Ola': 3, 'Kim': 1}
```

Hint: There are two branches. Only one of them changes the dictionary.
Hint: Start with `if name in visits:`.
Id: DICT-p3-c7

### The ticket desk

For each show in `asked`, print the number of seats left from `seats`. If the show isn't in `seats`, print `no such show`.

```start
seats = {"circus": 12, "opera": 3}
asked = ["opera", "ballet", "circus"]

# your code here
```

```solution
seats = {"circus": 12, "opera": 3}
asked = ["opera", "ballet", "circus"]

for show in asked:
    if show in seats:
        print(seats[show])
    else:
        print("no such show")
```

```output
3
no such show
12
```

Set: asked = ['magic', 'circus']

```output
no such show
12
```

Set: seats = {'ballet': 8}

```output
no such show
8
no such show
```

Skills: py.dicts, py.for
Hint: Go through the requests one by one, and check each before you look it up.
Hint: Start with `for show in asked:`.
Id: DICT-p3-c8

# Asking with a backup answer
Id: DICT-p4
Subtitle: Use get when a missing key is normal
Skills: py.dicts
Pass: 0.75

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

# Printing the whole menu
Id: DICT-p5
Subtitle: Go through every pair with a loop
Skills: py.dicts
Pass: 0.75

It's time to print the menu for the wall. You could write one `print` for each item, but then you'd have to edit your code every time the menu changes.

You already know how to go through a list with `for`.

?? What do you get if you try it on a dictionary: names, prices or both?

## A plain loop gives you the keys

```python
menu = {"coffee": 4, "tea": 2}
for item in menu:
    print(item)
```

It prints:

```output
coffee
tea
```

You get the names, but no prices. That's half of what you need.

## `items()` gives you both halves

```python
for item, price in menu.items():
    print(f"{item} costs {price}")
```

It prints:

```output
coffee costs 4
tea costs 2
```

There are two names after `for` because each turn of the loop hands you two things: a key and its value.

- On the first turn, `item` is `"coffee"` and `price` is `4`.
- On the second turn, `item` is `"tea"` and `price` is `2`.

You can choose any names you like. The first one always gets the key, and the second one gets the value.

A name after `for` that gets a new thing on each turn is called a **loop variable**. Here there are two.

## In what order?

Pairs come out in the order you added them. Add juice today, and it shows up last.

## Adding up and picking out

```python
steps = {"Mon": 4000, "Tue": 9000}
total = 0
for day, count in steps.items():
    total = total + count
print(total)
```

```output
13000
```

```python
for day, count in steps.items():
    if count > 5000:
        print(day)
```

```output
Tue
```

A shopping app walks through your cart like this to show each line and the total.

## Watch out for one letter

`item` is a name we picked for one key. `.items()`, with an *s* and round brackets, is the part that belongs to Python.

**Remember:** `for key in d` gives you keys. `for key, value in d.items()` gives you both.

*So far you have typed every value yourself. What if a dictionary could fill itself in, by counting things for you?*

## Common mistake

```wrong
menu = {"tea": 2}
for item, price in menu:
    print(item, price)
```

A plain loop gives only the key. You need `.items()` to get both halves.

```right
menu = {"tea": 2}
for item, price in menu.items():
    print(item, price)
```

## Words

- **loop variable**: the name after `for` that gets a new thing on each turn

## Quiz

### What does this print? Write the words on one line, separated by spaces.

```python
stock = {"cups": 7, "forks": 3}
for thing in stock:
    print(thing)
```

Answer: cups forks | cups, forks | cups,forks
Why: A plain loop goes over the keys only, in the order they were added.
Id: DICT-p5-q1

### In this loop, what is `b` on the first turn?

```python
stock = {"cups": 7, "forks": 3}
for a, b in stock.items():
    print(b)
```

- [ ] `"cups"`
- [x] `7`
- [ ] `("cups", 7)`

Why: The first name gets the key and the second name gets the value. The names themselves don't matter.
Id: DICT-p5-q2

### What does this print?

```python
stock = {"cups": 7, "forks": 3}
total = 0
for name, count in stock.items():
    total = total + count
print(total)
```

Answer: 10
Why: Each turn adds one value to `total`: first 7, then 3.
Id: DICT-p5-q3

### Which line lets you use both the name and the price inside the loop?

- [x] `for name, price in menu.items():`
- [ ] `for name in menu:`
- [ ] `for name, price in menu:`

Why: `.items()` hands over pairs. Without it you only get keys, so there is no price to put in the second name.
Id: DICT-p5-q4

## Exercises

### Who is in the choir?

Print the name of each singer in `choir`, one per line.

```start
choir = {"Ava": "alto", "Ben": "bass", "Cleo": "soprano"}

# your loop here
```

```solution
choir = {"Ava": "alto", "Ben": "bass", "Cleo": "soprano"}

for name in choir:
    print(name)
```

```output
Ava
Ben
Cleo
```

Set: choir = {'Dan': 'tenor', 'Eve': 'alto'}

```output
Dan
Eve
```

Skills: py.dicts, py.for
Hint: A plain loop over a dictionary gives you one half of each pair.
Hint: Start with `for name in choir:`.
Id: DICT-p5-c1

### The zoo sign

Print the name of each animal in `zoo`, one per line.

```start
zoo = {"otter": 4, "owl": 2, "yak": 1}

# your loop here
```

```solution
zoo = {"otter": 4, "owl": 2, "yak": 1}

for animal in zoo:
    print(animal)
```

```output
otter
owl
yak
```

Set: zoo = {'emu': 3, 'fox': 5}

```output
emu
fox
```

Skills: py.dicts, py.for
Hint: The animal names are the keys.
Hint: Start with `for animal in zoo:`.
Id: DICT-p5-c2

### The bus board

Print one line for each bus in `departures`: the place, a colon, a space and the minutes to wait.

```start
departures = {"Mill Road": 4, "Station": 11}

# your loop here
```

```solution
departures = {"Mill Road": 4, "Station": 11}

for place, minutes in departures.items():
    print(f"{place}: {minutes}")
```

```output
Mill Road: 4
Station: 11
```

Set: departures = {'Harbour': 2, 'School': 7, 'Zoo': 19}

```output
Harbour: 2
School: 7
Zoo: 19
```

Skills: py.dicts, py.for
Repeat: yes
Hint: You need both halves of each pair.
Hint: Start with `for place, minutes in departures.items():`.
Id: DICT-p5-c3

### Who has which pet

Print one sentence for each pair in `owners`, like `Priya has a rabbit`.

```start
owners = {"Joy": "gecko", "Ali": "parrot"}

# your loop here
```

```solution
owners = {"Joy": "gecko", "Ali": "parrot"}

for person, pet in owners.items():
    print(f"{person} has a {pet}")
```

```output
Joy has a gecko
Ali has a parrot
```

Set: owners = {'Kofi': 'dog', 'Rosa': 'cat', 'Li': 'snail'}

```output
Kofi has a dog
Rosa has a cat
Li has a snail
```

Skills: py.dicts, py.for
Hint: An f-string can hold both loop variables.
Hint: Start with `for person, pet in owners.items():`.
Id: DICT-p5-c4

### Signs for the wall

Build a list called `signs` with one line of text for each item on the menu, in order, like `juice: 5`. Then print `signs`.

```start
menu = {"coffee": 4, "tea": 2, "cake": 5}
signs = []
# your loop here

print(signs)
```

```solution
menu = {"coffee": 4, "tea": 2, "cake": 5}
signs = []
for item, price in menu.items():
    signs.append(f"{item}: {price}")

print(signs)
```

```output
['coffee: 4', 'tea: 2', 'cake: 5']
```

Set: menu = {'soup': 6, 'roll': 1}

```output
['soup: 6', 'roll: 1']
```

Skills: py.dicts, py.for
Repeat: yes
Hint: Which loop gives you the key and the value together?
Hint: Start with `for item, price in menu.items():`, then use `signs.append(...)`.
Id: DICT-p5-c5

### Birthday list

This should print each name with an age, but it stops with an error. Fix it.

```start
ages = {"Nia": 8, "Oskar": 10}

for name, age in ages:
    print(f"{name} is {age}")
```

```solution
ages = {"Nia": 8, "Oskar": 10}

for name, age in ages.items():
    print(f"{name} is {age}")
```

```output
Nia is 8
Oskar is 10
```

Set: ages = {'Pim': 6}

```output
Pim is 6
```

Kind: fix
Skills: py.dicts, py.for
Hint: A plain loop gives only the keys. What gives both halves?
Hint: Change the end of the `for` line to use `.items()`.
Id: DICT-p5-c6

### Kilometres this week

`runs` says how far you ran each day. Print the total.

```start
runs = {"Mon": 3, "Thu": 5, "Sat": 8}
total = 0

# your loop here

print(total)
```

```solution
runs = {"Mon": 3, "Thu": 5, "Sat": 8}
total = 0

for day, km in runs.items():
    total = total + km

print(total)
```

```output
16
```

Set: runs = {'Tue': 4, 'Fri': 4}

```output
8
```

Set: runs = {'Sun': 21}

```output
21
```

Skills: py.dicts, py.for
Hint: Each turn adds one day's distance.
Hint: Start with `for day, km in runs.items():`.
Id: DICT-p5-c7

### Time to restock

Print the name of every thing in `supplies` that has fewer than `3` left, one per line.

```start
supplies = {"soap": 1, "rice": 7, "salt": 2, "oil": 3}

# your code here
```

```solution
supplies = {"soap": 1, "rice": 7, "salt": 2, "oil": 3}

for thing, left in supplies.items():
    if left < 3:
        print(thing)
```

```output
soap
salt
```

Set: supplies = {'tape': 9, 'glue': 0, 'pens': 3, 'paper': 2}

```output
glue
paper
```

Skills: py.dicts, py.for, py.if
Hint: Look at both halves of each pair, and print only some names.
Hint: Start with `for thing, left in supplies.items():`.
Id: DICT-p5-c8

# Counting things
Id: DICT-p6
Subtitle: Let the dictionary fill itself in
Skills: py.dicts
Pass: 0.75

Here are this morning's orders: tea, coffee, tea, cake, tea. What sold best? With five orders you can just look. With five thousand you need a tally.

?? How would you count them with a pen and paper?

## A tally is a dictionary

On paper, you'd go down the list. A new drink gets its name and a 1. A drink you've seen gets 1 more. A dictionary is that piece of paper: the drink is the key, and the number so far is the value.

Your first idea might be this:

```python
counts = {}
counts["tea"] = counts["tea"] + 1
```

```error
KeyError: 'tea'
```

To add 1, Python must first read the old number, and there isn't one yet. You already have the tool for "read it, or use 0".

## The counting pattern

```python
orders = ["tea", "coffee", "tea", "cake", "tea"]
counts = {}
for drink in orders:
    counts[drink] = counts.get(drink, 0) + 1
print(counts)
```

```output
{'tea': 3, 'coffee': 1, 'cake': 1}
```

`counts = {}` is an empty dictionary: a blank piece of paper. Read the right side first: the old number (or 0), plus 1. Then store it.

1. `"tea"`: 0 + 1, so tea is 1.
2. `"coffee"`: 0 + 1, so coffee is 1.
3. `"tea"`: 1 + 1, so tea is 2.

Adding 1 to a number you already keep is called an **increment**.

## Same line, new scene

```python
colours = {}
for car in ["red", "blue", "red"]:
    colours[car] = colours.get(car, 0) + 1
print(colours["red"])
```

```output
2
```

A tally can also start with numbers already in it:

```python
likes = {"cat video": 10}
likes["cat video"] = likes.get("cat video", 0) + 1
print(likes)
```

```output
{'cat video': 11}
```

**Where you'll use this:** like buttons, poll results, "how many of each size are left".

**Remember:** *new count = old count, or 0, plus 1.*

*Now you know that three teas were sold. But who ordered them? One number can't tell you that.*

## Common mistake

```wrong
counts = {}
counts["tea"] = counts["tea"] + 1
```

The first time, there is no old number to read, so the first one is a `KeyError`.

```right
counts = {}
counts["tea"] = counts.get("tea", 0) + 1
```

## Words

- **increment**: to add 1 (or another step) to a number you already keep

## Quiz

### What does this print?

```python
counts = {}
for x in ["a", "b", "a"]:
    counts[x] = counts.get(x, 0) + 1
print(counts["a"])
```

Answer: 2
Why: `"a"` goes from 0 to 1 the first time, and from 1 to 2 the second time.
Id: DICT-p6-q1

### In `counts.get(drink, 0) + 1`, what is the `0` for?

- [ ] It resets the count each time
- [ ] It's the position of the first drink
- [x] It's the old count when the drink hasn't been seen yet

Why: It's the backup answer. Once the drink has a count, that real number is used and the `0` is ignored.
Id: DICT-p6-q2

### Why does this crash?

```python
counts = {}
for drink in ["tea", "tea"]:
    counts[drink] = counts[drink] + 1
```

- [x] On the first turn there is no old value of `counts["tea"]` to read
- [ ] You can't add 1 inside a dictionary
- [ ] `counts` has to start as a list

Why: The right side runs first, and it reads a key that doesn't exist yet. `counts.get(drink, 0)` fixes it.
Id: DICT-p6-q3

### What does this print?

```python
counts = {}
for x in ["red", "blue", "red", "red"]:
    counts[x] = counts.get(x, 0) + 1
print(len(counts))
```

Answer: 2
Why: There are four words but only two different ones. Each different word gets one key.
Id: DICT-p6-q4

## Exercises

### Count the votes

A class voted on a school trip. Change **one line** so that `counts` says how many times each answer was given.

```start
votes = ["yes", "no", "yes"]
counts = {}
for vote in votes:
    counts[vote] = 1
print(counts)
```

```solution
votes = ["yes", "no", "yes"]
counts = {}
for vote in votes:
    counts[vote] = counts.get(vote, 0) + 1
print(counts)
```

```output
{'yes': 2, 'no': 1}
```

Set: votes = ['no', 'no', 'maybe', 'no', 'yes']

```output
{'no': 3, 'maybe': 1, 'yes': 1}
```

Kind: fill
Hint: Right now every answer stays at 1. What was the old number?
Hint: Start the right side with `counts.get(vote, 0)`.
Id: DICT-p6-c1

### Birds in the garden

You wrote down each bird you saw. Inside the loop, count them in `seen`.

```start
birds = ["crow", "robin", "crow", "crow"]
seen = {}
for bird in birds:
    pass  # replace this line
print(seen)
```

```solution
birds = ["crow", "robin", "crow", "crow"]
seen = {}
for bird in birds:
    seen[bird] = seen.get(bird, 0) + 1
print(seen)
```

```output
{'crow': 3, 'robin': 1}
```

Set: birds = ['owl', 'robin', 'robin']

```output
{'owl': 1, 'robin': 2}
```

Kind: fill
Hint: New count = old count, or 0, plus 1.
Hint: Begin with `seen[bird] =` and read the old number with `get`.
Id: DICT-p6-c2

### Count the stars

Customers left star ratings from 1 to 5. Fill `tally` so it says how many times each rating was given. The keys here are numbers, which works just like text.

```start
ratings = [5, 4, 5, 1, 5]
tally = {}
# your loop here

print(tally)
```

```solution
ratings = [5, 4, 5, 1, 5]
tally = {}
for stars in ratings:
    tally[stars] = tally.get(stars, 0) + 1

print(tally)
```

```output
{5: 3, 4: 1, 1: 1}
```

Set: ratings = [3, 3, 2]

```output
{3: 2, 2: 1}
```

Repeat: yes
Hint: Go through `ratings` with a `for` loop. Each rating is a key.
Hint: New count = old count, or 0, plus 1.
Id: DICT-p6-c3

### Lost gloves

The lost property box holds these things. Count them, then print how many gloves there are, like `Gloves: 2`. It must say `Gloves: 0` when there are none.

```start
found = ["glove", "hat", "glove", "scarf"]
# your code here
```

```solution
found = ["glove", "hat", "glove", "scarf"]
counts = {}
for thing in found:
    counts[thing] = counts.get(thing, 0) + 1
print(f"Gloves: {counts.get('glove', 0)}")
```

```output
Gloves: 2
```

Set: found = ['hat', 'hat']

```output
Gloves: 0
```

Set: found = ['glove', 'glove', 'glove']

```output
Gloves: 3
```

Hint: First count everything, as before. Then read just one count.
Hint: The glove key may be missing at the end too. Which way of reading has a backup?
Id: DICT-p6-c4

### Add today's points

`points` already holds yesterday's scores. Each name in `winners` won one more point today. Update `points`.

```start
points = {"red": 4, "blue": 2}
winners = ["blue", "green", "blue"]
# your loop here

print(points)
```

```solution
points = {"red": 4, "blue": 2}
winners = ["blue", "green", "blue"]
for team in winners:
    points[team] = points.get(team, 0) + 1

print(points)
```

```output
{'red': 4, 'blue': 4, 'green': 1}
```

Set: points = {}
Set: winners = ['red', 'red']

```output
{'red': 2}
```

Set: points = {'green': 7}
Set: winners = ['green', 'red']

```output
{'green': 8, 'red': 1}
```

Repeat: yes
Hint: Don't make a new dictionary. Add to the one you have.
Hint: Loop over `winners`, and increment `points[team]`.
Id: DICT-p6-c5

### Fix the goal chart

This should count each player's goals, but it stops with an error. Run it, read the message, and fix it.

```start
goals = ["Asha", "Ben", "Asha"]
chart = {}
for player in goals:
    chart[player] = chart[player] + 1
print(chart)
```

```solution
goals = ["Asha", "Ben", "Asha"]
chart = {}
for player in goals:
    chart[player] = chart.get(player, 0) + 1
print(chart)
```

```output
{'Asha': 2, 'Ben': 1}
```

Set: goals = ['Carl', 'Carl', 'Carl', 'Dia']

```output
{'Carl': 3, 'Dia': 1}
```

Kind: fix
Hint: On the first goal, is there an old number to read?
Hint: Replace `chart[player]` on the right with a `get` that has a backup.
Id: DICT-p6-c6

### Print the scoreboard

Count the wins, then print one line for each name, like `Tom: 2`.

```start
wins = ["Tom", "Uma", "Tom"]
# your code here
```

```solution
wins = ["Tom", "Uma", "Tom"]
board = {}
for name in wins:
    board[name] = board.get(name, 0) + 1
for name, number in board.items():
    print(f"{name}: {number}")
```

```output
Tom: 2
Uma: 1
```

Set: wins = ['Uma', 'Vik', 'Vik', 'Vik']

```output
Uma: 1
Vik: 3
```

Hint: Two loops, one after the other: one counts, one prints.
Hint: The second loop can start `for name, number in board.items():`.
Id: DICT-p6-c7

### Songs on repeat

Which songs did you play **more than once**? Count the plays, then print the name of each such song, one per line, in the order first played.

```start
# Keep this line. Write the rest yourself.
plays = ["Halo", "Yellow", "Halo", "Perfect", "Yellow", "Halo"]
```

```solution
plays = ["Halo", "Yellow", "Halo", "Perfect", "Yellow", "Halo"]
counts = {}
for song in plays:
    counts[song] = counts.get(song, 0) + 1
for song, number in counts.items():
    if number > 1:
        print(song)
```

```output
Halo
Yellow
```

Set: plays = ['Sunny', 'Rain', 'Rain']

```output
Rain
```

Set: plays = ['A', 'B', 'B', 'C', 'C', 'D']

```output
B
C
```

Hint: Count first. Then go through the counts and pick some.
Hint: In the second loop, use an `if` on the number.
Id: DICT-p6-c8

# One name, many things
Id: DICT-p7
Subtitle: Store a list as the value
Skills: py.dicts
Pass: 0.75

You know that three teas were ordered. Now they're ready, and you need to call out names. A count of 3 doesn't help. You need Mia, Leo and Ana.

?? One key has one value. So how could `"tea"` give you three names?

## The value can be a list

```python
waiting = {"tea": ["Mia", "Leo"], "cake": ["Sam"]}
print(waiting["tea"])
```

```output
['Mia', 'Leo']
```

There is still one key and one value. The value just happens to be a list, as long as you like. Something inside something else like this is called **nested**: here, a list is nested in a dictionary.

## Adding a name

`waiting["tea"]` gives you the list, so you can do anything with it that you do with a list:

```python
waiting["tea"].append("Ana")
print(waiting["tea"])
```

```output
['Mia', 'Leo', 'Ana']
```

Read it from left to right: find the tea list, then add Ana to it.

## The first person in line

Now Bo orders a juice. Nobody has ordered juice yet, so there is no list to add to:

```python
waiting["juice"].append("Bo")
```

```error
KeyError: 'juice'
```

It's the same problem you had with counting. The fix has the same idea: make sure there's something to start from.

```python
if "juice" not in waiting:
    waiting["juice"] = []
waiting["juice"].append("Bo")
print(waiting["juice"])
```

```output
['Bo']
```

`not in` asks the opposite of `in`: is this key missing? When counting, you start from `0`. When collecting, you start from an empty list, `[]`.

**Where you'll use this:** the songs in each playlist, the photos in each album, the people waiting at each desk.

**Remember:** if there's no list yet, make an empty one. Then append.

*Your dictionary now knows who wants what. But one order has more to it: a name, a drink, a size. Where does all of that go?*

## Common mistake

```wrong
waiting = {}
waiting["tea"].append("Mia")
```

You can only append to a list that is already there. Make the empty list first.

```right
waiting = {}
waiting["tea"] = []
waiting["tea"].append("Mia")
```

## Words

- **nested**: placed inside another of its kind of container, like a list inside a dictionary

## Quiz

### What does this print?

```python
waiting = {"tea": ["Mia", "Leo"]}
print(len(waiting["tea"]))
```

Answer: 2
Why: `waiting["tea"]` is the list `["Mia", "Leo"]`, which has 2 names in it.
Id: DICT-p7-q1

### What does this print?

```python
waiting = {"tea": ["Mia"]}
waiting["tea"].append("Leo")
print(waiting["tea"][1])
```

Answer: Leo | 'Leo'
Why: After the append, the list is `["Mia", "Leo"]`. List positions start at 0, so `[1]` is Leo.
Id: DICT-p7-q2

### `waiting` has no `"soup"` key yet. What must happen before you can append a name to it?

- [ ] Nothing: `append` makes the list for you
- [x] `waiting["soup"] = []`
- [ ] `waiting["soup"] = 0`

Why: There has to be a list to append to. `0` is the right start for counting, but a number has no `append`.
Id: DICT-p7-q3

### What is wrong with this way of adding Leo?

```python
waiting = {"tea": ["Mia"]}
waiting["tea"] = "Leo"
```

- [x] It replaces Mia: the value is now just the text `"Leo"`
- [ ] Nothing: tea now has both names
- [ ] It gives a `KeyError`

Why: `=` stores a new value under the key, so the old list is lost. To keep Mia, use `waiting["tea"].append("Leo")`.
Id: DICT-p7-q4

## Exercises

### Add to the playlist

Add the song in `song` to the `"rock"` list.

```start
music = {"rock": ["Thunder"], "pop": ["Flowers"]}
song = "Numb"
# your line here

print(music["rock"])
```

```solution
music = {"rock": ["Thunder"], "pop": ["Flowers"]}
song = "Numb"
music["rock"].append(song)

print(music["rock"])
```

```output
['Thunder', 'Numb']
```

Set: song = 'Creep'

```output
['Thunder', 'Creep']
```

Hint: `music["rock"]` is a list. How do you add to a list?
Hint: Start with `music["rock"].append(`.
Id: DICT-p7-c1

### Join a team

A new player joins one of the teams. Add `player` to the list for `team`.

```start
teams = {"owls": ["Ira"], "foxes": ["Dev", "Kim"]}
team = "foxes"
player = "Noor"
# your line here

print(teams)
```

```solution
teams = {"owls": ["Ira"], "foxes": ["Dev", "Kim"]}
team = "foxes"
player = "Noor"
teams[team].append(player)

print(teams)
```

```output
{'owls': ['Ira'], 'foxes': ['Dev', 'Kim', 'Noor']}
```

Set: team = 'owls'
Set: player = 'Zed'

```output
{'owls': ['Ira', 'Zed'], 'foxes': ['Dev', 'Kim']}
```

Hint: The key is in a variable, so no quotes around it.
Hint: `teams[team]` is the list you want.
Id: DICT-p7-c2

### A new shelf

Nobody has made a shelf for this kind of book yet. Make an empty list under `kind`, then add `title` to it.

```start
shelves = {"crime": ["Rebecca"]}
kind = "poetry"
title = "Odes"
# your two lines here

print(shelves)
```

```solution
shelves = {"crime": ["Rebecca"]}
kind = "poetry"
title = "Odes"
shelves[kind] = []
shelves[kind].append(title)

print(shelves)
```

```output
{'crime': ['Rebecca'], 'poetry': ['Odes']}
```

Set: kind = 'travel'
Set: title = 'Wild'

```output
{'crime': ['Rebecca'], 'travel': ['Wild']}
```

Repeat: yes
Hint: There is no list to append to yet. What do you start from?
Hint: First line: `shelves[kind] = []`.
Id: DICT-p7-c3

### Seat the guests

Two guests arrive. Add `"Ana"` to the list for `"window"`, and add `"Bo"` to `"garden"`, where nobody is sitting yet. Don't edit the first line.

```start
tables = {"window": ["Mia"]}
# your code here

print(tables)
```

```solution
tables = {"window": ["Mia"]}
tables["window"].append("Ana")
tables["garden"] = []
tables["garden"].append("Bo")

print(tables)
```

```output
{'window': ['Mia', 'Ana'], 'garden': ['Bo']}
```

Set: tables = {'window': ['Raj', 'Tia']}

```output
{'window': ['Raj', 'Tia', 'Ana'], 'garden': ['Bo']}
```

Hint: The window table already has a list, so you can append to it straight away.
Hint: The garden table has no list yet. What do you start from when collecting?
Id: DICT-p7-c4

### Join the queue

Add `name` to the queue for `desk`. The desk may already have a queue, or it may not. Your code must work both ways, and must not lose anyone.

```start
queues = {"returns": ["Omar"]}
desk = "tickets"
name = "Lia"
# your code here

print(queues)
```

```solution
queues = {"returns": ["Omar"]}
desk = "tickets"
name = "Lia"
if desk not in queues:
    queues[desk] = []
queues[desk].append(name)

print(queues)
```

```output
{'returns': ['Omar'], 'tickets': ['Lia']}
```

Set: desk = 'returns'

```output
{'returns': ['Omar', 'Lia']}
```

Repeat: yes
Hint: Make a list only when there isn't one.
Hint: Start with `if desk not in queues:`.
Id: DICT-p7-c5

### Fix the missed calls

This should keep **every** caller for each day, but it only keeps the last one. Fix the code inside the loop.

```start
calls = {"Monday": []}
for caller in ["Gran", "Bank", "Jo"]:
    calls["Monday"] = [caller]
print(calls)
```

```solution
calls = {"Monday": []}
for caller in ["Gran", "Bank", "Jo"]:
    calls["Monday"].append(caller)
print(calls)
```

```output
{'Monday': ['Gran', 'Bank', 'Jo']}
```

Set: calls = {'Monday': ['Sam']}

```output
{'Monday': ['Sam', 'Gran', 'Bank', 'Jo']}
```

Kind: fix
Hint: `=` stores a new value and throws the old one away.
Hint: Append `caller` to the list that is already there.
Id: DICT-p7-c6

### How full is each room?

Print one line for each room with the number of people in it, like `lab: 2`.

```start
rooms = {"lab": ["Ann", "Raj"], "hall": ["Eve"]}
# your loop here
```

```solution
rooms = {"lab": ["Ann", "Raj"], "hall": ["Eve"]}
for room, people in rooms.items():
    print(f"{room}: {len(people)}")
```

```output
lab: 2
hall: 1
```

Set: rooms = {'gym': [], 'library': ['A', 'B', 'C']}

```output
gym: 0
library: 3
```

Hint: Each value is a list. What tells you how long a list is?
Hint: Start with `for room, people in rooms.items():`.
Id: DICT-p7-c7

### Your homework planner

Write a function `add_task(planner, day, task)`. `planner` is a dictionary from a day to a list of tasks. Add the task to that day's list, keeping what is already there, and **return** `planner`.

For example, `add_task({}, "Friday", "maths")` returns `{"Friday": ["maths"]}`.

```start
# Write add_task from scratch.
```

```solution
def add_task(planner, day, task):
    if day not in planner:
        planner[day] = []
    planner[day].append(task)
    return planner
```

```tests
_r = add_task({}, 'Friday', 'maths')
assert _r is not None, 'The function gave back None. Did you return the planner?'
assert _r == {'Friday': ['maths']}, f'A new day should get a list with the task in it, but you returned {_r}'
_r = add_task({'Monday': ['art']}, 'Monday', 'French')
assert _r == {'Monday': ['art', 'French']}, f'Keep the old task and add the new one, but you returned {_r}'
_r = add_task({'Monday': ['art']}, 'Sunday', 'read')
assert _r == {'Monday': ['art'], 'Sunday': ['read']}, f'Other days must stay, but you returned {_r}'
print('TESTS PASSED')

```

Hint: The day may be new, or may already have tasks.
Hint: Inside the function, start with `if day not in planner:`.
Id: DICT-p7-c8

# One order, all its details
Id: DICT-p8
Subtitle: A dictionary can describe a single thing
Skills: py.dicts
Pass: 0.75

Mia orders a large tea. You could keep that in a list, `["Mia", "tea", "large"]`. It works today. Next month you'll read `order[2]` and wonder what number 2 was.

?? What did you do before, when positions told you nothing?

## Give each detail a name

```python
order = {"name": "Mia", "drink": "tea", "size": "large"}
print(order["size"])
```

```output
large
```

The menu had many items of the same kind, each with a price. This dictionary describes **one** thing, and each key is one detail about it. A group of details about one thing is called a **record**.

The details can be different kinds of value:

```python
film = {"title": "Up", "minutes": 96}
print(f"{film['title']} lasts {film['minutes']} minutes")
```

```output
Up lasts 96 minutes
```

Inside an f-string in double quotes, write the key in single quotes.

## Many records: a list of dictionaries

A café has more than one order, so put the records in a list:

```python
orders = [
    {"name": "Mia", "drink": "tea"},
    {"name": "Leo", "drink": "cake"},
]
print(orders[0]["drink"])
```

```output
tea
```

Take it one bracket at a time:

1. `orders[0]` is the first order, a whole dictionary.
2. `["drink"]` then reads that order's drink.

## Going through all of them

```python
for order in orders:
    print(order["name"], "wants", order["drink"])
```

```output
Mia wants tea
Leo wants cake
```

On each turn, `order` is one whole dictionary.

## Why this shape matters

**Where you'll use this:** when an app loads your messages or a shop's products, the data usually arrives like this, as a list of dictionaries.

**Remember:** a list for "many of them", a dictionary for "the details of one".

*That's every piece you need. Next, you'll put them together: can you work out a customer's whole bill?*

## Common mistake

```wrong
orders = [{"name": "Mia"}]
print(orders["name"])
```

`orders` is a list. First pick one record by its position, then the detail by its name.

```right
orders = [{"name": "Mia"}]
print(orders[0]["name"])
```

## Words

- **record**: the details of one thing kept together, here as one dictionary
  - later: a class or dataclass, when a record needs its own functions
  - later in: py.classes

## Quiz

### What does this print?

```python
pet = {"name": "Rex", "kind": "dog", "age": 4}
print(pet["kind"])
```

Answer: dog | 'dog'
Why: Each key is one detail about the pet. `"kind"` is joined to `"dog"`.
Id: DICT-p8-q1

### What does this print?

```python
pets = [{"name": "Rex", "age": 4}, {"name": "Tom", "age": 9}]
print(pets[1]["name"])
```

Answer: Tom | 'Tom'
Why: `pets[1]` is the second dictionary, because positions start at 0. Then `["name"]` reads its name.
Id: DICT-p8-q2

### In this loop, what is `pet` on the first turn?

```python
pets = [{"name": "Rex", "age": 4}, {"name": "Tom", "age": 9}]
for pet in pets:
    print(pet["name"])
```

- [ ] `"name"`
- [ ] `"Rex"`
- [x] `{"name": "Rex", "age": 4}`

Why: You are looping over a **list**, so each turn gives you one thing from the list. Here that's a whole dictionary.
Id: DICT-p8-q3

### You need to store 50 books, each with a title and an author. Which shape fits?

- [ ] One list with 100 pieces of text
- [x] A list of 50 dictionaries, each with a `"title"` and an `"author"`
- [ ] One dictionary with the keys `"title"` and `"author"`

Why: Many books means a list, and the details of one book means a dictionary. A single dictionary has each key only once, so it can describe only one book.
Id: DICT-p8-q4

## Exercises

### Read the ticket

Print the film and the seat from this ticket, like `Coco, seat B4`.

```start
ticket = {"film": "Coco", "seat": "B4", "price": 8}
# your line here
```

```solution
ticket = {"film": "Coco", "seat": "B4", "price": 8}
print(f"{ticket['film']}, seat {ticket['seat']}")
```

```output
Coco, seat B4
```

Set: ticket = {'film': 'Jaws', 'seat': 'K12', 'price': 6}

```output
Jaws, seat K12
```

Hint: Each detail has a key. Which two do you need?
Hint: Start with `print(f"{ticket['film']}, ` and carry on.
Id: DICT-p8-c1

### A record for a pet

Make a record called `pet` with the keys `"name"` and `"legs"`, using the two variables.

```start
name = "Pip"
legs = 2
# make pet here

print(pet)
```

```solution
name = "Pip"
legs = 2
pet = {"name": name, "legs": legs}

print(pet)
```

```output
{'name': 'Pip', 'legs': 2}
```

Set: name = 'Bruno'
Set: legs = 4

```output
{'name': 'Bruno', 'legs': 4}
```

Hint: Keys are text in quotes. The variables have no quotes.
Hint: Start with `pet = {"name": name,`.
Id: DICT-p8-c2

### Second in line

Print the name of the **second** patient in the list.

```start
patients = [
    {"name": "Ola", "time": "9:00"},
    {"name": "Ken", "time": "9:15"},
]
# your line here
```

```solution
patients = [
    {"name": "Ola", "time": "9:00"},
    {"name": "Ken", "time": "9:15"},
]
print(patients[1]["name"])
```

```output
Ken
```

Set: patients = [{'name': 'Ana', 'time': '8:00'}, {'name': 'Raj', 'time': '8:20'}, {'name': 'Lu', 'time': '8:40'}]

```output
Raj
```

Repeat: yes
Hint: Two brackets: first pick the record, then the detail.
Hint: Positions start at 0. Start with `patients[1]`.
Id: DICT-p8-c3

### Names on the cups

Go through `orders` and collect just the names, in order, in a list called `names`.

```start
orders = [
    {"name": "Mia", "drink": "tea"},
    {"name": "Leo", "drink": "cake"},
    {"name": "Sam", "drink": "tea"},
]
names = []
# your loop here

print(names)
```

```solution
orders = [
    {"name": "Mia", "drink": "tea"},
    {"name": "Leo", "drink": "cake"},
    {"name": "Sam", "drink": "tea"},
]
names = []
for order in orders:
    names.append(order["name"])

print(names)
```

```output
['Mia', 'Leo', 'Sam']
```

Set: orders = [{'name': 'Zoe', 'drink': 'juice'}, {'name': 'Ben', 'drink': 'tea'}]

```output
['Zoe', 'Ben']
```

Hint: On each turn of the loop you have one whole dictionary. Which key do you need from it?
Hint: Inside the loop: `names.append(order[` and the key.
Id: DICT-p8-c4

### Fix the price tags

This should print each thing with its price, but it stops with an error. Fix it.

```start
things = [{"item": "lamp", "price": 15}, {"item": "rug", "price": 40}]
for thing in things:
    print(things["item"], things["price"])
```

```solution
things = [{"item": "lamp", "price": 15}, {"item": "rug", "price": 40}]
for thing in things:
    print(thing["item"], thing["price"])
```

```output
lamp 15
rug 40
```

Set: things = [{'item': 'vase', 'price': 9}]

```output
vase 9
```

Kind: fix
Hint: Which name holds one record, and which holds the whole list?
Hint: Inside the loop, read from `thing`.
Id: DICT-p8-c5

### Unread messages

Print who sent each message that you have **not** read, one name per line.

```start
messages = [
    {"sender": "Mum", "read": "no"},
    {"sender": "Gym", "read": "yes"},
    {"sender": "Jo", "read": "no"},
]
# your loop here
```

```solution
messages = [
    {"sender": "Mum", "read": "no"},
    {"sender": "Gym", "read": "yes"},
    {"sender": "Jo", "read": "no"},
]
for message in messages:
    if message["read"] == "no":
        print(message["sender"])
```

```output
Mum
Jo
```

Set: messages = [{'sender': 'Bank', 'read': 'yes'}, {'sender': 'Kai', 'read': 'no'}]

```output
Kai
```

Hint: Loop over the records, and use an `if` on one detail.
Hint: Start with `for message in messages:`.
Id: DICT-p8-c6

### The parcel moves on

The parcel has reached a new step. Change its `"status"` to the text in `news`, add a `"days"` detail equal to `1`, then print the whole record.

```start
parcel = {"to": "Nina", "status": "packed"}
news = "sent"
# your code here
```

```solution
parcel = {"to": "Nina", "status": "packed"}
news = "sent"
parcel["status"] = news
parcel["days"] = 1
print(parcel)
```

```output
{'to': 'Nina', 'status': 'sent', 'days': 1}
```

Set: parcel = {'to': 'Ravi', 'status': 'sent'}
Set: news = 'arrived'

```output
{'to': 'Ravi', 'status': 'arrived', 'days': 1}
```

Hint: A record is a dictionary, so you change it the way you changed the menu.
Hint: First line: `parcel["status"] = news`.
Id: DICT-p8-c7

### Friends nearby

Each friend is a record with a `"name"` and a `"city"`. Write a function `friends_in(friends, city)` that **returns** a list of the names of the friends in that city, in order.

```start
# Write friends_in from scratch.
```

```solution
def friends_in(friends, city):
    names = []
    for friend in friends:
        if friend["city"] == city:
            names.append(friend["name"])
    return names
```

```tests
_f = [{'name': 'Ana', 'city': 'Pune'}, {'name': 'Bo', 'city': 'Oslo'}, {'name': 'Cy', 'city': 'Pune'}]
_r = friends_in(_f, 'Pune')
assert _r is not None, 'The function gave back None. Did you return the list?'
assert _r == ['Ana', 'Cy'], f'In Pune there are Ana and Cy, but you returned {_r}'
assert friends_in(_f, 'Oslo') == ['Bo'], 'Only Bo is in Oslo'
assert friends_in(_f, 'Lima') == [], 'Nobody is in Lima, so return an empty list'
assert friends_in([{'name': 'Di', 'city': 'Lima'}], 'Lima') == ['Di'], 'Use the list the function is given'
print('TESTS PASSED')

```

Hint: Start from an empty list, and add to it inside a loop.
Hint: Inside the function: `names = []`, then `for friend in friends:`.
Id: DICT-p8-c8

# Mix it: the bill
Id: DICT-p9
Subtitle: Look up, loop and handle what's missing, all at once
Skills: py.dicts
Pass: 0.75
Uses: Part 1: looking up; Part 4: get with a backup; Part 5: items()

Leo's order arrives as a dictionary: two teas, one cake and a smoothie.

```python
menu = {"coffee": 4, "tea": 2, "cake": 5}
order = {"tea": 2, "cake": 1, "smoothie": 1}
```

?? What does he owe? Work it out by hand first. What do you do about the smoothie?

There is no new tool to learn here. You have each piece, and the skill now is choosing which one to use when.

## Say it in plain words first

1. Start the total at 0.
2. Go through the order, one item at a time.
3. Find the item's price on the menu.
4. Multiply the price by how many he wants, and add that to the total.

## Match each step to a tool

- "Go through the order" needs the item **and** how many. That's `.items()`, from Part 5.
- "Find the price" is a lookup, from Part 1.
- The smoothie isn't on the menu. We'll charge 0 for it, so that lookup needs `get`, from Part 4.

## Now the code almost writes itself

```python
total = 0
for item, quantity in order.items():
    price = menu.get(item, 0)
    total = total + price * quantity
print(total)
```

```output
9
```

Check it by hand: 2 teas make 4, one cake makes 5, and the smoothie adds 0.

## Two dictionaries, one key

`item` comes **out of** `order` as a key, and goes **into** `menu` as a key. The same name connects the two dictionaries.

```python
ages = {"Rex": 4, "Tom": 9}
foods = {"Rex": "bones", "Tom": "fish"}
for name, age in ages.items():
    print(f"{name}, {age}, eats {foods[name]}")
```

```output
Rex, 4, eats bones
Tom, 9, eats fish
```

## Hand the answer back

Put the steps in a function, and it can be used again and again:

```python
def count_things(order):
    total = 0
    for item, quantity in order.items():
        total = total + quantity
    return total

print(count_things(order))
```

```output
4
```

What `return` hands back is the **return value**. Here it is 4.

**Where you'll use this:** every online basket works out its total this way.

**Remember:** plain words first, then a tool for each step, then code.

*One order is done. What if you have a whole day of them, and you want them sorted by table?*

## Common mistake

```wrong
for price in [2, 3]:
    total = 0
    total = total + price
print(total)
```

Inside the loop, `total` goes back to 0 every turn, so you only keep the last price.

```right
total = 0
for price in [2, 3]:
    total = total + price
print(total)
```

## Words

- **return value**: what a function hands back with `return`

## Quiz

### What does this print?

```python
prices = {"pen": 3, "book": 10}
cart = {"pen": 2, "book": 1}
total = 0
for item, quantity in cart.items():
    total = total + prices[item] * quantity
print(total)
```

Answer: 16
Why: Two pens make 6 and one book makes 10, so the total is 16.
Id: DICT-p9-q1

### Look at the café code again. What would change with `menu[item]` instead of `menu.get(item, 0)`?

- [ ] The smoothie would cost 1
- [ ] Nothing would change
- [x] It would stop with a `KeyError` at the smoothie

Why: Square brackets insist that the key exists, and the smoothie isn't on the menu.
Id: DICT-p9-q2

### You want to know how many things Leo ordered altogether, whatever they are. What do you need?

- [x] Only `order`: add up its values
- [ ] Only `menu`: count its keys
- [ ] Both dictionaries

Why: The quantities are the values in `order`. Prices don't matter for this question, so `menu` isn't needed.
Id: DICT-p9-q3

### In `for item, quantity in order.items():`, why can `item` be used to look things up in `menu`?

- [ ] `menu` and `order` have the same length
- [x] Both dictionaries use the item's name as the key
- [ ] A loop variable works in any dictionary

Why: The shared key connects them. If `menu` used numbers as keys, `"tea"` wouldn't find anything. The lengths don't matter.
Id: DICT-p9-q4

## Exercises

### Pack the bag

This dictionary says how many of each thing you're packing. Print how many things that is altogether.

```start
bag = {"socks": 4, "shirts": 3, "hats": 1}
# your code here
```

```solution
bag = {"socks": 4, "shirts": 3, "hats": 1}
total = 0
for thing, number in bag.items():
    total = total + number
print(total)
```

```output
8
```

Set: bag = {'socks': 2, 'maps': 5}

```output
7
```

Hint: Start a total at 0, and add each number to it.
Hint: Start with `total = 0`, then loop over `bag.items()`.
Id: DICT-p9-c1

### Fireworks shop

Print what this basket costs. Every item in the basket has a price.

```start
prices = {"rocket": 6, "fountain": 4, "sparkler": 1}
basket = {"rocket": 2, "sparkler": 10}
# your code here
```

```solution
prices = {"rocket": 6, "fountain": 4, "sparkler": 1}
basket = {"rocket": 2, "sparkler": 10}
total = 0
for item, number in basket.items():
    total = total + prices[item] * number
print(total)
```

```output
22
```

Set: basket = {'fountain': 3}

```output
12
```

Hint: Which dictionary do you loop over, and which do you look things up in?
Hint: `for item, number in basket.items():`
Id: DICT-p9-c2

### Fix the quiz score

`answers` says how many questions of each kind you got right. `points` says what each kind is worth, and a kind not listed is worth 1. This code stops with an error, and its sum is wrong too. Print the right score.

```start
points = {"music": 2, "history": 3}
answers = {"music": 4, "food": 2, "history": 1}
score = 0
for kind, right in answers.items():
    score = score + points[kind]
print(score)
```

```solution
points = {"music": 2, "history": 3}
answers = {"music": 4, "food": 2, "history": 1}
score = 0
for kind, right in answers.items():
    score = score + points.get(kind, 1) * right
print(score)
```

```output
13
```

Set: answers = {'history': 5, 'sport': 3}

```output
18
```

Set: points = {'food': 10}

```output
25
```

Kind: fix
Hint: Two problems: a kind with no points, and how many you got right.
Hint: Use `points.get(kind, 1)`, and multiply.
Id: DICT-p9-c3

### Print the receipt

For each thing bought, print its cost, like `apple: 6`. After the loop, print the total, like `total: 11`. Every thing has a price.

```start
prices = {"apple": 2, "bread": 5, "milk": 3}
bought = {"apple": 3, "bread": 1}
# your code here
```

```solution
prices = {"apple": 2, "bread": 5, "milk": 3}
bought = {"apple": 3, "bread": 1}
total = 0
for item, number in bought.items():
    cost = prices[item] * number
    print(f"{item}: {cost}")
    total = total + cost
print(f"total: {total}")
```

```output
apple: 6
bread: 5
total: 11
```

Set: bought = {'milk': 2, 'apple': 1, 'bread': 2}

```output
milk: 6
apple: 2
bread: 10
total: 18
```

Hint: Work out the cost of one line first. You need it twice.
Hint: Inside the loop: `cost = prices[item] * number`.
Id: DICT-p9-c4

### Calories in a lunch

Write a function `calories(table, lunch)`. `table` gives the calories in one of each food, and `lunch` says how many of each you ate. **Return** the total. A food that isn't in the table counts as 0.

```start
def calories(table, lunch):
    pass
```

```solution
def calories(table, lunch):
    total = 0
    for food, number in lunch.items():
        total = total + table.get(food, 0) * number
    return total
```

```tests
_t = {'egg': 70, 'toast': 90}
_r = calories(_t, {'egg': 2, 'toast': 1})
assert _r is not None, 'The function gave back None. Did you return the total?'
assert _r == 230, f'2 eggs and 1 toast should be 230, but you returned {_r}'
_r = calories(_t, {'toast': 3, 'jam': 1})
assert _r == 270, f'Jam is not in the table, so it adds 0: expected 270, but got {_r}'
assert calories(_t, {}) == 0, 'An empty lunch has 0 calories'
print('TESTS PASSED')

```

Repeat: yes
Hint: It's the café bill with new names.
Hint: Start with `total = 0`, and `return total` after the loop.
Id: DICT-p9-c5

### What are we short of?

Before cooking, the kitchen checks what it has. Write a function `shortages(stock, order)`. **Return** a dictionary of the items there aren't enough of, and **how many more** are needed. An item that isn't in stock counts as 0.

Example:

```python
stock = {"tea": 5, "cake": 1}
order = {"tea": 2, "cake": 3, "pie": 1}
shortages(stock, order)
```

returns `{"cake": 2, "pie": 1}`. There is enough tea, so tea isn't in the answer.

Say the steps in plain words first.

```start
def shortages(stock, order):
    # write your steps here in plain words, then the code
    pass


stock = {"tea": 5, "cake": 1}
order = {"tea": 2, "cake": 3, "pie": 1}
print(shortages(stock, order))
```

```solution
def shortages(stock, order):
    short = {}
    for item, quantity in order.items():
        have = stock.get(item, 0)
        if have < quantity:
            short[item] = quantity - have
    return short


stock = {"tea": 5, "cake": 1}
order = {"tea": 2, "cake": 3, "pie": 1}
print(shortages(stock, order))
```

```tests
_r = shortages({'tea': 5, 'cake': 1}, {'tea': 2, 'cake': 3, 'pie': 1})
assert _r is not None, 'The function gave back None. Did you return the dictionary?'
assert _r == {'cake': 2, 'pie': 1}, f'Expected 2 more cakes and 1 more pie, but got {_r}'
_r = shortages({'tea': 2}, {'tea': 2})
assert _r == {}, f'Having exactly enough is not a shortage, so expected an empty dictionary, but got {_r}'
_r = shortages({}, {'soup': 4})
assert _r == {'soup': 4}, f'With nothing in stock, all 4 soups are missing, but got {_r}'
print('TESTS PASSED')

```

Hint: Start with an empty dictionary for the answer, then go through the order.
Hint: How many do you have? The item may be missing, so which way of reading has a backup answer?
Hint: If you have fewer than they want, store the difference under that item. Return the dictionary after the loop.
Id: DICT-p9-c6

### Can you cook it?

Write a function `cook(pantry, recipe)`. Both are dictionaries from a food to a number. If the pantry has enough of **everything** in the recipe, take those amounts out of `pantry` and **return** `True`. If not, change nothing and return `False`.

```start
# Write cook from scratch.
# Start with the steps in plain words.
```

```solution
def cook(pantry, recipe):
    for food, need in recipe.items():
        if pantry.get(food, 0) < need:
            return False
    for food, need in recipe.items():
        pantry[food] = pantry[food] - need
    return True
```

```tests
_p = {'egg': 6, 'milk': 2}
_r = cook(_p, {'egg': 2, 'milk': 1})
assert _r == True, f'There is enough, so return True, but got {_r}'
assert _p == {'egg': 4, 'milk': 1}, f'The pantry should now hold 4 eggs and 1 milk, but it is {_p}'
_p = {'egg': 6, 'milk': 1}
_r = cook(_p, {'egg': 2, 'milk': 3})
assert _r == False, f'There is not enough milk, so return False, but got {_r}'
assert _p == {'egg': 6, 'milk': 1}, f'When you cannot cook, nothing should change, but the pantry is {_p}'
_p = {'egg': 1}
assert cook(_p, {'flour': 1}) == False, 'A food that is missing means not enough'
assert cook(_p, {'egg': 1}) == True and _p == {'egg': 0}, 'Having exactly enough is enough'
print('TESTS PASSED')

```

Hint: Do it in two rounds: first check, then take.
Hint: First loop: if `pantry.get(food, 0)` is less than what you need, return `False`.
Id: DICT-p9-c7

# Mix it: sorting orders by table
Id: DICT-p10
Subtitle: Turn a list of records into groups
Skills: py.dicts
Pass: 0.75
Uses: Part 3: checking with in; Part 7: a list as the value; Part 8: a list of records

The kitchen has a pile of orders in the sequence they came in:

```python
orders = [
    {"table": 1, "drink": "tea"},
    {"table": 2, "drink": "cake"},
    {"table": 1, "drink": "coffee"},
]
```

The waiter carries one tray to each table. So the waiter wants `{1: ['tea', 'coffee'], 2: ['cake']}`.

?? What are the keys in what the waiter wants, and what are the values?

## Look at the shape you want

Work backwards from the answer. Its keys are table numbers. Its values are lists of drinks. A list as a value: that's Part 7.

## Plain words first

1. Start with an empty dictionary.
2. Go through the orders, one at a time.
3. If this table has no list yet, give it an empty one.
4. Add the drink to that table's list.

## The code

```python
trays = {}
for order in orders:
    table = order["table"]
    if table not in trays:
        trays[table] = []
    trays[table].append(order["drink"])
print(trays)
```

```output
{1: ['tea', 'coffee'], 2: ['cake']}
```

The third order is table 1 again. It already has a list, so step 3 is skipped and coffee joins the tea.

Putting things that share something under one key is called **grouping**. Each list is a **group**.

## The same moves, new scene

```python
animals = {}
for name in ["cow", "horse", "hen"]:
    size = len(name)
    if size not in animals:
        animals[size] = []
    animals[size].append(name)
print(animals)
```

```output
{3: ['cow', 'hen'], 5: ['horse']}
```

This time the key is the number of letters.

## Counting is its cousin

```python
cups = {}
for order in orders:
    table = order["table"]
    cups[table] = cups.get(table, 0) + 1
print(cups)
```

```output
{1: 2, 2: 1}
```

**Counting** starts from `0` and adds 1. **Grouping** starts from `[]` and appends. Ask two questions: what names the pile? That's the key. What goes in it?

**Where you'll use this:** photos grouped by day, emails by sender.

*You have all the tools now. Last step: a new place, new data, and nobody telling you which tool to pick.*

## Common mistake

```wrong
trays = {}
for drink in ["tea", "cake"]:
    trays[1] = [drink]
print(trays)
```

`=` replaces the whole list each time, so only the last drink is left. `append` adds to it.

```right
trays = {1: []}
for drink in ["tea", "cake"]:
    trays[1].append(drink)
print(trays)
```

## Words

- **group**: the things that share something, kept together under one key

## Quiz

### You want to group students by their class. What is the key?

- [x] The class
- [ ] The student's name
- [ ] The number of students

Why: The key names the pile. Each class is one pile, and the students go in it.
Id: DICT-p10-q1

### What does this print?

```python
pets = [{"kind": "dog", "name": "Rex"}, {"kind": "cat", "name": "Tom"}, {"kind": "dog", "name": "Bo"}]
groups = {}
for pet in pets:
    kind = pet["kind"]
    if kind not in groups:
        groups[kind] = []
    groups[kind].append(pet["name"])
print(len(groups["dog"]))
```

Answer: 2
Why: Rex and Bo are both dogs, so the dog list has 2 names.
Id: DICT-p10-q2

### What goes wrong if you remove the `if`, and run `trays[table] = []` for **every** order?

- [ ] It gives a `KeyError`
- [ ] Nothing: the result is the same
- [x] Each table keeps only its last drink

Why: Every order would replace the table's list with a new empty one, so the earlier drinks are lost.
Id: DICT-p10-q3

### Now you want only **how many** drinks each table ordered. Which line goes in the loop?

- [ ] `trays[table].append(1)`
- [x] `trays[table] = trays.get(table, 0) + 1`
- [ ] `trays[table] = 1`

Why: A number for each table is counting, so start from 0 and add 1. The last option would say 1 for every table.
Id: DICT-p10-q4

## Exercises

### Pets by kind

Group the pet names by kind in `groups`. The loop appends, but two lines are missing before it can.

```start
pets = [
    {"kind": "dog", "name": "Rex"},
    {"kind": "cat", "name": "Tom"},
    {"kind": "dog", "name": "Bo"},
]
groups = {}
for pet in pets:
    kind = pet["kind"]
    # two lines are missing here
    groups[kind].append(pet["name"])
print(groups)
```

```solution
pets = [
    {"kind": "dog", "name": "Rex"},
    {"kind": "cat", "name": "Tom"},
    {"kind": "dog", "name": "Bo"},
]
groups = {}
for pet in pets:
    kind = pet["kind"]
    if kind not in groups:
        groups[kind] = []
    groups[kind].append(pet["name"])
print(groups)
```

```output
{'dog': ['Rex', 'Bo'], 'cat': ['Tom']}
```

Set: pets = [{'kind': 'fish', 'name': 'Fin'}, {'kind': 'fish', 'name': 'Dot'}]

```output
{'fish': ['Fin', 'Dot']}
```

Kind: fill
Hint: What must exist before you can append?
Hint: Start with `if kind not in groups:`.
Id: DICT-p10-c1

### Mail by sender

Fill `inbox` so each sender has a list of their subjects.

```start
mail = [
    {"sender": "Jo", "subject": "Hi"},
    {"sender": "Bank", "subject": "Bill"},
    {"sender": "Jo", "subject": "Photos"},
]
inbox = {}
# your loop here

print(inbox)
```

```solution
mail = [
    {"sender": "Jo", "subject": "Hi"},
    {"sender": "Bank", "subject": "Bill"},
    {"sender": "Jo", "subject": "Photos"},
]
inbox = {}
for letter in mail:
    key = letter["sender"]
    if key not in inbox:
        inbox[key] = []
    inbox[key].append(letter["subject"])

print(inbox)
```

```output
{'Jo': ['Hi', 'Photos'], 'Bank': ['Bill']}
```

Set: mail = [{'sender': 'Gym', 'subject': 'Offer'}, {'sender': 'Mum', 'subject': 'Call'}, {'sender': 'Gym', 'subject': 'Hours'}]

```output
{'Gym': ['Offer', 'Hours'], 'Mum': ['Call']}
```

Hint: What names the pile, and what goes in it?
Hint: In the loop, start with `sender = letter["sender"]`.
Id: DICT-p10-c2

### Visits per day

This time you only need **how many** trips there were on each day. Fill `visits`.

```start
trips = [
    {"day": "Mon", "place": "school"},
    {"day": "Tue", "place": "pool"},
    {"day": "Mon", "place": "shop"},
]
visits = {}
# your loop here

print(visits)
```

```solution
trips = [
    {"day": "Mon", "place": "school"},
    {"day": "Tue", "place": "pool"},
    {"day": "Mon", "place": "shop"},
]
visits = {}
for trip in trips:
    day = trip["day"]
    visits[day] = visits.get(day, 0) + 1

print(visits)
```

```output
{'Mon': 2, 'Tue': 1}
```

Set: trips = [{'day': 'Sat', 'place': 'park'}, {'day': 'Sat', 'place': 'zoo'}, {'day': 'Sat', 'place': 'cafe'}]

```output
{'Sat': 3}
```

Repeat: yes
Hint: Is this counting or grouping? What do you start from?
Hint: In the loop: `day = trip["day"]`, then increment `visits[day]`.
Id: DICT-p10-c3

### Fix the lost players

This should list everyone in each team, but some players vanish. Fix it.

```start
players = [
    {"team": "red", "name": "Ana"},
    {"team": "blue", "name": "Bo"},
    {"team": "red", "name": "Cy"},
]
teams = {}
for player in players:
    team = player["team"]
    teams[team] = []
    teams[team].append(player["name"])
print(teams)
```

```solution
players = [
    {"team": "red", "name": "Ana"},
    {"team": "blue", "name": "Bo"},
    {"team": "red", "name": "Cy"},
]
teams = {}
for player in players:
    team = player["team"]
    if team not in teams:
        teams[team] = []
    teams[team].append(player["name"])
print(teams)
```

```output
{'red': ['Ana', 'Cy'], 'blue': ['Bo']}
```

Set: players = [{'team': 'gold', 'name': 'Di'}, {'team': 'gold', 'name': 'Ed'}, {'team': 'gold', 'name': 'Fay'}]

```output
{'gold': ['Di', 'Ed', 'Fay']}
```

Kind: fix
Hint: When should a team get a new empty list?
Hint: Put an `if` in front of the line that makes the list.
Id: DICT-p10-c4

### The week's chores

Group the jobs by person, then print one line for each person, like `Ali: ['bins', 'floor']`.

```start
chores = [
    {"who": "Ali", "job": "bins"},
    {"who": "Bea", "job": "dishes"},
    {"who": "Ali", "job": "floor"},
]
# your code here
```

```solution
chores = [
    {"who": "Ali", "job": "bins"},
    {"who": "Bea", "job": "dishes"},
    {"who": "Ali", "job": "floor"},
]
rota = {}
for chore in chores:
    key = chore["who"]
    if key not in rota:
        rota[key] = []
    rota[key].append(chore["job"])
for who, jobs in rota.items():
    print(f"{who}: {jobs}")
```

```output
Ali: ['bins', 'floor']
Bea: ['dishes']
```

Set: chores = [{'who': 'Cal', 'job': 'cat'}, {'who': 'Dee', 'job': 'car'}, {'who': 'Dee', 'job': 'lawn'}]

```output
Cal: ['cat']
Dee: ['car', 'lawn']
```

Repeat: yes
Hint: First build the groups. Then loop over them with `.items()`.
Hint: Start with `rota = {}` and `for chore in chores:`.
Id: DICT-p10-c5

### Books by author

Write a function `by_author(books)`. Each book is a dictionary with a `"title"` and an `"author"`. **Return** a dictionary where each author has a list of their titles, in the order given.

Example: `[{"title": "Emma", "author": "Austen"}, {"title": "Persuasion", "author": "Austen"}]` gives `{"Austen": ["Emma", "Persuasion"]}`.

```start
def by_author(books):
    pass


print(by_author([{"title": "Emma", "author": "Austen"}]))
```

```solution
def by_author(books):
    groups = {}
    for book in books:
        author = book["author"]
        if author not in groups:
            groups[author] = []
        groups[author].append(book["title"])
    return groups


print(by_author([{"title": "Emma", "author": "Austen"}]))
```

```tests
_b = [{'title': 'Emma', 'author': 'Austen'}, {'title': 'Dracula', 'author': 'Stoker'}, {'title': 'Persuasion', 'author': 'Austen'}]
_r = by_author(_b)
assert _r is not None, 'The function gave back None. Did you return the dictionary?'
assert _r == {'Austen': ['Emma', 'Persuasion'], 'Stoker': ['Dracula']}, f'Expected Austen with Emma and Persuasion, and Stoker with Dracula, but got {_r}'
_r = by_author([])
assert _r == {}, f'No books should give an empty dictionary, but got {_r}'
print('TESTS PASSED')

```

Hint: What names the pile? What goes in the pile?
Hint: Each author needs an empty list the first time you meet them, and only then.
Hint: Return the dictionary after the loop has finished.
Id: DICT-p10-c6

### Who spent what

On a trip, each payment is a record with a `"who"` and an `"amount"`. Write a function `spent(payments)` that **returns** a dictionary from each person to the total they paid.

```start
# Write spent from scratch.
```

```solution
def spent(payments):
    totals = {}
    for payment in payments:
        who = payment["who"]
        totals[who] = totals.get(who, 0) + payment["amount"]
    return totals
```

```tests
_r = spent([{'who': 'Ana', 'amount': 10}, {'who': 'Bo', 'amount': 4}, {'who': 'Ana', 'amount': 5}])
assert _r is not None, 'The function gave back None. Did you return the dictionary?'
assert _r == {'Ana': 15, 'Bo': 4}, f'Ana paid 10 and 5, Bo paid 4, but you returned {_r}'
_r = spent([{'who': 'Cy', 'amount': 7}])
assert _r == {'Cy': 7}, f'One payment of 7 by Cy, but you returned {_r}'
assert spent([]) == {}, 'No payments should give an empty dictionary'
print('TESTS PASSED')

```

Hint: It's like counting, but you don't add 1.
Hint: In the loop: `totals[who] = totals.get(who, 0) +` what?
Id: DICT-p10-c7

# A day at the library (all together)
Subtitle: New place, new data. You choose the tool.
Pass: 0.8

You've left the café. A small library has asked for your help, and this time nobody will tell you which part to use.

When you're stuck, go back to three questions:

1. **What do I start from?** That's the key you look up.
2. **What do I want back?** One value, a count, or a list of things.
3. **Could it be missing?** If that's normal, plan for it. If it's a mistake, let Python tell you.

The questions come from every part, in mixed order. Then there are three programs to write, the last one from an empty box.

## Quiz

### You have a list of 1,000 returned book titles, and want to know how often each was returned. What do you build?

- [ ] A list of the titles without repeats
- [ ] A dictionary from title to a list of dates
- [x] A dictionary from title to a number

Why: You start from a title and want a count back, so the title is the key and the number is the value.
Skills: py.dicts
Id: DICT-S-q1

### What does this print?

```python
loans = {"Mia": ["Emma"], "Leo": []}
loans["Leo"].append("Dracula")
loans["Mia"].append("Persuasion")
print(len(loans["Mia"]))
```

Answer: 2
Why: Mia's list had one book and gained one. Leo's list is separate.
Skills: py.dicts
Id: DICT-S-q2

### Every member record must have a `"card"` number. Which line shows you straight away when one is broken?

- [x] `member["card"]`
- [ ] `member.get("card")`
- [ ] `member.get("card", 0)`

Why: Square brackets stop with a `KeyError`. Both `get` versions carry on, and the problem shows up later, somewhere confusing.
Skills: py.dicts
Id: DICT-S-q3

### What does this print?

```python
days = {"Emma": 14, "Dracula": 7}
days["Emma"] = 21
total = 0
for title, n in days.items():
    total = total + n
print(total)
```

Answer: 28
Why: Emma changes to 21 before the loop runs, so the total is 21 + 7.
Skills: py.dicts
Id: DICT-S-q4

### What does `books[2]["title"]` do?

- [ ] Reads letter 2 of the title
- [x] Takes the third record in a list, then reads its title
- [ ] Finds the book whose title is 2

Why: One bracket at a time: `books[2]` is the third record, because positions start at 0. Then `["title"]` reads that detail.
Skills: py.dicts
Id: DICT-S-q5

## Exercises

### At the front desk

`shelf` says how many copies of each book are in. Write a function `lend(shelf, title)`. If a copy is in, take one away and **return** `True`. If there is none, or the library doesn't have that book at all, return `False` and leave the shelf as it was.

```start
def lend(shelf, title):
    pass
```

```solution
def lend(shelf, title):
    if shelf.get(title, 0) == 0:
        return False
    shelf[title] = shelf[title] - 1
    return True
```

```tests
_s = {'Emma': 2, 'Holes': 0}
_r = lend(_s, 'Emma')
assert _r == True, f'Emma is in, so return True, but got {_r}'
assert _s == {'Emma': 1, 'Holes': 0}, f'Emma should now have 1 copy, but the shelf is {_s}'
assert lend(_s, 'Holes') == False, 'There are 0 copies of Holes, so return False'
assert lend(_s, 'Dune') == False, 'The library has no Dune, so return False'
assert _s == {'Emma': 1, 'Holes': 0}, f'When nothing is lent, the shelf should not change, but it is {_s}'
assert lend(_s, 'Emma') == True and _s['Emma'] == 0, 'The last copy can be lent too'
print('TESTS PASSED')

```

Skills: py.dicts
Hint: There are two ways to have no copy. Can one question cover both?
Hint: Start by reading the number of copies, with 0 as the backup.
Id: DICT-S-c1

### Labels for new books

Print one label for each book, like `Emma: A3`. Some books have no `"shelf"` yet. For those, the label says `desk`, like `Dune: desk`.

```start
books = [
    {"title": "Emma", "shelf": "A3"},
    {"title": "Dune"},
    {"title": "Holes", "shelf": "C1"},
]
# your code here
```

```solution
books = [
    {"title": "Emma", "shelf": "A3"},
    {"title": "Dune"},
    {"title": "Holes", "shelf": "C1"},
]
for book in books:
    print(f"{book['title']}: {book.get('shelf', 'desk')}")
```

```output
Emma: A3
Dune: desk
Holes: C1
```

Set: books = [{'title': 'Beloved'}, {'title': 'Matilda', 'shelf': 'K9'}]

```output
Beloved: desk
Matilda: K9
```

Skills: py.dicts
Hint: Is a missing shelf a mistake, or normal here?
Hint: Loop over the books, and read the shelf with a backup.
Id: DICT-S-c2

### The late list

Write a function `late_report(loans)`. Each loan is a dictionary with a `"member"`, a `"title"` and **sometimes** `"days_late"`. If `"days_late"` is missing, the book isn't late.

**Return** a dictionary where each member who has late books gets a list of those titles, in the order given. Members with nothing late shouldn't appear.

Example:

```python
late_report([
    {"member": "Mia", "title": "Emma", "days_late": 3},
    {"member": "Leo", "title": "Dracula"},
])
```

returns `{"Mia": ["Emma"]}`.

```start
# Write late_report from scratch.
# Start with the steps in plain words.
```

```solution
def late_report(loans):
    report = {}
    for loan in loans:
        if loan.get("days_late", 0) > 0:
            member = loan["member"]
            if member not in report:
                report[member] = []
            report[member].append(loan["title"])
    return report
```

```tests
_r = late_report([{'member': 'Mia', 'title': 'Emma', 'days_late': 3}, {'member': 'Leo', 'title': 'Dracula'}])
assert _r is not None, 'The function gave back None. Did you return the dictionary?'
assert _r == {'Mia': ['Emma']}, f'Only Mia has a late book, so expected {{"Mia": ["Emma"]}}, but got {_r}'
_r = late_report([{'member': 'Ana', 'title': 'Ulysses', 'days_late': 1}, {'member': 'Bo', 'title': 'Emma', 'days_late': 0}, {'member': 'Ana', 'title': 'Dracula', 'days_late': 9}])
assert _r == {'Ana': ['Ulysses', 'Dracula']}, f'Ana has two late books, and 0 days late is not late, but got {_r}'
assert late_report([]) == {}, 'No loans should give an empty dictionary'
print('TESTS PASSED')

```

Skills: py.dicts
Hint: What names the pile, and what goes in it?
Hint: `"days_late"` may be missing, and that's normal. Which way of reading fits?
Hint: Only make a list for a member once you know that this book is late.
Id: DICT-S-c3
